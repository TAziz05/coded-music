"""Requested style songs (original melodies, all sounds code): a Deltarune-themed chiptune adventure, a WALL-E
'Define Dancing'-style space waltz, MYLK-style melodic future bass, an OBLVYN-style dreamy melodic dubstep,
Anamanaguchi-style chiptune pop-punk, and an Anamanaguchi & Flux Pavilion-style chiptune-dubstep crossover.
python styles3.py all   (or keys)"""
import sys
from themes import *
_theme = theme
LEADS['plastic_soft'] = lambda M, t, n, d, v: LEADS['plastic'](M, t, n, d, .7 * v)   # the bell lead, a little softer
def theme(*a, **k): return _theme(*a, cbass=True, **k)   # the bridge keeps the bass too, so it doesn't dip
add('req', 'delta', theme('Dark_Fountain', 'Dark Fountain', 138, 2, 'major', ['D', 'Bm', 'G', 'A'], ['G', 'A', 'F#m', 'Bm'], ['gbarp', 'pad'], 'sqbright', 'halfpop', 'synth8', 2101,
    shape='A B C B B', start='melody', end='ringlong', leadB='gb12', keysB=['gbarp', 'strings'], drumsB='rock', contourB='leap', lv=.85))   # a hopeful overworld chip tune that turns into a battle theme
add('req', 'walle', theme('Orbit_for_Two', 'Orbit for Two', 104, 5, 'major', ['F', 'Dm', 'Bb', 'C'], ['Bb', 'C', 'Am', 'Dm'], ['celesta', 'strings'], 'strings', 'brush', 'long', 2203,
    shape='A B C B', start='keys', end='ring', leadB='horn', keysB=['strings', 'celesta', 'choir'], contour='wave', contourB='rise', lo=72, hi=88))   # a twinkling, sweeping space dance
add('req', 'mylk1', theme('Coral_Glow', 'Coral Glow', 150, 8, 'major', ['Ab', 'Eb', 'Fm', 'Db'], ['Db', 'Eb', 'Cm', 'Fm'], ['pluck', 'pad'], 'chop', 'halfpop', 'sub', 2305,
    shape='A B A B B', start='swell', end='echo', keysB=['futurebass', 'pad'], drumsB='hyper', leadB='plastic_soft', fx=waves(.25), lv=.8))   # bright plucks, vocal chops, a glowing future-bass drop
add('req', 'mylk2', theme('Seafoam_Signal', 'Seafoam Signal', 148, 1, 'major', ['Db', 'Bbm', 'Gb', 'Ab'], ['Gb', 'Ab', 'Fm', 'Bbm'], ['marimbaarp', 'pad'], 'chop', 'halfpop', 'sub', 2407,
    shape='D A B C B', start='keys', end='fade', keysB=['futurebass', 'pad'], drumsB='hyper', leadB='plastic', contourB='leap', lv=.8))
add('req', 'oblvyn', theme('Lucid_Drift', 'Lucid Drift', 150, 6, 'minor', ['F#m', 'D', 'A', 'E'], ['D', 'E', 'C#m', 'F#m'], ['pad', 'celesta'], 'vocoder', 'halfpop', 'sub', 2509,
    shape='A B C B', start='swell', end='echo', keysB=['glitchheavy', 'pad'], drumsB='dubstep', leadB='saw80s', contour='wave', lv=.8,
    levels={'keys': .7, 'pad': 1.4, 'glock': 1.2, 'str': 1.5, 'lead': 1.7}))   # soft bells, so the melody comes through   # dreamy and floaty, then a heavy dream-dubstep drop
add('req', 'anama1', theme('Splash_Cartridge', 'Splash Cartridge', 172, 4, 'major', ['E', 'B', 'C#m', 'A'], ['A', 'B', 'G#m', 'C#m'], ['gbarp', 'power'], 'gb', 'punk', 'octave', 2611,
    shape='A B A B C B', start='beat', end='hit', leadB='gb12', contourB='leap', lv=.8,
    levels={'keys': 2.4, 'pad': 1.8, 'glock': 1.5, 'str': 1.5, 'gtrL': .8, 'gtrR': .8, 'lead': 1.8}))   # guitars pulled back so the chip arps and lead come through   # chiptune pop-punk: square-wave leads over guitars
add('req', 'anama2', theme('Arcade_Sunrise', 'Arcade Sunrise', 168, 9, 'major', ['A', 'F#m', 'D', 'E'], ['D', 'E', 'C#m', 'F#m'], ['gbarp', 'power'], 'gb12', 'punk', 'octave', 2713,
    shape='D A B C B B', start='melody', end='hit', leadB='sqbright', keysB=['gbarp', 'power', 'pad'], contourB='rise', lv=.8,
    levels={'keys': 2.2, 'pad': 1.8, 'glock': 1.5, 'str': 1.5, 'gtrL': 1., 'gtrR': 1., 'lead': 1.6}))
add('req', 'anaflux', theme('Pixel_Dreams_Drop', 'Pixel Dreams Drop', 140, 0, 'minor', ['Cm', 'Ab', 'Eb', 'Bb'], ['Ab', 'Bb', 'Gm', 'Cm'], ['gbarp', 'pad'], 'gb', 'halfpop', 'synth8', 2815,
    shape='A B A B', start='melody', end='tapestop', keysB=['glitchheavy', 'gbarp'], drumsB='dubstep', leadB='gb12', lv=.8))   # chiptune verses, wobble-bass drops
if __name__ == '__main__':
    ks = [k for k, v in SONGS.items() if v['group'] == 'req'] if sys.argv[1] == 'all' else sys.argv[1:]
    for k in ks:
        cfg = dict(SONGS[k]); cfg.pop('group', None); build(cfg)
