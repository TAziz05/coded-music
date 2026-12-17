"""Sing with an UTAU voicebank (Kasane Teto's 連続音 / 単独音 by default): the classic UTAU method, done in Python.
Each note's syllable is cut from the voicebank using oto.ini, its vowel is stretched to the note length, and it is
retuned to the melody with the WORLD vocoder (plain signal processing, no AI). The voicebank files stay local."""
import os, numpy as np, pyworld as pw
from scipy.io import wavfile
VB = '/home/claude/teto/重音テト音声ライブラリー'
SR = 44100; FP = 5.   # WORLD frame period (ms)
ROWS = {'a': 'あかさたなはまやらわがざだばぱぁゃ', 'i': 'いきしちにひみりぎじぢびぴぃ', 'u': 'うくすつぬふむゆるぐずづぶぷぅゅゔ',
        'e': 'えけせてねへめれげぜでべぺぇ', 'o': 'おこそとのほもよろをごぞどぼぽぉょ', 'n': 'ん'}
def vowel(k):
    for v, s in ROWS.items():
        if k[-1] in s: return v
    return 'a'
def load_oto(folder):
    d = {}
    for line in open(os.path.join(folder, 'oto.ini'), encoding='shift_jis', errors='replace'):
        if '=' not in line: continue
        f, rest = line.strip().split('=', 1); p = rest.split(',')
        if len(p) < 6: continue
        al = p[0] or os.path.splitext(f)[0].lstrip('_')
        d.setdefault(al, (os.path.join(folder, f),) + tuple(float(x or 0) for x in p[1:6]))
    return d
VCV = load_oto(VB + '/重音テト連続音'); CV = load_oto(VB + '/重音テト単独音')
_cache = {}
def analyze(path):
    if path not in _cache:
        sr, x = wavfile.read(path); x = x.astype(np.float64) / 32768
        f0, t = pw.harvest(x, sr, f0_floor=120, f0_ceil=900, frame_period=FP)   # harvest finds her pitch more reliably than dio
        _cache[path] = (x, f0, pw.cheaptrick(x, f0, t, sr), pw.d4c(x, f0, t, sr))
    return _cache[path]
def pick_start(kana):
    """A line's first syllable: her 連続音 recordings have no line-start samples, and the 単独音 set was recorded
    separately (it sounds farther away). So borrow a 連続音 sample and start it in the quiet gap just before the consonant."""
    for pv in 'aoeiu':
        e = VCV.get(f'{pv} {kana}')
        if not e: continue
        path, off, cons, cut, pre, ovl = e
        x, f0, sp, ap = analyze(path); a = int((off + max(ovl, 0, pre - 130)) / FP); b = int((off + pre - 60) / FP)   # start 60-130 ms before the vowel: the consonant, not the old vowel
        if b - a < 3: continue
        E = sp[a:b].sum(1); j = a + int(np.argmin(E))        # the quietest frame between the old vowel and this syllable
        t = j * FP - off
        return (path, off + t, max(cons - t, 20.), cut + t if cut < 0 else cut, pre - t, 0.)
    return None
def pick(prev_v, kana):
    if not prev_v:
        e = pick_start(kana)
        if e: return e
    for al in ([f'{prev_v} {kana}'] if prev_v else []) + [f'- {kana}' if not prev_v else '', kana, f'* {kana}']:
        if al and al in VCV: return VCV[al]
        if al and al in CV: return CV[al]
    raise KeyError(kana)
def mtof(m): return 440 * 2 ** ((m - 69) / 12)
def render_note(entry, out_ms, prev_hz, hz, vib=1.):
    """(entry's offset/preutterance may already be shortened by sing() to fit a short previous note)"""
    """entry = (wav, offset, consonant, cutoff, preutter, overlap); returns audio of out_ms length, retuned to hz"""
    path, off, cons, cut, pre, ovl = entry
    x, f0, sp, ap = analyze(path)
    nfr = len(f0); a = int(off / FP)
    b = a + int(-cut / FP) if cut < 0 else nfr - int(cut / FP)
    b = max(b, a + int(cons / FP) + 2); b = min(b, nfr)
    fixed = int(cons / FP); n_out = max(2, int(out_ms / FP))
    # only stretch the steady part of the vowel: stop before her recorded vowel starts fading out
    E = sp.sum(1); va = min(a + fixed, b - 2)
    strong = np.nonzero(E[va:b] > .4 * E[va:b].max())[0]
    if len(strong) > 3: b = va + strong[-1] + 1
    # frame map: the consonant plays at normal speed, the vowel part stretches (slowly, smoothly) to fill the note
    vlen = max(1, b - (a + fixed))
    idx = np.concatenate([np.arange(a, min(a + fixed, b)), a + fixed + np.linspace(0, vlen - 1, max(1, n_out - fixed))])[:n_out]
    if len(idx) < n_out: idx = np.concatenate([idx, np.full(n_out - len(idx), idx[-1])])
    i0 = np.floor(idx).astype(int); fr = (idx - i0)[:, None]; i1 = np.minimum(i0 + 1, nfr - 1)
    sp2 = sp[i0] * (1 - fr) + sp[i1] * fr; ap2 = ap[i0] * (1 - fr) + ap[i1] * fr
    # keep the vowel at a steady strength while it is stretched (so a long note doesn't sound like it's dying)
    vow = idx >= a + fixed
    if vow.any():
        Ev = sp2.sum(1); ref = np.median(Ev[vow])
        sp2 = sp2 * np.where(vow, np.clip(ref / (Ev + 1e-12), .25, 4.), 1.)[:, None]
    of = f0[i0]
    # the vowel is always sung (voiced): if the pitch tracker lost it, WORLD would fill those frames with noise (the windy sound)
    voiced = (of > 0) | (idx >= a + fixed + 2)
    ap2 = np.where(voiced[:, None], ap2 ** 2, ap2)   # less breath noise in sung frames
    med = np.median(f0[a:b][f0[a:b] > 0]) if (f0[a:b] > 0).any() else 1.
    t = np.arange(n_out) * FP / 1000; t_note = t - pre / 1000
    glide = np.exp(-np.maximum(t_note, 0) / .035); base = hz * (1 - glide) + (prev_hz or hz) * glide
    vibr = 1 + vib * .012 * np.sin(2 * np.pi * 5.8 * t_note) * np.clip((t_note - .25) / .35, 0, 1)
    tgt = base * vibr * (np.where(voiced, of / med, 1.) ** .25)   # keep a little of her natural pitch movement
    y = pw.synthesize(np.where(voiced, tgt, 0.), np.ascontiguousarray(sp2), np.ascontiguousarray(ap2), SR, FP)[:int(out_ms * SR / 1000)]
    # every syllable at the same loudness: level the sung vowel part to a fixed RMS
    v0 = int(min(len(y) - 1, max(pre, cons) / 1000 * SR)); body = y[v0:]
    if len(body) > 200: y *= min(4., .1 / (np.sqrt((body ** 2).mean()) + 1e-6))   # (capped, so a short note's consonant never gets blown up)
    return y
def sing(notes, bpm):
    """notes: list of (start_beat, beats, midi, kana). Phrases break at rests. Returns mono audio at 44.1 kHz."""
    beat = 60 / bpm; total = max(s + d for s, d, *_ in notes) * beat + 2
    out = np.zeros(int(total * SR)); prev_v, prev_hz, prev_end = None, None, -1
    ents = []
    for i, (s, d, m, k) in enumerate(notes):
        if s > prev_end + 1e-6: prev_v = None   # a rest: start the next phrase fresh
        e = pick(prev_v, k); ents.append((s, d, m, k, e, prev_v is None)); prev_v = vowel(k); prev_end = s + d
    # UTAU's rule for fast notes: a syllable's lead-in (its preutterance) can't eat more than half of the note before it,
    # otherwise two syllables play on top of each other. Shorten the lead-in and skip into the sample by the same amount.
    fixed = []
    for i, (s, d, m, k, e, new) in enumerate(ents):
        path, off, cons, cut, pre, ovl = e
        room = (d if new else ents[i - 1][1]) * beat * 1000 * .5
        if not new and pre - ovl > room:
            pre2 = max(room + ovl * room / max(pre - ovl, 1), min(pre, 90.))   # never cut into the consonant itself (keep ~90 ms)
            ovl2 = min(ovl, pre2 * .4); skip = pre - pre2
            e = (path, off + skip, max(cons - skip, 25.), cut + skip if cut < 0 else cut, pre2, ovl2)
        fixed.append((s, d, m, k, e, new))
    ents = fixed
    for i, (s, d, m, k, e, new) in enumerate(ents):
        pre, ovl = e[4], e[5]
        start_ms = s * beat * 1000 - pre
        nxt = ents[i + 1] if i + 1 < len(ents) and not ents[i + 1][5] else None
        end_ms = (nxt[0] * beat * 1000 - nxt[4][4] + nxt[4][5]) if nxt else (s + d) * beat * 1000 + 60
        y = render_note(e, end_ms - start_ms, None if new else prev_hz, mtof(m))
        n = len(y); fi = max(1, int(ovl * SR / 1000)); fo = max(1, int((nxt[4][5] if nxt else 60) * SR / 1000))
        fi, fo = min(fi, n // 2), min(fo, n // 2)
        if fi: y[:fi] *= np.linspace(0, 1, fi)
        if fo: y[n - fo:] *= np.linspace(1, 0, fo)
        p0 = int(start_ms * SR / 1000)
        if p0 < 0: y = y[-p0:]; p0 = 0
        out[p0:p0 + len(y)] += y[:len(out) - p0]; prev_hz = mtof(m)
    return out / (np.abs(out).max() + 1e-9) * .8
