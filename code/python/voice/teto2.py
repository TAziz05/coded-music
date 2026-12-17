"""UTAU-style singing, done the way OpenUtau does it, with the straycat resampler (MIT, by UtaUtaUtau).
Ported from OpenUtau's own rules (MIT): preutterance/overlap auto-fit (UPhoneme.ValidateOverlap), the 5-point
volume envelope (ValidateEnvelope), the resampler length/skip maths (ResamplerItem) and the wavtool that adds the
pieces together (SharpWavtool); default portamento (-40 ticks, 80 long, S-curve) and auto vibrato (notes longer
than a quarter: last 75%, 175 ms period, 25 cents deep, 10% fade in and out).  No AI anywhere: WORLD vocoder only."""
import os, sys, tempfile, logging, numpy as np
from scipy.io import wavfile
sys.path.insert(0, '/home/claude/ext/straycat'); logging.disable(logging.CRITICAL)
import straycat
from teto import VCV, CV, vowel
SR = 44100
NAMES = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
B64 = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/'
def note_name(m): return f'{NAMES[m % 12]}{m // 12 - 1}'
def enc12(v):
    v = int(max(-2048, min(2047, round(v)))) & 0xFFF
    return B64[v >> 6] + B64[v & 63]
def find(alias):
    return VCV.get(alias) or CV.get(alias) or EXT.get(alias)
# Teto's extra voicebanks (all free from kasaneteto.jp, same terms): each style is picked with an alias suffix, like UTAU does
import glob
from teto import load_oto
EXT_ROOT = '/home/claude/teto2'
EXT = {}
for _f in sorted(glob.glob(EXT_ROOT + '/*/*/*/oto.ini')):
    for _k, _v in load_oto(os.path.dirname(_f)).items(): EXT.setdefault(_k, _v)
STYLES = {'weak': '弱', 'smooth': '滑', 'scream': '↑', 'whisper': '囁', 'power': '力', 'edge': "'"}
BREATHS = [EXT.get(b) for b in ('息1', '息2', '息3') if EXT.get(b)]
def phones_for(notes):
    """notes: (start_beat, beats, midi, kana)."""
    out, prev_v, prev_end = [], None, None
    for i, n in enumerate(notes):
        s, d, m, k = n[:4]; st = STYLES.get(n[4], n[4]) if len(n) > 4 and n[4] else ''
        adjacent = prev_end is not None and abs(s - prev_end) < 1e-6
        e = None
        if k.startswith('='):   # an exact alias (English VCCV phones from english.py)
            e = find(k[1:])
            if e is None: raise KeyError(k)
            out.append(dict(s=s, d=d, m=m, k=k, oto=e)); prev_v, prev_end = None, s + d; continue
        if st:   # the style's own sample first (e.g. 'a か力', '- か↑', 'か囁'), else the normal voice
            e = (find(f'{prev_v} {k}{st}') if adjacent and prev_v else None) or (find(f'- {k}{st}') if not adjacent else None) or find(f'{k}{st}')
        e = e or (find(f'{prev_v} {k}') if adjacent and prev_v else None) or find(f'- {k}') or find(k)
        if e is None: raise KeyError(k)
        out.append(dict(s=s, d=d, m=m, k=k, oto=e)); prev_v, prev_end = vowel(k), s + d
    return out
def sing(notes, bpm, flags='', release='long', breaths=True):
    """breaths: True (before every line with room), False, or a list of bars: only lines starting in those bars get one."""
    """release: 'long' lets a line's last note ring and die away; 'short' ends it crisply (for fast songs)."""
    beat_ms = 60000 / bpm; tick_ms = beat_ms / 480
    P = phones_for(notes)
    for p in P: p['pos'] = p['s'] * beat_ms; p['dur'] = p['d'] * beat_ms; p['end'] = p['pos'] + p['dur']
    # --- preutterance / overlap auto-fit (OpenUtau UPhoneme.ValidateOverlap) ---
    for i, p in enumerate(P):
        path, off, cons, cut, opre, oovl = p['oto']
        pre, ovl = opre, oovl; p['adjacent'] = False
        if i:
            q = P[i - 1]; gap = p['pos'] - q['end']; mx = pre
            if gap <= 1e-6:
                p['adjacent'] = True
                if ovl > 0 and pre - ovl > q['dur'] * .5 and not p['k'].startswith('='): mx = q['dur'] * .5 / (pre - ovl) * pre   # (English VCCV phones only need the phone before to be as long as their lead-in)
                mx = min(mx, q['dur'])
            elif gap < pre: mx = gap
            if pre > mx: r = mx / pre if pre > 0 else 0; pre = mx; ovl *= r
            if ovl < 0: ovl = max(ovl, min(0, 35 - q['dur'] + pre))
        p['pre'], p['ovl'] = max(0, pre), ovl
        if i:
            q = P[i - 1]
            if q['dur'] - p['pre'] < 5: p['ovl'] = max(p['ovl'], 5 - (q['dur'] - p['pre']))
            q['tailIntrude'] = max(p['pre'], p['pre'] - p['ovl']) if p['adjacent'] else 0
            q['tailOverlap'] = max(p['ovl'], 0) if p['adjacent'] else 0
            p['overlapped'] = p['adjacent'] and p['ovl'] > 0
    # --- envelopes (ValidateEnvelope): fade in = overlap (or 5 ms), fade out = next overlap (or 35 ms) ---
    for i, p in enumerate(P):
        nxt = P[i + 1] if i + 1 < len(P) else None
        fin = p['ovl'] if p.get('overlapped') else 30   # a line's first syllable eases in over 30 ms (OpenUtau's 5 ms felt sudden)
        fout = p.get('tailOverlap', 0) if (nxt and nxt.get('overlapped')) else 35
        x0 = -p['pre']; x1 = max(x0 + 5, x0 + fin); x2 = max(0, x1)
        x4 = p['dur'] - p.get('tailIntrude', 0) + p.get('tailOverlap', 0); x3 = max(x2, x4 - fout)
        p['env'] = [(x0, 0), (x1, 1), (x2, 1), (x3, 1), (x4, 0)]
        if not p.get('adjacent') and x0 < -45 and not p['k'].startswith('='):   # (not for English: its first consonants need to be heard, like the s in 'say')   # a line's first consonant (like the s in さ) at 40%, so it doesn't jump out
            p['env'] = [(x0, 0), (x0 + 30, .4), (-10, .4), (0, 1)] + ([(x3, 1)] if x3 > 0 else []) + [(x4, 0)]
        if not (nxt and nxt.get('adjacent')):   # a line's last note: let it ring a little past the note and die away gently
            head = p['env'][:-2]
            if release == 'short': p['env'] = head + [(p['dur'] - 45, 1), (p['dur'] + 25, 0)]
            else:
                rel = min(200., p['dur'] * .4)
                p['env'] = head + [(p['dur'] - rel, 1), (p['dur'] + 40, .4), (p['dur'] + 170, .1), (p['dur'] + 260, 0)]
    # --- the phrase pitch curve (cents), one point per 5 ticks: notes + S-curve portamento + auto vibrato ---
    total = max(p['end'] for p in P) + 2000; T = np.arange(0, total, 5 * tick_ms)
    cur = np.full(len(T), float(P[0]['m'] * 100))
    sung = [p for p in P if not p.get('tail')]
    for p in sung: cur[T >= p['pos'] + -40 * tick_ms] = p['m'] * 100
    for a, b in zip(sung, sung[1:]):
        if abs(b['pos'] - a['end']) > 1e-6: continue
        t0 = b['pos'] - 40 * tick_ms; t1 = t0 + 80 * tick_ms; w = (T >= t0) & (T < t1)
        x = (T[w] - t0) / (t1 - t0); cur[w] = a['m'] * 100 + (b['m'] - a['m']) * 100 * (x * x * (3 - 2 * x))
    for p in sung:
        if p['d'] * 480 < 481: continue
        L = p['dur'] * .75; v0 = p['end'] - L; w = (T >= v0) & (T < p['end'])
        tt = T[w] - v0; fade = np.minimum(1, np.minimum(tt / (L * .1), (L - tt) / (L * .1)))
        cur[w] += 25 * np.sin(2 * np.pi * tt / 175) * fade
    # --- render every piece with straycat and add them up (ResamplerItem + SharpWavtool) ---
    out = np.zeros(int(total / 1000 * SR)); tmp = tempfile.mkdtemp()
    for i, p in enumerate(P):
        path, off, cons, cut, opre, oovl = p['oto']
        skip = opre - p['pre']                                  # the part of the sample a shortened lead-in skips
        need = p['env'][-1][0] + p['pre'] + skip; need = max(need, cons)   # long enough to cover the whole envelope (incl. a line-end release); need = np.ceil(need / 50 + .5) * 50
        lead = opre                                             # pitch points start where the sample starts
        t_start = p['pos'] - lead; n = int(np.ceil(((p['pos'] + p['env'][-1][0]) - t_start) / (5 * tick_ms))) + 1
        ts = t_start + np.arange(n) * 5 * tick_ms
        pb = np.interp(ts, T, cur) - p['m'] * 100
        pstr = ''.join(enc12(v) for v in pb) if len(pb) > 1 else 'AAAA'
        of = os.path.join(tmp, f'{i}.wav')
        straycat.Resampler(path, of, note_name(p['m']), 100, flags, off, int(need - cons), cons, cut, 100, 0, f'!{bpm:.2f}', pstr)
        sr, y = wavfile.read(of); y = y.astype(np.float64) / (32768 if y.dtype == np.int16 else 1)
        if y.ndim > 1: y = y.mean(1)
        sk = int(skip * SR / 1000); env = [((x + p['pre']) * SR / 1000 + sk, g) for x, g in p['env']]
        idx = np.arange(len(y)); xs, gs = zip(*env); y = y * np.interp(idx, xs, gs, left=0, right=0)
        pos = int((p['pos'] - p['pre']) * SR / 1000) - sk
        a = max(0, -pos); y = y[a:]; pos = max(0, pos)
        out[pos:pos + len(y)] += y[:len(out) - pos]
    # --- breaths: her recorded in-breaths (extra voicebank) before each new line, when there's room for one ---
    if breaths and BREATHS:
        peak = np.abs(out).max(); rng = np.random.default_rng(5)
        for i, p in enumerate(P):
            if i and P[i - 1]['end'] > p['pos'] - 1: continue          # not the start of a line
            if breaths is not True and not any(abs(p['s'] - 4 * b) < 1.01 for b in breaths): continue
            onset = p['pos'] - p['pre']; gap = onset - (P[i - 1]['end'] + 60 if i else -1e9)
            if gap < 280: continue
            path, off, cons, cut, pre_, ovl_ = BREATHS[int(rng.integers(len(BREATHS)))]
            sr_, b = wavfile.read(path); b = b.astype(np.float64); b = b.mean(1) if b.ndim > 1 else b
            a0 = int(off * sr_ / 1000); a1 = len(b) - int(cut * sr_ / 1000) if cut >= 0 else a0 + int(-cut * sr_ / 1000)
            b = b[a0:a1]; nz = np.nonzero(np.abs(b) > np.abs(b).max() * .05)[0]
            if not len(nz): continue
            b = b[nz[0]:nz[-1]]; L = min(len(b), int((min(gap, 600) - 40) * SR / 1000))
            if L < 2000: continue
            b = b[-L:]; b *= np.minimum(1, np.minimum(np.arange(L) / 1500, (L - np.arange(L)) / 600))
            b = b / (np.abs(b).max() + 1e-9) * peak * .18
            e0 = int((onset - 25) * SR / 1000); s0 = e0 - L
            if s0 >= 0: out[s0:e0] += b[:e0 - s0]
    return out / (np.abs(out).max() + 1e-9) * .8
def style_notes(notes, rules):
    """rules: (from_bar, to_bar, style, which) with which = 'all' | 'first' (first syllable of each line) | 'last' | 'long' (>= 1 beat)."""
    out = []
    for i, n in enumerate(notes):
        s, d, m, k = n[:4]; st = n[4] if len(n) > 4 else ''
        first = i == 0 or abs(notes[i - 1][0] + notes[i - 1][1] - s) > 1e-6
        last = i == len(notes) - 1 or abs(s + d - notes[i + 1][0]) > 1e-6
        for b0, b1, style, which in rules:
            if b0 * 4 <= s < b1 * 4 and (which == 'all' or (which == 'first' and first) or (which == 'last' and last) or (which == 'long' and d >= 1)):
                st = style
        out.append((s, d, m, k, st))
    return out
