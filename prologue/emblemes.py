"""Les emblèmes du jeu, pour les planches du prologue : l'ours (montagnes), le renard (plaines), la belette (le vison du port) et l'abeille de la guilde.
Les grandes têtes sont celles des bannières du jeu (`scripts/dessin/fort.py`, TETE : la moitié gauche, l'autre est son reflet) ; les petites sont faites pour les drapeaux."""
import functools
from PIL import Image
TETE = {'renard': 'D......|DD.....|DID....|DIID...|DDDDDDD|DDDDDDD|DDEEDDD|WDEEDDD|WWDDDDD|.WWWDDD|..WWWDD|...WWWD|....WWN|.....WN',
    'belette': '....DDDD|.DDDDDDD|DIIDDDDD|DIDDDDDD|DDDDDDDD|.DWWDDDD|.IEEIDDD|.IEEIDDD|.WIIDDDD|..WWDDDD|...WWDDN|....WWWN|.....WWW',
    'ours': '.DDD.....|DDIDD....|DIIIDDDDD|DDIDDDDDD|.DDDDDDDD|.DIIDDDDD|DDDIIDDDD|DDDEEIDDD|DDDDDDDWW|IDDDDWWWN|IDDDDWNNN|.IDDDWWNN|.IDDWWWWN|.IDDWNNNN|..IDWNWNN|..IIDWNNN|....IIWWW',
    'abeille': '........D..|.........D.|.........DD|........DDD|.......DEDD|..WWW..DEDD|WWWWWW.IDDD|WWWWWWWDDDD|WWWWWWWDDDD|.WWWWWWIDDD|...WWWW.IID|..WWWW.NNNN|.WWWW.DDDDD|WWWWW.DDDDD|WWWW..NNNNN|.WW...DDDDD|......IDDDD|.......NNNN|.......IDDD|........IDD|.........NN|..........D'}
MINI = {'renard': 'D.....D|DD...DD|DDDDDDD|DEDDDED|.WDDDW.|..WNW..', 'ours': 'DD...DD|DDDDDDD|DEDDDED|DDWWWDD|.DWNWD.|..WWW..', 'belette': 'D.DDD.D|DDDDDDD|DEDDDED|WDDDDDW|.WWNWW.|..WWW..',
    'abeille': '....D.D....|.WW.DDD.WW.|WWWWDDDWWWW|.WWWNNNWWW.|..WWDDDWW..|.WW.NNN.WW.|....DDD....|....NNN....|.....D.....'}
@functools.lru_cache(None)
def tete(qui, petit=False, ton=1.):
    G = [g if petit else g + g[-2::-1] for g in (MINI if petit else TETE)[qui].split('|')]; a = Image.new('RGBA', (len(G[0]), len(G))); C = {k: tuple(int(int(h[i:i + 2], 16) * ton) for i in (0, 2, 4)) + (255,) for k, h in dict(D='eeb444', I='b06c24', W='fff0bc', E='2a1420', N='2a1420').items()}
    for y, g in enumerate(G):
        for x, k in enumerate(g): (k != '.') and a.putpixel((x, y), C[k])
    return a
def pose(im, x, y, qui, petit=False, ton=1.): a = tete(qui, petit, ton); im.paste(a, (round(x) - a.width // 2, round(y) - a.height // 2), a)
