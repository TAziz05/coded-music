"""One original song for every season of Fortnite Battle Royale, Chapter 1 Season 1 through the Chapter 7 mini season,
each built from that season's theme (medieval, space, spies, Neo-Tokyo, heists...). New music, no game audio.
python fnseasons.py all   (or season codes like c1s1 c2s4)"""
import sys
from themes import *

SHAPES = ['A B A B', 'A B C B', 'D A B A B', 'A B C A B B', 'A C B A B']
STARTS = ['keys', 'melody', 'beat', 'swell', 'cold']
ENDS = ['hit', 'echo', 'ring', 'fade', 'tapestop']
#  code, title, bpm, root, mode, verse chords, chorus chords, keys, lead, drums, bass, extra options
S = [
 ('c1s1', 'First Steps', 120, 0, 'major', ['C', 'G', 'Am', 'F'], ['F', 'G', 'Em', 'Am'], ['pluck', 'pad'], 'sqbright', 'halfpop', 'octave', {}),
 ('c1s2', 'Fort Knights', 104, 2, 'dorian', ['Dm', 'C', 'Dm', 'Am'], ['F', 'C', 'Dm', 'Dm'], ['harpsi', 'strings'], 'horn', 'march', 'long', {}),
 ('c1s3', 'Meteor Strike', 128, 9, 'minor', ['Am', 'F', 'C', 'G'], ['F', 'G', 'Am', 'Am'], ['synthwave', 'pad'], 'saw80s', 'gated', 'synth8', {'fx': rumble(.4), 'end': 'bang'}),
 ('c1s4', 'Brace for Impact', 132, 10, 'major', ['Bb', 'F', 'Gm', 'Eb'], ['Eb', 'F', 'Gm', 'F'], ['strings', 'horns'], 'brass2', 'rock', 'octave', {}),
 ('c1s5', 'Worlds Collide', 110, 4, 'phrygdom', ['E', 'F', 'E', 'Dm'], ['Am', 'F', 'E', 'E'], ['oud', 'pad'], 'flute', 'darbuka', 'long', {'lv': .8}),
 ('c1s6', 'Darkness Rises', 92, 1, 'minor', ['C#m', 'A', 'F#m', 'G#'], ['A', 'G#', 'C#m', 'C#m'], ['dark', 'choir'], 'theremin', 'halfpop', 'sub', {'end': 'collapse'}),
 ('c1s7', 'You Better Watch Out', 116, 7, 'major', ['G', 'Em', 'C', 'D'], ['C', 'D', 'Bm', 'Em'], ['celesta', 'pad'], 'fmbell', 'halfpop', 'octave', {'end': 'ring'}),
 ('c1s8', 'X Marks the Spot', 126, 9, 'minor', ['Am', 'G', 'F', 'E'], ['F', 'G', 'Am', 'Am'], ['acoustic', 'strings'], 'whistle', 'march', 'long', {'swing': .18}),
 ('c1s9', 'The Future Is Yours', 124, 4, 'major', ['E', 'B', 'C#m', 'A'], ['A', 'B', 'G#m', 'C#m'], ['futurebass', 'pad'], 'plastic', 'fourfloor', 'octave', {'lv': .8}),
 ('c1sx', 'Out of Time', 140, 11, 'minor', ['Bm', 'G', 'D', 'A'], ['G', 'A', 'Bm', 'Bm'], ['pianoriff', 'synthwave'], 'sqbright', 'eurobeat', 'octave', {'fx': ticks(60 / 140 * 2, .5), 'end': 'collapse', 'lv': .75}),
 ('c2s1', 'New World', 112, 5, 'major', ['F', 'C', 'Dm', 'Bb'], ['Bb', 'C', 'Am', 'Dm'], ['acoustic', 'pad'], 'whistle', 'halfpop', 'finger', {}),
 ('c2s2', 'Top Secret', 118, 2, 'minor', ['Dm', 'Dm', 'Gm', 'A'], ['Bb', 'A', 'Dm', 'Dm'], ['ep', 'brasshits'], 'brass', 'swing', 'walking', {'swing': .15}),
 ('c2s3', 'Splash Down', 108, 8, 'major', ['Ab', 'Fm', 'Db', 'Eb'], ['Db', 'Eb', 'Cm', 'Fm'], ['marimbaarp', 'pad'], 'flute', 'dembow', 'sub', {'fx': waves(.4), 'lv': .8}),
 ('c2s4', 'Nexus War', 138, 0, 'minor', ['Cm', 'Ab', 'Eb', 'Bb'], ['Ab', 'Bb', 'Cm', 'Cm'], ['strings', 'horns', 'choir'], 'brass2', 'rock', 'octave', {'end': 'bang'}),
 ('c2s5', 'Zero Point', 100, 4, 'phrygdom', ['Em', 'F', 'Em', 'Dm'], ['Em', 'F', 'G', 'F'], ['oud', 'dark'], 'oud', 'darbuka', 'long', {'fx': wind(.4)}),
 ('c2s6', 'Primal', 96, 2, 'mpenta', ['Dm', 'C', 'Dm', 'Am'], ['Bb', 'C', 'Dm', 'Dm'], ['marimbaarp', 'pad'], 'xylo', 'march', 'long', {'fx': birds(.4)}),
 ('c2s7', 'Invasion', 140, 6, 'minor', ['F#m', 'D', 'Bm', 'C#'], ['D', 'C#', 'F#m', 'F#m'], ['fm', 'pad'], 'theremin', 'trap', '808', {'fx': pings(90, 4, .3)}),
 ('c2s8', 'Cubed', 130, 11, 'minor', ['Bm', 'G', 'Em', 'F#'], ['G', 'F#', 'Bm', 'Bm'], ['glitch', 'dark'], 'saw80s', 'glitch', 'reese', {'end': 'tapestop', 'shape': 'D A B A C B B'}),
 ('c3s1', 'Flipped', 124, 7, 'major', ['G', 'D', 'Em', 'C'], ['C', 'D', 'Bm', 'Em'], ['pluck', 'pad'], 'sqbright', 'house', 'octave', {'lv': .8}),
 ('c3s2', 'Resistance', 112, 2, 'minor', ['Dm', 'Bb', 'C', 'A'], ['Bb', 'C', 'Dm', 'Dm'], ['dark', 'strings'], 'brass', 'march', 'octave', {}),
 ('c3s3', "Vibin'", 116, 3, 'major', ['Eb', 'Cm', 'Ab', 'Bb'], ['Ab', 'Bb', 'Gm', 'Cm'], ['citypop', 'pad'], 'synth', 'funk', 'funky', {}),
 ('c3s4', 'Paradise', 120, 9, 'minor', ['Am', 'F', 'Dm', 'E'], ['F', 'G', 'Am', 'Am'], ['synthwave', 'pad'], 'saw80s', 'gated', 'synth8', {}),
 ('c4s1', 'A New Beginning', 108, 9, 'dorian', ['Am', 'G', 'D', 'Am'], ['F', 'G', 'Am', 'Am'], ['harpsi', 'strings'], 'flute', 'halfpop', 'octave', {'lv': .8}),
 ('c4s2', 'MEGA', 168, 1, 'minor', ['C#m', 'A', 'E', 'B'], ['A', 'B', 'C#m', 'C#m'], ['futurebass', 'pad'], 'plastic', 'dnb', 'reese', {'lv': .75}),
 ('c4s3', 'WILDS', 104, 2, 'major', ['D', 'Bm', 'G', 'A'], ['G', 'A', 'F#m', 'Bm'], ['marimbaarp', 'pad'], 'flute', 'dembow', 'sub', {'fx': birds(.5), 'lv': .8}),
 ('c4s4', 'LAST RESORT', 100, 7, 'minor', ['Gm', 'Eb', 'Cm', 'D'], ['Eb', 'F', 'Gm', 'Gm'], ['ep', 'stabs'], 'brass', 'funk', 'funky', {'swing': .08}),
 ('c4og', 'OG', 122, 0, 'major', ['C', 'Am', 'F', 'G'], ['F', 'G', 'C', 'C'], ['pluck', 'pad'], 'sqbright', 'halfpop', 'octave', {}),
 ('c5s1', 'Underground', 140, 5, 'minor', ['Fm', 'Db', 'Bbm', 'C'], ['Db', 'Eb', 'Fm', 'Fm'], ['dark', 'stabs'], 'synth', 'trap', '808', {}),
 ('c5s2', 'Myths & Mortals', 104, 2, 'dorian', ['Dm', 'C', 'Bb', 'C'], ['Bb', 'C', 'Dm', 'Dm'], ['nylon', 'strings'], 'horn', 'march', 'long', {'end': 'ring'}),
 ('c5s3', 'Wrecked', 150, 4, 'minor', ['Em', 'C', 'D', 'B'], ['C', 'D', 'Em', 'Em'], ['darkgtr', 'power'], 'crunch', 'rock', 'metalbass', {'levels': {'keys': 1.8, 'pad': 1.8, 'gtrL': .7, 'gtrR': .7, 'lead': 2.2}}),
 ('c5s4', 'Absolute Doom', 126, 0, 'minor', ['Cm', 'Ab', 'Fm', 'G'], ['Ab', 'Bb', 'Cm', 'Cm'], ['churchorgan', 'choir'], 'brass2', 'rock', 'octave', {'end': 'bang'}),
 ('c5rx', 'Remix', 94, 9, 'minor', ['Am', 'F', 'Dm', 'E'], ['F', 'G', 'Am', 'Am'], ['ep', 'stabs'], 'synth', 'boombap', '808', {'swing': .1}),
 ('c6s1', 'Hunters', 96, 9, 'mpenta', ['Am', 'G', 'Am', 'Em'], ['F', 'G', 'Am', 'Am'], ['pizzarp', 'pad'], 'flute', 'halfpop', 'long', {'lv': .8}),
 ('c6s2', 'Lawless', 112, 10, 'minor', ['Bbm', 'Gb', 'Ebm', 'F'], ['Gb', 'F', 'Bbm', 'Bbm'], ['ep', 'brasshits'], 'brass', 'swing', 'walking', {'swing': .14}),
 ('c6m1', 'Galactic Battle', 120, 0, 'minor', ['Cm', 'Eb', 'Bb', 'G'], ['Ab', 'Bb', 'Cm', 'Cm'], ['strings', 'horns', 'choir'], 'brass2', 'march', 'octave', {}),
 ('c6s3', 'Super', 136, 3, 'major', ['Eb', 'Bb', 'Cm', 'Ab'], ['Ab', 'Bb', 'Gm', 'Cm'], ['strings', 'horns'], 'brass2', 'rock', 'octave', {}),
 ('c6s4', "Shock 'N Awesome", 160, 4, 'minor', ['Em', 'C', 'G', 'D'], ['C', 'D', 'Em', 'Em'], ['power'], 'crunch', 'punk', 'octave', {'levels': {'keys': 1.8, 'pad': 1.8, 'gtrL': .9, 'gtrR': .9, 'lead': 1.8}}),
 ('c6m2', 'Springfield', 132, 5, 'major', ['F', 'D7', 'Gm', 'C7'], ['Bb', 'C7', 'F', 'F'], ['uke', 'pad'], 'xylo', 'swing', 'walking', {'swing': .16}),
 ('c7s1', 'Pacific Break', 110, 2, 'major', ['D', 'Bm', 'G', 'A'], ['G', 'A', 'F#m', 'Bm'], ['citypop', 'pad'], 'synth', 'funk', 'funky', {}),
 ('c7s2', 'Showdown', 128, 11, 'minor', ['Bm', 'G', 'D', 'F#'], ['G', 'A', 'Bm', 'Bm'], ['strings', 'celesta', 'choir'], 'brass', 'rock', 'octave', {}),
 ('c7s3', 'Runners', 172, 7, 'major', ['G', 'Em', 'C', 'D'], ['C', 'D', 'Em', 'D'], ['pluck', 'pad'], 'sqbright', 'dnb', 'reese', {'lv': .75}),
 ('c7s4', 'Override', 140, 9, 'minor', ['Am', 'F', 'C', 'G'], ['F', 'G', 'Am', 'Am'], ['gbarp', 'glitch'], 'gb', 'breakbeat', 'synth8', {'crush': (22050, 10)}),
 ('c7ms', 'Treasure Hunters', 120, 2, 'minor', ['Dm', 'C', 'Bb', 'A'], ['Bb', 'C', 'Dm', 'Dm'], ['acoustic', 'strings'], 'whistle', 'march', 'long', {'swing': .16, 'end': 'hit'}),
]
for i, (code, title, bpm, root, mode, A, B, keys, lead, drums, bass, ex) in enumerate(S):
    ex = dict(ex); end = ex.pop('end', ENDS[i % 5]); shp = ex.pop('shape', SHAPES[(i * 3) % 5])
    file = re.sub(r'[^A-Za-z0-9]+', '_', title).strip('_')
    add('fnseason', code, theme(file, title, bpm, root, mode, A, B, keys, lead, drums, bass, 1000 + 37 * i,
        shape=shp, start=STARTS[(i * 2 + 1) % 5], end=end, contourB=['rise', 'wave', 'leap'][i % 3], cbass=True, **ex))
if __name__ == '__main__':
    names = [c for c, *_ in S] if sys.argv[1] == 'all' else sys.argv[1:]
    for k in names:
        cfg = dict(SONGS[k]); cfg.pop('group', None); build(cfg)
