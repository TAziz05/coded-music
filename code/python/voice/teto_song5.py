"""Test song 4 for the Teto engine (not for release): 'Static Heart' (ノイズハート) v3, Vocaloid breakcore where the beat glitches with the voice at 180 BPM in F minor.
Amen-style breaks from the breakcore engine, Teto on top, and glitch edits on her voice (stutters, bit-crush, gating),
ending on a tape stop instead of a fade. Original lyrics and melody."""
import sys, os, numpy as np, subprocess
sys.path.insert(0, '/home/claude/render'); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import batch_e, breakcore_engine as BE
import teto2
INST = bool(os.environ.get('INST'))   # INST=1 renders the instrumental version (same mix and glitches, no voice)
VG, SUF = (0., '_instrumental') if INST else (1., '_test')
from scipy.io import wavfile
from scipy.signal import fftconvolve, butter, sosfilt
BPM = 180; SR = 44100; BEAT = 60 / BPM
T = {6: [0, .5, 1, 2, 2.5, 3], 7: [0, .5, 1, 1.5, 2, 2.5, 3], 8: [0, .5, 1, 1.5, 2, 2.5, 3, 3.5], 9: [0, .5, 1, 1.5, 2, 2.5, 3, 3.5, 4]}
SLOW = {5: [0, 1, 2, 3, 4], 6: [0, 1, 2, 3, 4, 5]}
def line(kana, pitches, bar, slow=False):
    ks = kana.split(); tm = (SLOW if slow else T)[len(ks)]; end = tm[-1] + (1.5 if slow else 1)   # short endings: no long stretched vowels
    assert len(pitches) == len(ks), kana
    return [(bar * 4 + t, (tm[i + 1] - t) if i + 1 < len(ks) else end - t, p, k) for i, (t, p, k) in enumerate(zip(tm, pitches, ks))]
VERSE = [('の い ず の な か で', [65, 65, 68, 67, 65, 63, 65]), ('き み お さ が し て', [65, 68, 70, 68, 65, 63, 68]),
         ('こ わ れ た こ こ ろ', [70, 70, 67, 70, 72, 70, 67]), ('ぴ く せ る に な る', [67, 67, 68, 70, 68, 67, 67])]
CHORUS = [('は し れ は し れ', [72, 72, 70, 72, 72, 68]), ('ひ か り よ り は や く', [68, 70, 72, 70, 68, 65, 67, 68]),
          ('と ま れ な い ま ま で', [67, 70, 70, 72, 70, 67, 65, 67]), ('あ い に い く よ', [67, 67, 68, 70, 68, 67])]
BRIDGE = [('し ず か な よ る', [60, 63, 65, 67, 65, 65]), ('ふ た り の こ え', [65, 63, 65, 68, 67, 68]),
          ('き え な い で', [70, 67, 70, 72, 70]), ('い ま だ け わ', [67, 68, 67, 63, 67])]
def block(lines, bar0, slow=False): return [n for j, (k, p) in enumerate(lines) for n in line(k, p, bar0 + 2 * j, slow)]
VERSE2 = [('で ん ぱ の う み で', [65, 65, 68, 67, 65, 63, 65]), ('し ん ご う お く る', [65, 68, 70, 68, 65, 63, 68]),
          ('と ど け と ど け', [70, 70, 67, 72, 70, 67]), ('き み の も と え', [67, 67, 68, 70, 68, 67])]
PRE = [('も う す ぐ だ よ', [63, 65, 67, 68, 67, 65])]
# sections (bars): intro 8 (verse over piano) | build 4 (pre-chorus + countdown) | dropA 16 (chorus + verse 2) | half 8 | dropB 16 (chorus x2), then a tape stop
I, Bu, A, H, Bd, END = 0, 8, 12, 28, 36, 52
sung = (block(VERSE, I) + block(PRE, Bu) + line('さ ん に い ち', [60, 63, 65, 67, 68], Bu + 2, slow=True)[:5]
        + block(CHORUS, A) + block(VERSE2, A + 8) + block(BRIDGE, H, slow=True) + block(CHORUS, Bd) + block(CHORUS, Bd + 8))
cfg = dict(batch_e.BC['squared'])
cfg.update(file='Static_Heart_inst', title='Static Heart', bpm=BPM, chords=['Fm', 'Db', 'Eb', 'Cm'], melody=[[], [], [], []], melodyB=[[], [], [], []],
           sections=[('intro', 8), ('build', 4), ('dropA', 16), ('half', 8), ('dropB', 16)], ending='custom', ending_fn=lambda *a: None, seed=777,
           extra=batch_e.BC['cubed']['extra'], patA='P4', patB='P3', kit=dict(batch_e.FUNK, crunch=3.0, punch=1.6, clap=.5),
           levels={'sub': .5, 'break': 1.35}, mus_gap=6.)
BE.build(cfg)
sr, inst = wavfile.read('Static_Heart_inst.wav'); inst = inst.astype(np.float32) / (32768 if inst.dtype == np.int16 else 1)
RULES = [(0, 8, 'weak', 'all'), (12, 20, 'power', 'first'), (28, 36, 'whisper', 'all'), (36, 44, 'scream', 'all'), (44, 52, 'power', 'first')]
v = teto2.sing(teto2.style_notes(sung, RULES), BPM, release='short', breaths=[0, 12])   # Teto's normal voice + her extra voicebanks   # the brighter Teto voice from Silly Trio (formants shifted up)
v = sosfilt(butter(2, 120, 'highpass', fs=SR, output='sos'), v)
BAR = 4 * BEAT * SR
def at(bar, beat=0.): return int((bar * 4 + beat) * BEAT * SR)
# ---- mix the voice and the beat first ----
g = np.ones(len(inst))
for b0, b1, gg in [(0, 8, 1.8), (8, 12, 1.5)]: g[int(b0 * BAR):int(b1 * BAR)] = gg
g = np.convolve(g, np.ones(int(BAR / 2)) / int(BAR / 2), 'same'); g[:int(BAR / 4)] = g[int(BAR / 4)]; inst = inst * g[:, None]
ir = np.random.default_rng(3).standard_normal(int(1. * SR)) * np.exp(-np.arange(int(1. * SR)) / SR / .2)
ir = sosfilt(butter(2, 3500, fs=SR, output='sos'), ir); ir /= np.abs(ir).sum() / 4
wet = fftconvolve(v, ir)[:len(v)] * .05
dl = int(BEAT * .75 * SR); echo = np.concatenate([np.zeros(dl), v[:-dl]]) * .08
voc = np.stack([v + wet + echo, v + wet + np.concatenate([np.zeros(dl // 3), echo[:-(dl // 3)]])], 1)
n = max(len(inst), len(voc)); mix = np.zeros((n, 2), np.float32); mix[:len(inst)] += inst
on = np.abs(v) > 1e-3; on = on[:min(len(on), len(inst))]
ri = np.sqrt((inst[:len(on)][on] ** 2).mean()); rv = np.sqrt((v[:len(on)][on] ** 2).mean())
mix[:len(voc)] += voc * (ri / rv) * 1.3 * VG
# ---- now glitch the WHOLE song (voice and beat together), on the beat ----
pre = int(.04 * SR)
def stutter(t, piece, reps):
    L = int(piece * BEAT * SR); seg = mix[t:t + L].copy(); seg[-64:] *= np.linspace(1, 0, 64)[:, None]
    for r in range(reps): mix[t + r * L:t + (r + 1) * L] = seg
def roll(t, beats_total, start=.25):
    pos, L = t, start; end = t + int(beats_total * BEAT * SR)
    while pos < end and L >= 1 / 32:
        n_ = int(L * BEAT * SR); seg = mix[t:t + n_].copy(); seg[-32:] *= np.linspace(1, 0, 32)[:, None]
        for _ in range(2):
            if pos + n_ > end: break
            mix[pos:pos + n_] = seg; pos += n_
        L /= 2
def crush(t0, t1, keep=6, bits=6):
    x = mix[t0:t1]; x = np.repeat(x[::keep], keep, axis=0)[:t1 - t0]; q = 2 ** (bits - 1); mix[t0:t1] = np.round(x * q) / q
def gate(t0, t1, per_beat=8):
    k = np.arange(t1 - t0); L = int(BEAT * SR / per_beat); mix[t0:t1] *= ((k // L) % 2 == 0)[:, None]
def rev(t, beats):
    L = int(beats * BEAT * SR); mix[t:t + L] = mix[t:t + L][::-1].copy()
def tapestop(t, beats):   # the whole song slows to a stop, then silence
    L = int(beats * BEAT * SR); rate = np.linspace(1, 0, L) ** 1.3; pos = t + np.cumsum(rate)
    for c in range(2): mix[t:t + L, c] = np.interp(pos, np.arange(len(mix)), mix[:, c])
    mix[t + L:] = 0
# the build: the countdown ends in a roll that throws you into the drop
roll(at(Bu + 3, 3) - pre, 1)
# first drop: chorus glitches (beat and voice together)
stutter(at(A) - pre, .25, 3)                  # 'ha-ha-ha-shire' (the whole band stutters)
crush(at(A + 2), at(A + 4), 5, 6)             # 'hikari yori hayaku': everything goes 8-bit
gate(at(A + 4), at(A + 4, 2))                 # 'tomare-' chopped (just half a bar)
roll(at(A + 7, 3) - pre, 1)                   # a short roll into verse 2 (after 'ikuyo' is sung)
# half-time: a lo-fi, crushed voice only (the half-time beat stays clean)
# (voice-only effect: re-crush the vocal layer lightly by mixing a crushed copy)
t0, t1 = at(H), at(H + 8); vv = voc[t0:t1] * (ri / rv) * 1.3; cc = np.round(np.repeat(vv[::3], 3, axis=0)[:t1 - t0] * 128) / 128
mix[t0:t1] += (cc - vv) * .8 * VG
rev(at(H + 7, 2), .5); roll(at(H + 7, 3) - pre, 1, .125)
# second drop: glitches on every other line, the rest clean so the words come through
for j in (0, 2, 4, 6):
    b = Bd + 2 * j; stutter(at(b) - pre, .25, 3)
crush(at(Bd + 2), at(Bd + 4)); rev(at(Bd + 11, 3), .5)
# the end: the last 'ikuyo' rolls, then the whole song tape-stops right as she finishes
roll(at(Bd + 15, 0) - pre, 2, .5); tapestop(at(Bd + 15, 2), 2)
mix = mix[:at(Bd + 15, 2) + int(2 * BEAT * SR) + int(.3 * SR)]
mix /= np.abs(mix).max() / .9
wavfile.write('Static_Heart' + SUF + '.wav', SR, (mix * 32767).astype(np.int16))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', 'Static_Heart' + SUF + '.wav', '-b:a', '256k', 'Static_Heart' + SUF + '.mp3'])
print('done', len(mix) / SR)
