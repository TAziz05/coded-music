"""Test song 6 (not for release): 'Silly Trio' (おバカトリオ), a bouncy three-singer denpa/electro-pop song in the spirit of
'Triple Baka'. One voicebank (Teto, UTAU) plays three characters: Teto as herself, a brighter voice (formants shifted up,
straycat g-18) and a darker one (g+22). They trade lines in the verses and sing the chorus together in harmony.
Original lyrics and melody."""
import sys, os, numpy as np, subprocess
sys.path.insert(0, '/home/claude/render'); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from themes import *
import teto2
INST = bool(os.environ.get('INST'))   # INST=1 renders the instrumental version (same mix and glitches, no voice)
VG, SUF = (0., '_instrumental') if INST else (1., '_test')
from scipy.io import wavfile
from scipy.signal import fftconvolve, butter, sosfilt
BPM = 160; SR = 44100
T = {6: [0, .5, 1, 2, 2.5, 3], 7: [0, .5, 1, 1.5, 2, 2.5, 3], 8: [0, .5, 1, 1.5, 2, 2.5, 3, 3.5], 10: [0, .5, 1, 1.5, 2, 2.5, 3, 3.5, 4, 4.5]}
def line(kana, pitches, bar):
    ks = kana.split(); tm = T[len(ks)]; assert len(pitches) == len(ks), kana
    return [(bar * 4 + t, (tm[i + 1] - t) if i + 1 < len(ks) else 1., p, k) for i, (t, p, k) in enumerate(zip(tm, pitches, ks))]
G_MAJ = [0, 2, 4, 5, 7, 9, 11]
def third(m, d):   # a diatonic third above (d=+2) or below (d=-2) in G major, kept in her range
    pcs = [(7 + x) % 12 for x in G_MAJ]; i = pcs.index(m % 12); t = pcs[(i + d) % 7]
    n = m + (t - m % 12) % 12 if d > 0 else m - (m % 12 - t) % 12
    return n if 57 <= n <= 74 else (n - 12 if n > 74 else n + 12)
TEAM = 'さ ん に ん そ ろ え ば', [64, 64, 67, 69, 71, 69, 67, 64]
V1 = [('A', 'ね ぼ う し て ち こ く', [67, 67, 69, 71, 69, 67, 69, 66]), ('B', 'しゅ く だ い わ す れ た', [71, 71, 72, 74, 72, 71, 69, 72]),
      ('C', 'お か し た べ す ぎ た', [62, 62, 64, 66, 64, 62, 59, 62]), ('ALL',) + TEAM]
V2 = [('A', 'て す と わ れ い て ん', [67, 67, 69, 71, 69, 67, 66, 69]), ('B', 'で も ま あ い い か', [71, 71, 72, 74, 72, 71, 72]),
      ('C', 'あ し た が あ る さ', [62, 62, 64, 66, 64, 62, 62]), ('ALL',) + TEAM]
CH = [('ALL', 'せ え の で と ぼ う', [72, 72, 74, 72, 71, 69, 69]), ('ALL', 'ば か み た い に わ ら お う', [71, 71, 74, 71, 69, 67, 66, 67, 69, 71]),
      ('ALL', 'さ ん に ん い れ ば', [72, 72, 71, 69, 67, 69, 69]), ('ALL', 'こ わ く な い よ', [67, 69, 71, 72, 71, 67])]
parts = {'A': [], 'B': [], 'C': []}
def put(block, bar0):
    for j, (who, kana, pit) in enumerate(block):
        b = bar0 + 2 * j
        if who == 'ALL':
            # three different notes (melody, a third above, a third below) instead of two voices on the same note,
            # which made a phasey, robotic sound
            parts['A'] += line(kana, pit, b); parts['B'] += line(kana, [third(p, 2) for p in pit], b)
            parts['C'] += line(kana, [third(p, -2) for p in pit], b)
        else: parts[who] += line(kana, pit, b)
# bars: intro 4 | verse 8 | chorus 8 | break 4 | verse 8 | chorus 8 | chorus 8 | end 2
put(V1, 4); put(CH, 12); put(V2, 24); put(CH, 32); put(CH, 40)
V, C = ['G', 'D', 'Em', 'C'], ['C', 'D', 'Bm', 'Em', 'C', 'D', 'G', 'G']
hook = [[72, 72, 74, 72, 71, R, 69, R], [71, 71, 74, 71, 69, R, 67, R], [72, 72, 71, 69, 67, R, 69, R], [67, 69, 71, 72, 71, R, 67, R]]
sc = {'intro': sec(4, C[:4], keys=['gbarp', 'pad'], drums='fourfloor', bass='octave', lead='sqbright', mel=hook, kind='intro'),
      'verse': sec(8, V, keys=['pluck', 'gbarp'], drums='fourfloor', bass='octave', kind='verse'),
      'chorus': sec(8, C, keys=['futurebass', 'gbarp'], drums='fourfloor', bass='octave', impact=True, kind='chorus'),
      'brk': sec(4, C[:4], keys=['gbarp', 'pad'], drums='fourfloor', bass='octave', lead='sqbright', mel=hook, kind='bridge'),
      'end': sec(2, ['G'], extra=ENDS['hit'][0], fill=False, kind='outro')}
build(dict(file='Silly_Trio_inst', title='Silly Trio', bpm=BPM, sections=sc, order=['intro', 'verse', 'chorus', 'brk', 'verse', 'chorus', 'chorus', 'end'],
           chorus_keys=True, cont_tol=3., targets=EVEN, one_gain=True, end_lift=0., verb=2.2, levels={'keys': 1.5, 'pad': 1.3, 'glock': 1.3, 'str': 1.3, 'lead': 1.4}))
sr, inst = wavfile.read('Silly_Trio_inst.wav'); inst = inst.astype(np.float32) / (32768 if inst.dtype == np.int16 else 1)
VO = {'A': ('', 0., 0), 'B': ('g-18t6', -.45, 18), 'C': ('g+22t-6', .45, 30)}   # (straycat flags: formant shift + a few cents detune, pan, delay ms)
def deess(x, keep):
    """A simple de-esser: when the hiss band (above ~5 kHz) gets loud, turn that band down."""
    hi = sosfilt(butter(4, 5000, 'highpass', fs=SR, output='sos'), x); lo = x - hi
    k = np.ones(int(.01 * SR)) / int(.01 * SR)
    eh = np.sqrt(np.convolve(hi ** 2, k, 'same')) + 1e-6; el = np.sqrt(np.convolve(lo ** 2, k, 'same')) + 1e-6
    g = np.clip(.35 * el / eh, .1, 1.) * keep + (1 - keep) * .2
    return lo + hi * np.minimum(g, 1.)
tracks = {}
for who, (fl, pan, dms) in VO.items():
    x = teto2.sing(teto2.style_notes(sorted(parts[who]), [(4, 12, 'edge', 'first'), (24, 32, 'edge', 'first'), (40, 48, 'power', 'first')]), BPM, flags=fl, release='short', breaths=[4] if who == 'A' else False)   # one breath: the very start
    x = sosfilt(butter(2, 120, 'highpass', fs=SR, output='sos'), x)
    x = x / (np.sqrt((x[np.abs(x) > 1e-3] ** 2).mean()) + 1e-9)    # each character at the same loudness
    x = np.concatenate([np.zeros(int(dms * SR / 1000)), x])        # tiny timing differences, like three real singers
    tracks[who] = (x, pan)
n = max(len(inst), max(len(x) for x, _ in tracks.values()))
# how many characters sing at each moment: a solo line and the full trio come out at about the same loudness
beat = 60 / BPM; act = {w: np.zeros(n) for w in parts}
for w, ns in parts.items():
    for s_, d, m, k in ns: act[w][max(0, int((s_ * beat - .18) * SR)):int((s_ + d) * beat * SR)] = 1   # (from the consonant, which starts before the beat)
cnt = np.maximum(1, sum(act.values())); k_ = np.ones(int(.05 * SR)) / int(.05 * SR); comp = np.convolve(cnt ** -.8, k_, 'same')
voc = np.zeros((n, 2))
for who, (x, pan) in tracks.items():
    y = np.zeros(n); y[:len(x)] = x[:n]; y *= comp
    y = deess(y, 1. if who == 'A' else .15)   # tame the s / sh hiss, more on the two harmony voices so it doesn't stack up
    voc[:, 0] += y * np.sqrt((1 - pan) / 2) * 2 ** .5; voc[:, 1] += y * np.sqrt((1 + pan) / 2) * 2 ** .5
wavfile.write('Silly_Trio_vocals_dry.wav', SR, (voc / np.abs(voc).max() * .9 * 32767).astype(np.int16))
ir = np.random.default_rng(3).standard_normal(int(1. * SR)) * np.exp(-np.arange(int(1. * SR)) / SR / .22)
ir = sosfilt(butter(2, 3500, fs=SR, output='sos'), ir); ir /= np.abs(ir).sum() / 4
voc = voc + np.stack([fftconvolve(voc[:, c], ir)[:n] for c in range(2)], 1) * .06
mix = np.zeros((n, 2)); mix[:len(inst)] += inst
on = np.abs(voc[:, 0]) > 1e-3; on[len(inst):] = False
ri = np.sqrt((inst[on[:len(inst)]] ** 2).mean()); rv = np.sqrt((voc[on] ** 2).mean())
mix += voc * (ri / rv) * 1.2 * VG
mix /= np.abs(mix).max() / .9
wavfile.write('Silly_Trio' + SUF + '.wav', SR, (mix * 32767).astype(np.int16))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', 'Silly_Trio' + SUF + '.wav', '-b:a', '256k', 'Silly_Trio' + SUF + '.mp3'])
print('done', n / SR)
