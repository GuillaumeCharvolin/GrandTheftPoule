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
def grave(im, x, y, qui, creux, bord):    # taillé dans la pierre : un creux sombre, son bord bas éclairé
    G = MINI[qui].split('|'); w = len(G[0]); P = [(x - w // 2 + i, y - len(G) // 2 + j) for j, g in enumerate(G) for i, k in enumerate(g) if k != '.']; S = set(P)
    for a, b in P: (a, b + 1) in S or im.putpixel((a, b + 1), bord)
    for a, b in P: im.putpixel((a, b), creux)
def tisse(im, qui, x, y, tons, dx=lambda v: 0.):      # tissé dans la bannière : trois tons du drap, et il ondule avec elle
    G = [g + g[-2::-1] for g in TETE[qui].split('|')]; k = dict(D=tons[1], I=tons[0], W=tons[2], E=tons[3], N=tons[3])
    for j, g in enumerate(G):
        for i, z in enumerate(g): (z != '.') and 0 <= (a := round(x + dx(y + j)) - len(g) // 2 + i) < im.width and im.putpixel((a, round(y) + j), k[z])
