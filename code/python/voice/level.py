"""Evens out section loudness in a finished mix with a slow gain (smoothed over ~4 s) so no section jumps in volume.
python level.py in.wav out_name [end_seconds_to_leave_alone]"""
import sys, subprocess, numpy as np
from scipy.io import wavfile
from scipy.ndimage import uniform_filter1d
sr, x = wavfile.read(sys.argv[1]); x = x.astype(np.float64) / 32768; out = sys.argv[2]; keep = float(sys.argv[3]) if len(sys.argv) > 3 else 6
hop = sr // 20; p = (x ** 2).mean(1); e = np.sqrt(uniform_filter1d(p, 3 * sr)[::hop] + 1e-10)
body = slice(0, len(e) - int(keep * 20)); tgt = np.median(e[body])
g = np.ones_like(e); g[body] = np.clip((tgt / e[body]) ** .7, .75, 1.5); g[body.stop:] = g[body.stop - 1]
g = uniform_filter1d(g, 80)
y = x * np.interp(np.arange(len(x)), np.arange(len(g)) * hop, g)[:, None]; y /= np.abs(y).max() / .9
wavfile.write(out + '.wav', sr, (y * 32767).astype(np.int16))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', out + '.wav', '-b:a', '256k', out + '.mp3'])
