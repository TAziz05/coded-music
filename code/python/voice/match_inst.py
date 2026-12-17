"""Instrumental versions: the beat under the verses is mixed quieter to leave room for the voice, so without her the
verses would drop in volume. This follows the sung version's loudness instead (a slow gain, smoothed over ~4 s, only
ever raising the beat), so the instrumental has the same shape as the song you already approved.
python match_inst.py sung.wav instrumental.wav out_name"""
import sys, subprocess, numpy as np
from scipy.io import wavfile
from scipy.ndimage import uniform_filter1d
def rd(p):
    sr, x = wavfile.read(p); x = x.astype(np.float64) / (32768 if x.dtype == np.int16 else 1)
    return sr, x if x.ndim > 1 else np.stack([x, x], 1)
sr, voc = rd(sys.argv[1]); _, ins = rd(sys.argv[2]); out = sys.argv[3]
n = min(len(voc), len(ins)); hop = sr // 20
def env(x):
    p = (x[:n] ** 2).mean(1); e = np.sqrt(uniform_filter1d(p, 2 * sr)[::hop] + 1e-10); return e
ev, ei = env(voc), env(ins)
loud = ev > ev.max() * .05
g = np.ones_like(ev); g[loud] = ev[loud] / ei[loud]
g /= np.percentile(g[loud], 15)   # the parts with no voice (intro, breaks) keep their level
g = np.clip(g, 1, 2.2); g = uniform_filter1d(g, 80)                                             # ~4 s smoothing, never quieter
gs = np.interp(np.arange(len(ins)), np.arange(len(g)) * hop, g)
y = ins * gs[:, None]; y /= np.abs(y).max() / .9
last = np.nonzero(np.abs(y).max(1) > 1e-3)[0][-1]; y = y[:min(len(y), last + sr // 2)]; n = min(n, len(y))   # no silent tail (e.g. after a tape stop)
wavfile.write(out + '.wav', sr, (y * 32767).astype(np.int16))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', out + '.wav', '-b:a', '256k', out + '.mp3'])
# report: loudness per 8 s chunk, sung vs instrumental
db = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9)
c = 8 * sr
print(out, ' '.join(f'{db(voc[i:i+c]) - db(voc[:n]):+.1f}/{db(y[i:i+c]) - db(y[:n]):+.1f}' for i in range(0, n - c // 2, c)))
