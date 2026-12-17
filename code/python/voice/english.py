"""English for Teto's English voicebank (VCCV, X-SAMPA aliases like '- naI', 'aI t', 'st', 'aI t-').
Each sung syllable is written 'onset.vowel.coda' (e.g. 'n.aI.t' for night, '.{.t' for at, 'skr.i.n' for screen).
A phrase (notes that touch) becomes UTAU phones the way VCCV is sung: the syllable's CV sample starts on its note, and the
links between syllables ('V C' transitions and consonant clusters) go at the end of the note before, so the words join up.
Liaison: a coda consonant moves onto a following vowel ('screen is' -> 'scree.nis'), like singers do."""
import re
import teto2
VOW = ['aI', 'aU', 'eI', 'oU', 'OI', '@', '{', '3', 'A', 'E', 'e', 'I', 'i', 'O', 'o', 'U', 'u', 'V', 'a']
def cons(s): return re.findall(r'tS|dZ|[a-zA-Z]', s)
def has(a): return teto2.find(a) is not None
def need(a):   # how long the phone before this one must be, so OpenUtau's overlap rule doesn't cut this phone's consonant short
    o = teto2.find(a); return o[4] + 10
def parse(spec):
    o, v, c = spec.split('.'); assert v in VOW, spec
    return [cons(o), v, cons(c)]
def phonemize(notes, bpm, tail_ms=95, end_ms=230, pre_ms=110):
    """notes: (start_beat, beats, midi, 'o.v.c') -> phones (start, beats, midi, '=alias') for teto2.sing."""
    b = lambda ms: ms / 1000 * bpm / 60
    phrases, cur = [], []
    for n in notes:
        if cur and abs(cur[-1][0] + cur[-1][1] - n[0]) > 1e-6: phrases.append(cur); cur = []
        cur.append(n)
    if cur: phrases.append(cur)
    out = []
    for ph in phrases:
        syl = [parse(n[3]) for n in ph]
        for i in range(1, len(syl)):   # liaison
            if not syl[i][0] and syl[i - 1][2] and syl[i - 1][2][-1] != 'N': syl[i][0] = [syl[i - 1][2].pop()]   # 'sing it' keeps its ng
        heads, mains, tails = [], [], [[] for _ in syl]
        for i, (o, v, c) in enumerate(syl):
            cv = ''.join(o[-1:]) + v
            if i == 0:   # phrase start
                if not o: main = '- ' + v
                elif len(o) == 1: main = '- ' + cv if has('- ' + cv) else cv; heads = [] if main.startswith('-') else ['- ' + o[0]]
                else:
                    cl = ''.join(o); heads = ['- ' + cl] if has('- ' + cl) else ['- ' + o[0]] + ([cl] if has(cl) else [])
                    main = cv
            else:
                po, pv, pc = syl[i - 1]
                if pc:   # previous syllable ends in a consonant: 'V C' then any extra coda consonants on their own
                    tails[i - 1] += [f'{pv} {pc[0]}']   # only the first coda consonant: extra lone consonants came out as hisses
                    if len(o) > 1 and has(''.join(o)): tails[i - 1].append(''.join(o))
                    main = cv if o else (f'{pc[0]} {v}' if has(f'{pc[0]} {v}') else v)
                elif not o: main = f'{pv} {v}' if has(f'{pv} {v}') else v
                elif o == ['h'] and has(f'{pv} h{v}'): main = f'{pv} h{v}'
                else:
                    tails[i - 1].append(f'{pv} {o[0]}')
                    if len(o) > 1 and has(''.join(o)): tails[i - 1].append(''.join(o))
                    main = cv
            mains.append(main)
        o, v, c = syl[-1]   # phrase end
        if not c: tails[-1] = [f'{v} -']
        elif len(c) > 1 and c[0] in 'nlr' and has(f'{c[0]} {"".join(c[1:])}-'): tails[-1] = [f'{v} {c[0]}', f'{c[0]} {"".join(c[1:])}-']
        else: tails[-1] = [f'{v} {c[0]}-' if has(f'{v} {c[0]}-') else f'{v} {c[0]}']
        s0, _, m0, _ = ph[0]
        hd = [max(b(pre_ms), b(need(x))) for x in heads[1:] + [mains[0]]]
        t = s0 - sum(hd)
        for h, L in zip(heads, hd): out.append((t, L, m0, '=' + h)); t += L
        for i, ((s, d, m, _), main) in enumerate(zip(ph, mains)):
            last = i == len(ph) - 1; tw = tails[i]
            nxt = tw[1:] + ([] if last else [mains[i + 1]])
            tl = [b(end_ms) if last and k == len(tw) - 1 else max(b(tail_ms), b(need(nxt[k]))) for k in range(len(tw))]
            cap = d * (.45 if last else .55)
            if sum(tl) > cap: tl = [x * cap / sum(tl) for x in tl]
            md = d - sum(tl); out.append((s, md, m, '=' + main)); t = s + md
            for a, L in zip(tw, tl): out.append((t, L, m, '=' + a)); t += L
    for n in out: assert has(n[3][1:]), n
    return out

def even(v, sr=44100):
    """Evens out syllable loudness (the English samples were recorded at different levels, so words jumped in and out)
    and tames the s sounds a little."""
    import numpy as np
    from scipy.ndimage import uniform_filter1d
    from scipy.signal import butter, sosfilt
    hi = sosfilt(butter(2, 5000, 'highpass', fs=sr, output='sos'), v); v = v - .45 * hi
    e = np.sqrt(uniform_filter1d(v ** 2, int(.04 * sr)) + 1e-12); floor = e.max() * .04
    tgt = np.percentile(e[e > floor], 70)
    g = np.where(e > floor, np.clip((tgt / e) ** .7, .6, 2.2), 1.)
    g = uniform_filter1d(g, int(.03 * sr)); y = v * g
    return y / (np.abs(y).max() + 1e-9) * .8
