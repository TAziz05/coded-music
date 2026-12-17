"""Test song 3 for the Teto engine (not for release): 'Echo in the Mirror' (かがみのエコー), a fast synth j-rock song in
the spirit of 2010s Vocaloid rock (130 BPM, F minor, quick 16th-note lyrics). Original lyrics and melody."""
import sys, os, numpy as np, subprocess
sys.path.insert(0, '/home/claude/render'); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from themes import *
import teto2
INST = bool(os.environ.get('INST'))   # INST=1 renders the instrumental version (same mix and glitches, no voice)
VG, SUF = (0., '_instrumental') if INST else (1., '_test')
from scipy.io import wavfile
from scipy.signal import fftconvolve, butter, sosfilt
BPM = 130
def line(kana, pitches, durs, bar):
    ks = kana.split(); assert len(ks) == len(pitches) == len(durs), (kana, len(ks), len(pitches), len(durs))
    out, t = [], bar * 4
    for k, p, d in zip(ks, pitches, durs): out.append((t, d, p, k)); t += d
    return out
D13 = [.25, .25, .5, .25, .25, .5, .5, .25, .25, .5, .25, .25, 2]
D12 = [.25, .25, .5, .25, .25, .5, .5, .25, .25, .5, .5, 2]
D11 = [.25, .25, .5, .25, .25, .5, .5, .5, .5, .5, 2]
def verse1(b): return (line('だ れ も し ら な い ぼ く の な ま え', [65, 65, 68, 67, 65, 63, 65, 68, 68, 70, 68, 67, 65], D13, b)
    + line('か が み の な か で わ ら う か お', [63, 63, 67, 65, 63, 62, 63, 67, 67, 68, 70, 67], D12, b + 2)
    + line('ね む れ な い よ る お か ぞ え て', [65, 65, 68, 67, 65, 63, 65, 68, 70, 72, 70, 68], D12, b + 4)
    + line('あ さ が く る ま で う た う', [67, 67, 68, 70, 70, 72, 70, 67, 64, 67], [.5, .5, .5, .25, .25, .5, .5, .5, .5, 2], b + 6))
def verse2(b): return (line('ひ と り き り の へ や の す み で', [65, 65, 68, 67, 65, 63, 65, 68, 70, 72, 70, 68], D12, b)
    + line('ち い さ な ひ か り み つ け た', [63, 63, 67, 65, 63, 62, 63, 67, 68, 70, 67], D11, b + 2)
    + line('て お の ば せ ば と ど き そ う で', [65, 65, 68, 67, 65, 63, 65, 68, 70, 72, 70, 68], D12, b + 4)
    + line('も う い ち ど う た う', [67, 67, 68, 70, 72, 70, 67, 67], [.5, .5, .5, .5, .5, .5, 1, 2], b + 6))
def chorus(b): return (line('ね え き こ え て る', [72, 70, 68, 70, 72, 70, 70], [1, .5, .5, .5, .5, .5, 2.5], b)
    + line('こ の こ え が と ど く な ら', [67, 68, 70, 67, 65, 63, 65, 67, 68, 65], [.5, .25, .25, .5, .5, .5, .25, .25, .5, 2.5], b + 2)
    + line('な ん ど で も な ん ど で も', [68, 68, 70, 72, 72, 70, 70, 72, 70, 70], [.5, .25, .25, .5, 1, .5, .25, .25, .5, 2], b + 4)
    + line('ぼ く わ こ こ で う た う よ', [67, 67, 68, 70, 68, 67, 65, 67, 63, 65], [.5] * 9 + [1.5], b + 6))
# bars: intro 4 | verse 8 | chorus 8 | break 4 | verse 8 | chorus 8 | chorus 8 | outro 4
sung = verse1(4) + chorus(12) + verse2(24) + chorus(32) + chorus(40)
V, C = ['Fm', 'Db', 'Eb', 'Cm', 'Fm', 'Db', 'Eb', 'C'], ['Db', 'Eb', 'Cm', 'Fm', 'Db', 'Eb', 'Cm', 'Fm']
hook = [[72, 70, 68, 70, 72, R, 70, R], [68, R, 67, R, 65, -1, -1, R], [68, 67, 65, 63, 65, R, 67, R], [65, -1, -1, -1, R, R, R, R]]
GT = {'keys': 1.6, 'pad': 1.4, 'glock': 1.3, 'str': 1.4, 'gtrL': .75, 'gtrR': .75, 'lead': 1.5}
sc = {'intro': sec(4, C[:4], keys=['pianoriff', 'glitch'], drums='rock', bass='octave', lead='sqbright', mel=hook, kind='intro'),
      'verse': sec(8, V, keys=['pianoriff', 'pad'], drums='breakbeat', bass='octave', kind='verse'),
      'chorus': sec(8, C, keys=['power', 'pianoriff'], drums='rock', bass='octave', impact=True, kind='chorus'),
      'brk': sec(4, C[:4], keys=['pianoriff', 'glitch'], drums='rock', bass='octave', lead='sqbright', mel=hook, kind='bridge'),
      'end': sec(2, ['Fm'], extra=ENDS['hit'][0], fill=False, kind='outro')}
order = ['intro', 'verse', 'chorus', 'brk', 'verse', 'chorus', 'chorus', 'end']
build(dict(file='Echo_Mirror_inst', title='Echo in the Mirror', bpm=BPM, sections=sc, order=order, chorus_keys=True, cont_tol=3., targets=EVEN,
           one_gain=True, end_lift=0., verb=2.4, levels=GT))
sr, inst = wavfile.read('Echo_Mirror_inst.wav'); inst = inst.astype(np.float32) / (32768 if inst.dtype == np.int16 else 1)
RULES = [(4, 12, 'edge', 'first'), (12, 20, 'power', 'first'), (24, 32, 'weak', 'all'), (32, 40, 'power', 'first'), (40, 48, 'scream', 'all')]
v = teto2.sing(teto2.style_notes(sung, RULES), BPM, breaths=[4, 12, 32])
v = sosfilt(butter(2, 110, 'highpass', fs=sr, output='sos'), v)
ir = np.random.default_rng(3).standard_normal(int(1.2 * sr)) * np.exp(-np.arange(int(1.2 * sr)) / sr / .25)
ir = sosfilt(butter(2, 3500, fs=sr, output='sos'), ir); ir /= np.abs(ir).sum() / 4
wet = fftconvolve(v, ir)[:len(v)] * .06
dl = int(60 / BPM * .75 * sr); echo = np.concatenate([np.zeros(dl), v[:-dl]]) * .1
voc = np.stack([v + wet + echo, v + wet + np.concatenate([np.zeros(dl // 3), echo[:-(dl // 3)]])], 1)
n = max(len(inst), len(voc)); mix = np.zeros((n, 2), np.float32); mix[:len(inst)] += inst
on = np.abs(v) > 1e-3; on = on[:min(len(on), len(inst))]
ri = np.sqrt((inst[:len(on)][on] ** 2).mean()); rv = np.sqrt((v[:len(on)][on] ** 2).mean())
mix[:len(voc)] += voc * (ri / rv) * 1.2 * VG
mix /= np.abs(mix).max() / .9
wavfile.write('Echo_in_the_Mirror' + SUF + '.wav', sr, (mix * 32767).astype(np.int16))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', 'Echo_in_the_Mirror' + SUF + '.wav', '-b:a', '256k', 'Echo_in_the_Mirror' + SUF + '.mp3'])
print('done', n / sr)
