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
            if not syl[i][0] and syl[i - 1][2]: syl[i][0] = [syl[i - 1][2].pop()]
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
                    tails[i - 1] += [f'{pv} {pc[0]}'] + [k for k in pc[1:] if has(k)]
                    if len(o) > 1 and has(''.join(o)): tails[i - 1].append(''.join(o))
                    main = cv if o else v
                elif not o: main = f'{pv} {v}' if has(f'{pv} {v}') else v
                elif o == ['h'] and has(f'{pv} h{v}'): main = f'{pv} h{v}'
                else:
                    tails[i - 1].append(f'{pv} {o[0]}')
                    if len(o) > 1 and has(''.join(o)): tails[i - 1].append(''.join(o))
                    main = cv
            mains.append(main)
        o, v, c = syl[-1]   # phrase end
        if not c: tails[-1] = [f'{v} -']
        elif len(c) > 1 and has(f'{c[0]} {"".join(c[1:])}-'): tails[-1] = [f'{v} {c[0]}', f'{c[0]} {"".join(c[1:])}-']
        else: tails[-1] = [f'{v} {c[0]}-' if has(f'{v} {c[0]}-') else f'{v} {c[0]}']
        s0, _, m0, _ = ph[0]
        for j, h in enumerate(heads): out.append((s0 - b(pre_ms) * (len(heads) - j), b(pre_ms), m0, '=' + h))
        for i, ((s, d, m, _), main) in enumerate(zip(ph, mains)):
            last = i == len(ph) - 1
            tl = [b(end_ms) if last and k == len(tails[i]) - 1 else b(tail_ms) for k in range(len(tails[i]))]
            tl = [min(t, d * .35 / max(1, len(tl))) for t in tl] if not last else [min(t, d * .45 / max(1, len(tl))) for t in tl]
            md = d - sum(tl); out.append((s, md, m, '=' + main)); t = s + md
            for a, L in zip(tails[i], tl): out.append((t, L, m, '=' + a)); t += L
    for n in out: assert has(n[3][1:]), n
    return out
