"""Test song 2 for the Teto engine (not for release): 'Sunset Signal' (ゆうやけシグナル), a mid-tempo city-pop song.
Original lyrics and a hand-written melody kept in Teto's comfortable range (about C4-B♭4; she was recorded near D4)."""
import sys, os, numpy as np, subprocess
sys.path.insert(0, '/home/claude/render'); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from themes import *
import teto2
INST = bool(os.environ.get('INST'))   # INST=1 renders the instrumental version (same mix and glitches, no voice)
VG, SUF = (0., '_instrumental') if INST else (1., '_test')
from scipy.io import wavfile
from scipy.signal import fftconvolve, butter, sosfilt
BPM = 104
T7 = [0, .5, 1, 1.5, 2, 2.5, 3]; T6 = [0, .5, 1, 1.5, 2, 3]
def line(kana, pitches, bar, times=None, end=6.5):
    ks = kana.split(); times = times or (T7 if len(ks) == 7 else T6)
    return [(bar * 4 + t, (times[i + 1] - t) if i + 1 < len(ks) else end - t, p, k) for i, (t, p, k) in enumerate(zip(times, pitches, ks))]
def verse1(b): return (line('ゆ う や け の み ち', [65, 67, 69, 67, 65, 64, 65], b) + line('ひ と り で あ る く', [62, 65, 67, 65, 64, 62, 60], b + 2)
                       + line('か ば ん の な か で', [65, 67, 69, 70, 69, 67, 69], b + 4) + line('け い た い が な る', [70, 69, 67, 65, 67, 69, 67], b + 6))
def chorus(b, last=6.5): return (line('だ い じょ う ぶ だ よ', [65, 67, 69, 70, 69, 67, 67], b) + line('き み の こ え が', [69, 67, 65, 64, 62, 62], b + 2)
                       + line('と お く か ら で も', [62, 65, 67, 69, 70, 69, 67], b + 4) + line('と ど い て い る よ', [69, 67, 65, 64, 65, 67, 65], b + 6, end=last))
def verse2(b): return (line('ほ し が ひ と つ', [65, 67, 69, 67, 65, 64], b) + line('そ ら に う か ぶ', [62, 65, 67, 65, 64, 60], b + 2)
                       + line('あ し た も ま た', [65, 67, 69, 70, 69, 69], b + 4) + line('あ え る は ず さ', [70, 69, 67, 65, 67, 67], b + 6))
# bars: intro 4 | verse 8 | chorus 8 | break 4 | verse 8 | chorus 8 | chorus 8 | outro 4
sung = verse1(4) + chorus(12) + verse2(24) + chorus(32) + chorus(40, last=7.5)
V, C = ['F', 'Am', 'Bb', 'C'], ['Bb', 'C', 'Am', 'Dm', 'Bb', 'C', 'F', 'F']
hook = [[65, R, 67, R, 69, R, 70, R], [69, R, 67, -1, -1, -1, R, R], [69, R, 67, R, 65, R, 64, R], [62, -1, -1, -1, R, R, R, R]]
sc = {'intro': sec(4, C[:4], keys=['citypop', 'pad'], drums='funk', bass='finger', lead='synth', mel=hook, kind='intro'),
      'verse': sec(8, V, keys=['ep', 'pad'], drums='funk', bass='finger', kind='verse'),
      'chorus': sec(8, C, keys=['citypop', 'ep'], drums='funk', bass='finger', impact=True, kind='chorus'),
      'brk': sec(4, C[:4], keys=['citypop', 'pad'], drums='funk', bass='finger', lead='synth', mel=hook, kind='bridge'),
      'end': sec(4, ['F'], extra=end_ringlong, fill=False, kind='outro')}
order = ['intro', 'verse', 'chorus', 'brk', 'verse', 'chorus', 'chorus', 'end']
build(dict(file='Sunset_Signal_inst', title='Sunset Signal', bpm=BPM, swing=.06, sections=sc, order=order, chorus_keys=True, cont_tol=3., targets=EVEN,
           one_gain=True, end_lift=0., verb=2.6, levels={'keys': 1.5, 'pad': 1.4, 'glock': 1.3, 'str': 1.4, 'lead': 1.4}))
sr, inst = wavfile.read('Sunset_Signal_inst.wav'); inst = inst.astype(np.float32) / (32768 if inst.dtype == np.int16 else 1)
RULES = [(4, 12, 'edge', 'first'), (24, 32, 'weak', 'all')]   # Teto's extra voicebanks
v = teto2.sing(teto2.style_notes(sung, RULES), BPM, breaths=[4, 12, 32])   # breaths: the start, and before each chorus that follows a verse
v = sosfilt(butter(2, 110, 'highpass', fs=sr, output='sos'), v)
ir = np.random.default_rng(3).standard_normal(int(1.4 * sr)) * np.exp(-np.arange(int(1.4 * sr)) / sr / .3)
ir = sosfilt(butter(2, 3500, fs=sr, output='sos'), ir); ir /= np.abs(ir).sum() / 4
wet = fftconvolve(v, ir)[:len(v)] * .08
dl = int(60 / BPM * .75 * sr); echo = np.concatenate([np.zeros(dl), v[:-dl]]) * .12
voc = np.stack([v + wet + echo, v + wet + np.concatenate([np.zeros(dl // 3), echo[:-(dl // 3)]])], 1)
n = max(len(inst), len(voc)); mix = np.zeros((n, 2), np.float32); mix[:len(inst)] += inst
on = np.abs(v) > 1e-3; on = on[:min(len(on), len(inst))]
ri = np.sqrt((inst[:len(on)][on] ** 2).mean()); rv = np.sqrt((v[:len(on)][on] ** 2).mean())
mix[:len(voc)] += voc * (ri / rv) * 1.15 * VG
mix /= np.abs(mix).max() / .9
wavfile.write('Sunset_Signal' + SUF + '.wav', sr, (mix * 32767).astype(np.int16))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', 'Sunset_Signal' + SUF + '.wav', '-b:a', '256k', 'Sunset_Signal' + SUF + '.mp3'])
print('done', n / sr)
