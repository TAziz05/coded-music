"""The Teto songs made after the first four (each a different genre), including the English and bilingual ones:
  paper  - 'Paper Plane Wish' (かみひこうき): a slow piano ballad, Teto's normal voice, long gentle endings
  candy  - 'Candy Static' (キャンディスタティック): bright hyperpop with the bright voice (g-18), the whole song stutters with her
  drive  - 'Night Drive Radio' (ナイトドライブ): darkwave synth-pop with the dark voice (g+22)
Original lyrics and hand-written melodies. Run in the output folder: python teto_new.py paper candy drive"""
import sys, os, numpy as np, subprocess
sys.path.insert(0, '/home/claude/render'); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from themes import *
import teto2
INST = bool(os.environ.get('INST'))   # INST=1 renders the instrumental version (same mix and glitches, no voice)
VG, SUF = (0., '_instrumental') if INST else (1., '_test')
from scipy.io import wavfile
from scipy.signal import fftconvolve, butter, sosfilt
SR = 44100
TM = {4: [0, 1, 2, 3], 5: [0, 1, 2, 3, 4], 6: [0, .5, 1, 2, 2.5, 3], 7: [0, .5, 1, 1.5, 2, 2.5, 3], 8: [0, .5, 1, 1.5, 2, 2.5, 3, 3.5], 9: [0, .5, 1, 1.5, 2, 2.5, 3, 3.5, 4]}
def line(kana, pitches, bar, last):
    ks = kana.split(); tm = TM[len(ks)]; assert len(ks) == len(pitches), kana
    return [(bar * 4 + t, (tm[i + 1] - t) if i + 1 < len(ks) else last(t), p, k) for i, (t, p, k) in enumerate(zip(tm, pitches, ks))]
SONGS = {
 'paper': dict(title='Paper Plane Wish', file='Paper_Plane_Wish', bpm=80, flags='', release='long', last=lambda t: 6.5 - t,
   V=['C', 'G', 'Am', 'F'], C=['F', 'G', 'Em', 'Am', 'F', 'G', 'C', 'C'],
   verse1=[('か み ひ こ う き', [64, 64, 67, 69, 67, 64]), ('そ ら に な げ て', [62, 64, 65, 67, 65, 62]),
           ('ね が い を ひ と つ', [64, 64, 67, 69, 71, 69, 67]), ('か ぜ に の せ た', [69, 67, 65, 64, 62, 60])],
   chorus=[('と ど け と ど け', [69, 69, 71, 72, 71, 69]), ('き み の ま ち ま で', [67, 67, 69, 71, 69, 67, 67]),
           ('な み だ も い つ か', [65, 65, 67, 69, 67, 65, 64]), ('ひ か り に な る', [62, 64, 65, 67, 64, 60])],
   verse2=[('あ め の ひ も', [64, 64, 67, 69, 67]), ('か ぜ の ひ も', [62, 64, 65, 67, 65]),
           ('き み を お も う', [64, 67, 69, 71, 69, 67]), ('こ の そ ら の し た', [69, 67, 65, 64, 62, 64, 60])],
   keys=(['piano', 'pad'], ['piano', 'strings']), drums=(None, 'halfpop'), bass=('long', 'long'), lead='flute', end='ringlong', rules=[], breaths=[4, 12, 32]),
 'candy': dict(title='Candy Static', file='Candy_Static', bpm=155, flags='g-18', release='short', last=lambda t: 1.,
   V=['D', 'A', 'Bm', 'G'], C=['G', 'A', 'F#m', 'Bm', 'G', 'A', 'D', 'D'],
   verse1=[('あ め だ ま ぱ ち ぱ ち', [66, 66, 69, 71, 69, 66, 69, 71]), ('き ら き ら ひ か る', [71, 71, 69, 71, 69, 66, 64]),
           ('ぴ ん く の そ ら で', [66, 66, 69, 71, 69, 66, 66]), ('お ど ろ う よ', [69, 71, 69, 66, 62])],
   chorus=[('す き す き だ い す き', [69, 69, 71, 69, 66, 69, 71, 69]), ('と ま ら な い', [71, 69, 66, 64, 66]),
           ('い つ ま で も', [66, 69, 71, 69, 66]), ('き み と お ど る', [64, 66, 69, 71, 69, 66])],
   verse2=[('ほ し く ず ぱ ら ぱ ら', [66, 66, 69, 71, 69, 66, 69, 71]), ('ゆ め の な か ま で', [71, 71, 69, 71, 69, 66, 64]),
           ('て を つ な い で', [66, 66, 69, 71, 69, 66]), ('と ん で い こ う', [69, 71, 69, 66, 64, 62])],
   keys=(['plastic', 'pad'], ['futurebass', 'plastic']), drums=('hyper', 'hyper'), bass=('808', '808'), lead='plastic', end='tapestop', glitch=True, rules=[(4, 12, 'edge', 'first'), (24, 32, 'edge', 'first')], encore=True),
 'drive': dict(title='Night Drive Radio', file='Night_Drive_Radio', bpm=118, flags='g+22', release='long', last=lambda t: 1.5,
   V=['Am', 'F', 'C', 'G'], C=['F', 'G', 'Em', 'Am', 'F', 'G', 'Am', 'Am'],
   verse1=[('よ る の み ち を', [57, 57, 60, 62, 60, 57]), ('ひ と り で は し る', [60, 60, 62, 64, 62, 59, 57]),
           ('ま ち の あ か り が', [64, 64, 67, 69, 67, 64, 62]), ('う し ろ に き え る', [62, 60, 59, 57, 59, 60, 57])],
   chorus=[('ど こ ま で も', [69, 69, 67, 64, 67]), ('こ の ま ま で', [64, 64, 62, 60, 62]),
           ('あ さ が く る ま で', [60, 62, 64, 67, 64, 62, 64]), ('は し り つ づ け る', [69, 67, 64, 62, 60, 59, 57])],
   verse2=[('ら じ お か ら', [57, 60, 62, 60, 57]), ('ふ る い う た', [60, 62, 64, 62, 60]),
           ('き み の こ え に', [64, 67, 69, 67, 64, 62]), ('に て い る き が し た', [62, 62, 60, 59, 57, 59, 60, 57])],
   keys=(['synthwave', 'pad'], ['synthwave', 'dark']), drums=('gated', 'gated'), bass=('synth8', 'synth8'), lead='saw80s', end='echo', rules=[], breaths=[4, 12, 32], shift=3),
 'round': dict(ride=True, vgain=1.35, end_chord='G', end_piano=True, title='One More Round', file='One_More_Round', bpm=124, flags='', release='long', last=lambda t: 5.5 - t, english=True,
   V=['Em', 'C', 'G', 'D'], C=['C', 'D', 'G', 'Em', 'C', 'D', 'G', 'G'],
   verse1=[('l.eI.t .{.t n.aI.t D.@. skr.i.n .I.z br.aI.t', [67, 67, 69, 71, 69, 67, 64]), ('.aI. k.{.n h.I.r j.u. .A.n D.@. l.aI.n', [64, 64, 67, 69, 67, 64, 62]),
           ('w.E.n w.i. f.O.l w.i. tr.aI. .@. g.eI.n', [67, 67, 69, 71, 72, 71, 69]), ('w.V.n m.O.r r.aU.nd w.i.l b.i. .O.l r.aI.t', [71, 69, 67, 64, 67, 69, 67])],
   chorus=[('h.oU.ld .A.n h.oU.ld .A.n', [71, 72, 71, 67]), ('w.I.r n.A.t d.V.n t.@. n.aI.t', [69, 69, 67, 64, 67]),
           ('st.eI. w.I.D m.i. st.eI. w.I.D m.i.', [67, 69, 71, 67, 69, 71]), ('w.i. w.I.l m.eI.k .I.t r.aI.t', [72, 71, 69, 71, 67])],
   verse2=[('d.aU.n t.u. t.u. .I.ts m.i. .{.nd j.u.', [67, 67, 69, 71, 69, 67, 64]), ('st.O.rm .I.z kl.oU. s.I.N .I.n s.oU. f.{.st', [64, 64, 67, 69, 67, 64, 62]),
           ('t.eI.k m.aI. h.{.nd .{.nd d.oU.nt l.E.t g.oU.', [67, 67, 69, 71, 72, 71, 69]), ('D.I.s k.U.d b.i. D.@. w.V.n D.{.t l.{.sts', [71, 69, 67, 64, 67, 69, 67])],
   keys=(['pluck', 'pad'], ['power', 'gbarp']), drums=('halfpop', 'rock'), bass=('octave', 'octave'), lead='saw80s', end='ringlong', rules=[], breaths=[4, 12, 32]),
 'bridge': dict(ride=True, vgain=1.3, title='Kotoba Bridge', file='Kotoba_Bridge', bpm=120, flags='', release='long', last=lambda t: 5.5 - t,
   V=['G', 'D', 'Em', 'C'], C=['C', 'D', 'Bm', 'Em', 'C', 'D', 'G', 'G'],
   verse1=[('こ と ば が ち が う', [64, 64, 67, 69, 67, 64, 62]), ('き も ち は お な じ', [62, 64, 67, 69, 71, 69, 67]),
           ('き み の こ え を', [67, 67, 69, 71, 69, 67]), ('き か せ て ほ し い', [69, 67, 66, 64, 66, 67, 64])],
   chorus=[('s.eI. h.@. l.oU. s.eI. h.@. l.oU.', [71, 72, 71, 69, 67, 64]), ('こ ん に ち わ', [67, 69, 71, 69, 67]),
           ('w.I.l j.u. s.I.N t.@. m.i.', [69, 71, 72, 71, 69]), ('な か ま だ よ', [69, 67, 66, 64, 67])],
   verse2=[('f.A.r .@. w.eI. .@. kr.O.s D.@. s.i.', [64, 64, 67, 69, 67, 64, 62]), ('j.u. w.3. s.I. N.I.N b.{.k t.@. m.i.', [62, 64, 67, 69, 71, 69, 67]),
           ('n.aU. .aI. n.oU. dZ.V.st w.V.t j.u. m.i.n', [67, 67, 69, 71, 72, 71, 69]), ('w.i. k.{.n t.O.k .I.n m.E. l.@. d.i.', [71, 69, 67, 66, 64, 66, 67])],
   keys=(['ep', 'pad'], ['futurebass', 'pluck']), drums=('funk', 'fourfloor'), bass=('finger', 'octave'), lead='flute', end='echo', rules=[], breaths=[4, 12, 32], levels={'lead': .5}),
 'pixel': dict(ride=True, title='Pixel Quest', file='Pixel_Quest', bpm=150, flags='', release='short', last=lambda t: 5.5 - t,
   V=['Am', 'F', 'C', 'G'], C=['F', 'G', 'Em', 'Am', 'F', 'G', 'Am', 'Am'],
   verse1=[('ぼ た ん を お し て', [69, 69, 72, 71, 69, 67, 64]), ('ぼ う け ん す た あ と', [64, 67, 69, 69, 71, 72, 71, 69]),
           ('ら い ふ は さ ん こ', [69, 69, 72, 71, 69, 67, 69]), ('ま け な い よ', [72, 71, 69, 67, 69])],
   chorus=[('は し れ は し れ', [72, 71, 69, 72, 71, 69]), ('ぴ く せ る の せ か い', [67, 69, 71, 72, 71, 69, 67, 69]),
           ('ひ か る こ い ん', [72, 71, 69, 67, 69, 71]), ('あ つ め て ご お る', [72, 71, 69, 67, 64, 67, 69])],
   verse2=[('ま お う の し ろ へ', [69, 69, 72, 71, 69, 67, 64]), ('と び こ え て ゆ く', [64, 67, 69, 71, 72, 71, 69]),
           ('き み と ふ た り な ら', [69, 69, 72, 71, 69, 67, 64, 67]), ('こ わ く な い', [69, 67, 64, 62, 64])],
   keys=(['gbarp'], ['gbarp', 'fm']), drums=('gb', 'gb'), bass=('gbwave', 'gbwave'), lead='gb12', end='echo', rules=[], breaths=[4],
   crush=(22050, 8), vcrush=(22050, 10, .6)),
}
NOTES = ['C', 'C#', 'D', 'Eb', 'E', 'F', 'F#', 'G', 'Ab', 'A', 'Bb', 'B']
def tr(ch, n):   # transpose a chord name by n semitones
    root = ch[:2] if len(ch) > 1 and ch[1] in '#b' else ch[:1]; q = ch[len(root):]
    i = {'Db': 1, 'D#': 3, 'Gb': 6, 'G#': 8, 'A#': 10}.get(root, NOTES.index(root) if root in NOTES else 0)
    return NOTES[(i + n) % 12] + q
def make(key):
    S = dict(SONGS[key]); bpm = S['bpm']; beat = 60 / bpm; sh = S.get('shift', 0)
    if sh:
        S['V'] = [tr(c, sh) for c in S['V']]; S['C'] = [tr(c, sh) for c in S['C']]
        for part in ('verse1', 'chorus', 'verse2'): S[part] = [(k, [p + sh for p in ps]) for k, ps in S[part]]
    blk = lambda lines, b0: [n for j, (k, p) in enumerate(lines) for n in line(k, p, b0 + 2 * j, S['last'])]
    # bars: intro 4 | verse 8 | chorus 8 | break 4 | verse 8 | chorus 8 | chorus 8 | end
    sung = blk(S['verse1'], 4) + blk(S['chorus'], 12) + blk(S['verse2'], 24) + blk(S['chorus'], 32) + blk(S['chorus'], 40)
    if S.get('encore'): sung += blk(S['chorus'], 48)
    hook = [[x for x in row] for row in [[0] * 8] * 4]
    ch = blk(S['chorus'], 0); hook = [[R] * 8 for _ in range(4)]
    for s, d, m, k in ch:
        i = int(round(s * 2))
        if i < 32: hook[i // 8][i % 8] = m
    kv, kc = S['keys']; dv, dc = S['drums']; bv, bc = S['bass']
    sc = {'intro': sec(4, S['C'][:4], keys=kv, drums=dv, bass=bv, lead=S['lead'], mel=hook, kind='intro'),
          'verse': sec(8, S['V'], keys=kv, drums=dv, bass=bv, kind='verse'),
          'chorus': sec(8, S['C'], keys=kc, drums=dc, bass=bc, impact=True, kind='chorus'),
          'brk': sec(4, S['C'][:4], keys=kv, drums=dc, bass=bv, lead=S['lead'], mel=hook, kind='bridge')}
    fn, extra = ENDS[S['end']]
    order = ['intro', 'verse', 'chorus', 'brk', 'verse', 'chorus', 'chorus']
    if S.get('encore'):   # the beat switches off for two bars, then kicks back in for the chorus, then one more chorus with the old ending
        sc['off'] = sec(2, S['C'][:2], keys=kc, kind='bridge'); sc['back'] = sec(6, S['C'][2:], keys=kc, drums=dc, bass=bc, impact=True, kind='chorus')
        order = ['intro', 'verse', 'chorus', 'brk', 'verse', 'chorus', 'off', 'back', 'chorus']
    cfg = dict(file=S['file'] + '_inst', title=S['title'], bpm=bpm, sections=sc, order=order, chorus_keys=True, cont_tol=3., targets=EVEN,
               one_gain=True, end_lift=0., verb=2.6, levels={'keys': 1.5, 'pad': 1.4, 'glock': 1.3, 'str': 1.4, 'lead': 1.4, **S.get('levels', {})})
    if fn and S.get('end_piano'):   # a few soft piano notes while the last chord fades
        def soft_piano(M, t0, st, S_, i, n, T_, r, _fn=fn):
            _fn(M, t0, st, S_, i, n, T_, r)
            up = sorted(T_)[:3]; pat = [(0, up[0] + 24), (3, up[1] + 24), (6, up[2] + 24), (10, up[0] + 36)] if i < 2 else [(0, up[2] + 24), (6, up[0] + 24)]
            for s_, nn in pat: piano(M, 'keys', t0 + S_(s_), nn, st * 10, .16 * (.7 ** i))
        fn = soft_piano
    if fn: sc['end'] = sec(4 if S['end'] == 'ringlong' else 2, [S.get('end_chord', S['V'][0])], extra=fn, fill=False, kind='outro'); order.append('end')
    cfg.update(extra)
    if S.get('crush'): cfg['crush'] = S['crush']   # old-console sample rate and bit depth
    build(cfg)
    sr, inst = wavfile.read(S['file'] + '_inst.wav'); inst = inst.astype(np.float32) / (32768 if inst.dtype == np.int16 else 1)
    import english   # English lines are written 'o.v.c' syllables, Japanese lines in kana; each line is one language
    en = [n for n in sung if '.' in n[3]]; jp = [n for n in sung if '.' not in n[3]]
    sung = sorted((english.phonemize(en, bpm) if en else []) + teto2.style_notes(jp, S.get('rules', [])), key=lambda n: n[0])
    v = teto2.sing(sung, bpm, flags=S['flags'], release=S['release'], breaths=S.get('breaths', True))
    if en: v = english.even(v)
    if en and jp:   # in songs with both languages the Japanese lines came out a little quieter than the English ones
        g = np.ones(len(v)); bt = 60 / bpm
        for s_, d_, m_, k_ in jp: g[max(0, int((s_ * bt - .12) * SR)):int(((s_ + d_) * bt + .3) * SR)] = 10 ** (1.5 / 20)
        from scipy.ndimage import uniform_filter1d
        v = v * uniform_filter1d(g, int(.08 * SR))[:len(v)]
    if S.get('vcrush'):   # her voice through the same old console, partly, so she sits inside the 8-bit sound
        rate, bits, amt = S['vcrush']; step = SR / rate; idx = (np.floor(np.arange(len(v)) / step) * step).astype(int); q = 2 ** (bits - 1)
        v = v * (1 - amt) + np.round(v[idx] * q) / q * amt
    v = sosfilt(butter(2, 110, 'highpass', fs=SR, output='sos'), v)
    ir = np.random.default_rng(3).standard_normal(int(1.6 * SR)) * np.exp(-np.arange(int(1.6 * SR)) / SR / (.45 if key == 'paper' else .25))
    ir = sosfilt(butter(2, 3500, fs=SR, output='sos'), ir); ir /= np.abs(ir).sum() / 4
    wet = fftconvolve(v, ir)[:len(v)] * (.12 if key == 'paper' else .06)
    dl = int(beat * .75 * SR); echo = np.concatenate([np.zeros(dl), v[:-dl]]) * .1
    voc = np.stack([v + wet + echo, v + wet + np.concatenate([np.zeros(dl // 3), echo[:-(dl // 3)]])], 1)
    n = max(len(inst), len(voc)); mix = np.zeros((n, 2)); mix[:len(inst)] += inst
    if S.get('ride'):   # the voice rides the beat's level, so she doesn't get buried when the chorus drops
        from scipy.ndimage import uniform_filter1d
        ei = np.sqrt(uniform_filter1d((inst ** 2).mean(1), 4 * SR) + 1e-12); ei = ei / np.median(ei[ei > ei.max() * .1])
        r = np.clip(ei ** .8, .7, 1.6); r = np.concatenate([r, np.full(max(0, len(voc) - len(r)), r[-1])])[:len(voc)]
        voc = voc * r[:, None]
    on = np.abs(v) > 1e-3; on = on[:min(len(on), len(inst))]
    ri = np.sqrt((inst[:len(on)][on] ** 2).mean()); rv = np.sqrt((v[:len(on)][on] ** 2).mean())
    if S.get('ride') and VG:   # make room: the beat's middle (where words live, 700 Hz-4 kHz) dips up to 6 dB while she sings
        from scipy.ndimage import uniform_filter1d
        ve = np.sqrt(uniform_filter1d(v ** 2, int(.05 * SR)) + 1e-12); ve = np.minimum(1, ve / np.percentile(ve[ve > ve.max() * .05], 60))
        ve = uniform_filter1d(ve, int(.15 * SR)); duck = 1 - .5 * ve[:len(inst)]
        sos = butter(2, [700, 4000], 'bandpass', fs=SR, output='sos'); mid = np.stack([sosfilt(sos, mix[:len(inst), c]) for c in range(2)], 1)
        mix[:len(duck)] -= mid[:len(duck)] * (1 - duck[:, None])
    mix[:len(voc)] += voc * (ri / rv) * S.get('vgain', 1.15) * VG
    if S.get('glitch'):   # the whole song stutters with her at the start of each chorus line, and the last word rolls
        at = lambda bar, b=0.: int((bar * 4 + b) * beat * SR); pre = int(.04 * SR)
        def stutter(t, piece, reps):
            L = int(piece * beat * SR); seg = mix[t:t + L].copy(); seg[-64:] *= np.linspace(1, 0, 64)[:, None]
            for r in range(reps): mix[t + r * L:t + (r + 1) * L] = seg
        for b0 in (12, 32, 40, 48):   # one stutter into each chorus (the second, faster one was too sudden)
            stutter(at(b0) - pre, .25, 3)
    mix /= np.abs(mix).max() / .9
    wavfile.write(S['file'] + '' + SUF + '.wav', SR, (mix * 32767).astype(np.int16))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', S['file'] + '' + SUF + '.wav', '-b:a', '256k', S['file'] + '' + SUF + '.mp3'])
    print('done', S['title'], round(n / SR, 1))
if __name__ == '__main__':
    for k in sys.argv[1:]: make(k)
