"""Songs from TAziz322's YouTube Music recap: the five genres it invented for their listening, plus one song for the
whole 'Made for you' playlist (k-pop, gaming soundtracks and dreamy synth-pop). Original melodies; every sound is code.
python styles4.py all   (or keys)"""
import sys
from themes import *
_theme = theme
def theme(*a, **k): return _theme(*a, cbass=True, **k)   # the bridge keeps the bass, so it doesn't dip
GTR = {'keys': 1.8, 'pad': 1.8, 'glock': 1.5, 'str': 1.5, 'gtrL': .9, 'gtrR': .9, 'lead': 1.7}   # guitars pulled back so the melody stays on top
add('recap', 'hedgehog', theme('Turbo_Hedgehog_Step', 'Turbo Hedgehog Step', 172, 4, 'major', ['E', 'C#m', 'A', 'B'], ['A', 'B', 'G#m', 'C#m'], ['pianoriff', 'power'], 'saw80s', 'breakbeat', 'octave', 3101,
    shape='A B A B C B', start='beat', end='hit', leadB='brass2', keysB=['brasshits', 'power'], contourB='leap', levels=GTR, lv=.8))   # a speed-run stage: breakbeats, piano riffs, brass and guitars
add('recap', 'fireflies', theme('Starlight_Fireflies_Electro', 'Starlight Fireflies Electro', 120, 2, 'major', ['D', 'A', 'Bm', 'G'], ['G', 'A', 'F#m', 'Bm'], ['celesta', 'synthwave'], 'sqbright', 'fourfloor', 'synth8', 3203,
    shape='D A B A B B', start='keys', end='ringlong', leadB='fmbell', keysB=['pluck', 'celesta', 'pad'], contourB='rise', lv=.85,
    levels={'keys': 1.8, 'pad': 1.8, 'glock': 1.5, 'str': 1.5, 'lead': 2.0}))   # the flute-like lead turned up so it doesn't sit too far back   # sparkly bedroom synth-pop floating through clouds
add('recap', 'arena', theme('Arena_Hype_Anthem', 'Arena Hype Anthem', 128, 7, 'minor', ['Gm', 'Eb', 'Bb', 'F'], ['Eb', 'F', 'Dm', 'Gm'], ['stabs', 'pad'], 'synth', 'gated', '808', 3305,
    shape='A B A B C B', start='swell', end='bang', leadB='flute', keysB=['futurebass', 'stabs'], drumsB='trap', contourB='leap', lv=.85))   # a held flute (vocal chops cut long notes short)   # stadium k-pop: chant-like chops and big 808 drops
add('recap', 'anime', theme('Anime_Boss_Battle', 'Anime Boss Battle', 180, 9, 'minor', ['Am', 'F', 'G', 'E'], ['F', 'G', 'Em', 'Am'], ['power', 'strings'], 'saw80s', 'punk', 'octave', 3407,
    shape='D A B A C B B', start='melody', end='hit', leadB='brass2', keysB=['power', 'strings', 'choir'], contourB='rise', levels=GTR, lv=.8))   # an anime-opening rock song for the final fight
add('recap', 'cyber', theme('Cyberpunk_Alt_Score', 'Cyberpunk Alt-Score', 96, 11, 'minor', ['Bm', 'G', 'D', 'F#'], ['G', 'A', 'F#m', 'Bm'], ['darkgtr', 'synthwave'], 'synth', 'boombap', 'reese', 3509,
    shape='A B C B B', start='beat', end='tapestop', leadB='saw80s', keysB=['glitch', 'darkgtr'], contour='wave', crush=(22050, 12), levels=GTR, lv=.8))   # gritty alt-rock guitars meet a glitchy comic-book hip-hop score
add('recap', 'madeforyou', theme('Year_in_Pastel', 'Year in Pastel', 124, 1, 'major', ['Db', 'Bbm', 'Gb', 'Ab'], ['Gb', 'Ab', 'Fm', 'Bbm'], ['celesta', 'synthwave'], 'sqbright', 'halfpop', 'synth8', 3611,
    shape='D A B A C B B', start='melody', end='ringlong', leadB='plastic', keysB=['futurebass', 'pianoriff'], drumsB='gated', contourB='leap', lv=.85))   # the whole playlist in one: dreamy synth-pop, a k-pop chorus and a game-soundtrack lead

def shuffle_all():
    """'Shuffle All': one long song for the whole 100-song playlist, played like a shuffle that keeps landing on the same
    chorus. Each part is a style from the playlist; the chorus tune (the leitmotif) comes back in almost every one."""
    K, M = 3, 'major'                                                     # E-flat major, then up a step to E for the last choruses
    V, CH, MN = ['Eb', 'Bb', 'Cm', 'Ab'], ['Ab', 'Bb', 'Gm', 'Cm'], ['Cm', 'Ab', 'Bb', 'G']
    two = lambda ch, sd, lo=67, hi=84, c='wave', k=K, m=M: phrase(ch, k, m, sd, lo, hi, contour=c) + phrase(ch, k, m, sd + 1, lo, hi, contour=c)
    hook = two(CH, 4200, 72, 89, 'rise')                                  # the leitmotif: every chorus sings this
    up = lambda mel: [[n + 1 if isinstance(n, (int, np.integer)) and n > 0 else n for n in row] for row in mel]
    CH2 = ['A', 'B', 'G#m', 'C#m']
    sc = {
     'calm':   sec(4, V, keys=['choir', 'celesta'], extra=woodblocks(2), kind='intro'),                                            # a quiet hum and clock taps (the nasheeds and Time Go Fishing)
     'calm2':  sec(4, V, keys=['choir', 'celesta'], lead='flute', mel=hook[:4], lv=.8, extra=woodblocks(2), kind='intro'),  # the flute hints at the chorus
     'owlv':   sec(8, V, keys=['celesta', 'synthwave'], drums='fourfloor', bass='synth8', lead='sqbright', mel=two(V, 4210), kind='verse'),   # Owl City-style synth-pop
     'owlc':   sec(8, CH, keys=['pluck', 'pad'], drums='fourfloor', bass='synth8', lead='fmbell', mel=hook, impact=True, kind='chorus'),
     'kpopv':  sec(8, V, keys=['stabs', 'pad'], drums='trap', bass='808', lead='synth', mel=two(V, 4220, 62, 79), kind='verse'),     # BTS / CORTIS-style hip-hop verse
     'kpopc':  sec(8, CH, keys=['futurebass', 'stabs'], drums='trap', bass='808', lead='flute', mel=hook, impact=True, kind='chorus'),  # the stadium chorus
     'hyper':  sec(8, V, keys=['plastic', 'pad'], drums='glitch', bass='808', lead='plastic', mel=two(V, 4230, 72, 89, 'leap'), kind='verse'),   # Teto / hyperpop / PRETTY4U
     'animev': sec(8, MN, keys=['power', 'strings'], drums='rock', bass='octave', lead='sqbright', mel=two(MN, 4240, 67, 86, 'leap'), kind='verse'),   # anime-opening and Vocaloid rock
     'animec': sec(8, CH, keys=['power', 'strings', 'choir'], drums='rock', bass='octave', lead='saw80s', mel=hook, impact=True, kind='chorus'),
     'sonicv': sec(8, V, keys=['pianoriff', 'power'], drums='breakbeat', bass='octave', lead='brass2', mel=two(V, 4250, 67, 86, 'leap'), kind='verse'),   # a Sonic speed stage
     'sonicc': sec(8, CH, keys=['brasshits', 'power'], drums='breakbeat', bass='octave', lead='saw80s', mel=hook, impact=True, kind='chorus'),
     'fbass':  sec(8, ['Cm', 'Ab', 'Eb', 'Bb'], keys=['futurebass', 'pad'], drums='hyper', bass='sub', lead='plastic', mel=two(['Cm', 'Ab', 'Eb', 'Bb'], 4260, 70, 87), kind='verse'),   # TheFatRat / Monstercat future bass
     'still':  sec(4, V, keys=['celesta', 'pad'], drums='halfpop', bass='long', lead='flute', mel=hook[:4], extra=woodblocks(2), kind='bridge'),   # the calm before the key change
     'final':  sec(8, CH2, keys=['futurebass', 'celesta'], drums='gated', bass='synth8', lead='saw80s', mel=up(hook), impact=True, kind='chorus'),   # up a step: everything at once
     'final2': sec(8, CH2, keys=['power', 'strings', 'choir'], drums='breakbeat', bass='octave', lead='flute', mel=up(hook), impact=True, kind='chorus'),
     'end':    sec(4, ['A'], extra=end_ringlong, fill=False, kind='outro')}
    order = ['calm', 'calm2', 'owlv', 'owlc', 'kpopv', 'kpopc', 'hyper', 'kpopc', 'animev', 'animec', 'sonicv', 'sonicc', 'fbass', 'still', 'final', 'final2', 'end']
    return dict(file='Shuffle_All', title='Shuffle All', bpm=140, sections=sc, order=order, chorus_keys=True, cont_tol=3., targets=EVEN, one_gain=True, end_lift=0., verb=2.6,
                levels={'keys': 1.8, 'pad': 1.8, 'glock': 1.5, 'str': 1.5, 'gtrL': .9, 'gtrR': .9, 'lead': 1.7})
add('recap', 'shuffle', shuffle_all())
if __name__ == '__main__':
    ks = [k for k, v in SONGS.items() if v['group'] == 'recap'] if sys.argv[1] == 'all' else sys.argv[1:]
    for k in ks:
        cfg = dict(SONGS[k]); cfg.pop('group', None); build(cfg)
