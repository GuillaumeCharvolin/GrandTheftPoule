"""La sève d'or des plaines (l'or de leurs bannières) : un chêne saigné, deux entailles en V, la sève qui descend, un godet de bois accroché dessous. Du décor : on ne la récolte pas. python3 seve.py <png>"""
import sys; sys.dont_write_bytecode = True
import functools, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image
import arbres as A
from arbres import gam, N
OR = gam('8a4c08 d88a14 f8c030 fff0a0'); BOIS = gam('4a2c12 8a5626 c08a48 e4b878'); COEUR = gam('6e3c14 e0a860 f4d49c')
DESSIN = ('CC.....CC',      # les deux entailles, qui se rejoignent
          'dcC...Ccd',
          '.dcCoCcd.',
          '..dc2cd..',
          '...d2d...',
          '....2....',
          '....3....',
          '....2....',
          '...12....',
          '....2....',
          '....2....',
          '..#####..',
          '.#o3o2o#.',
          '.#b2bBB#.',
          '.#bbBBW#.',
          '.#rrrrr#.',
          '.#bbBBW#.',
          '..#bBB#..',
          '...###...')
T = {'C': COEUR[2], 'c': COEUR[1], 'd': COEUR[0], 'o': OR[1], '1': OR[0], '2': OR[2], '3': OR[3], 'b': BOIS[1], 'B': BOIS[2], 'W': BOIS[3], 'r': BOIS[0], '#': N}
@functools.lru_cache(None)
def chene(code='1a'):
    import monde as M
    im = M.arbre_(code).copy(); px = im.load(); y0 = A.SOL-33; ligne = [x for x in range(A.CX-14, A.CX+15) if px[x, A.SOL-14] not in ((0, 0, 0, 0), N)]; c = round(sum(ligne)/len(ligne)) if ligne else A.CX
    for j, l in enumerate(DESSIN):
        for i, q in enumerate(l):
            x, y = c+i-4, y0+j
            if q != '.' and (px[x, y][3] == 255 and px[x, y] != N or j > 10): px[x, y] = T[q]
    return im
if __name__ == '__main__':
    o = Image.new('RGBA', (336, 128), (44, 104, 34, 255)); [o.alpha_composite(chene(c), (112*i, 0)) for i, c in enumerate(('1a', '1d', '1e'))]; o.resize((1344, 512), 0).convert('RGB').save(sys.argv[1])
