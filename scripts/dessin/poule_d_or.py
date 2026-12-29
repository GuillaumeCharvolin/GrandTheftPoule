"""La poule d'or, le dessin le plus important du jeu (R, 29/12). Sa taille : la moitié de quelqu'un, 14 pixels de haut (R, 29/12) ; à cette taille chaque pixel se pose à la main.
On n'écrit que l'intérieur, en lettres ; le contour noir se fait tout seul. Elle regarde à droite, la lumière vient d'en haut à droite.
L'or : a (le trait entre deux plumes), b (l'ombre), c, d, e (la lumière), w (l'éclat) ; la crête : r, R, p ; le bec et les pattes : o, O ; k : l'œil."""
import sys, functools
import numpy as np
from PIL import Image
h = lambda s: tuple(int(s[i:i+2], 16) for i in (0, 2, 4))
T = dict(a=h('7c3a08'), b=h('b8640c'), c=h('e89814'), d=h('fcc42c'), e=h('ffe878'), w=h('fffef0'), r=h('8c1018'), R=h('dc2c28'), p=h('ff7c60'), o=h('d46a10'), O=h('ffa838'), k=(10, 4, 2), g=h('0c7a4c'), G=h('38d088'), x=h('c8842c'))
POULES = {
 'la reine': (          # la roue de plumes, la couronne de rubis, le poitrail en avant
  '..........p.p.p..',
  '..eee.....RRRRR..',
  '.ddbee....ddeee..',
  'cddbdde..cddkwe..',
  'ccddbdd..cddkkeOO',
  'bbccdbdd.cdddeeo.',
  'cdbbcdbdcddddRR..',
  'bccdbcbcddddeeR..',
  '.bbccbcdddddbee..',
  '...bbbccccccbde..',
  '.....bbccccbdd...',
  '.......oO..oO....'),
 'la poule-œuf': (      # un œuf d'or poli, l'air vexé
  '.....pR.pR...',
  '....RRRRRR...',
  '....cddewe...',
  '...cdddeeee..',
  '..cdddaadeee.',
  '..cddddkwdeOO',
  '.bcddddkkddo.',
  'bbcddddddRRe.',
  'bbcdbbbdddRe.',
  '.bccdddbddd..',
  '..bbbcccccd..',
  '....oO.oO....'),
 "l'oiseau de feu": (    # de longues plumes en arc, la huppe au vent
  '.............p..p..',
  '...eeeee......RRR..',
  '..dd...eee....ddee.',
  '.cd..ee..ddd.cdkwe.',
  '.c.dddeee.ddecdkkeOO',
  '..cd...ddd.dddddeo.',
  '..c.ddd..ccdddddRR.',
  '...cc.cdccdddddeeR.',
  '...b...bccbbbddbee.',
  '.......bbcccdbbdde.',
  '........bbbccccdd..',
  '.........oO..oO....'),
 'la huppée': (          # un énorme pompon de plumes pâles sur la tête
  '......deeww......',
  '.....ddeewww.....',
  '.....cddeeewe....',
  '.ee..bcddeeee....',
  '.dde..bdddkwe....',
  'cddd..cdddkkeOO..',
  'cddcd.ccdddddo...',
  'bcddccddddRR.....',
  'bbcdddbbbddRe....',
  '.bbcccccdbbdde...',
  '..bbbccccccdd....',
  '....oO..oO.......'),
 'la guerrière': (       # l'aile levée, le cou tendu, le bec ouvert : elle charge
  '.....ee...........',
  '....ddee....pRp...',
  '....cdddee..RRRR..',
  'ee..ccddddeedaaae.',
  'cde.bccddddddkwOOO',
  'ccddbbccdddddkkd..',
  '.bccdbbcccddddRoo.',
  '..bccccbbbdddeR...',
  '...bbccccdddde....',
  '....bbbbcccdd.....',
  '.....oO...oO......'),
 'la duchesse': (        # une boule de plumes jusqu'aux pieds, elle somnole
  '........pR.pR..',
  '........RRRRR..',
  '..ee....cddee..',
  '.ddde..cdddee..',
  'cddddc.cdkkdeOO',
  'ccddddcddddddo.',
  'bccddddddddRRe.',
  'bbccdbbbbdddRee',
  'bbcddcccdbdddee',
  'bbbcccddbcdddde',
  '.bbbccccbbccdd.',
  '..bb.bb..cc.cc.'),
 'le joyau': (           # comme sortie des mains d'un orfèvre : des plaques d'or taillées, un œil d'émeraude
  '..........pR....',
  'ww.......pRRr...',
  'ewe......cdew...',
  'cewe.....cdewe..',
  'bcewe...bcdGge..',
  'abcewe..bcdggwOO',
  '.abcewebbcdewo..',
  '..abcewwbccdeR..',
  '...bcccdwwdeew..',
  '....bbcccdewe...',
  '.....bbbbccc....',
  '.......oO.oO....'),
 'la paonne': (          # la roue grande ouverte, une émeraude au bout de chaque plume
  '....eee.eee.......',
  '.ee.dGd.dGd.pRp...',
  'dGde.dd.dd..RRRR..',
  '.dddb.dbd..cddee..',
  'ee.cdbcbd.cddkwe..',
  'dGddbcbcb.cddkkeOO',
  '.cddbbcbbcddddeo..',
  '..ccbbbcdddddRR...',
  '...bbcdbbbdddeR...',
  '....bccddbdddee...',
  '.....bbbcccdd.....',
  '.......oO.oO......'),
}
def pose_lettres(G):
    w = max(map(len, G)); a = np.zeros((len(G)+2, w+2, 4), np.uint8)
    for j, l in enumerate(G):
        for i, q in enumerate(l):
            if q != '.': a[j+1, i+1] = T[q]+(255,)
    m = a[..., 3] > 0; p = np.pad(m, 1); v = ~m & (p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]); a[v] = (0, 0, 0, 255); return a
def poule(nom='la reine'): return pose_lettres(POULES[nom])
CHOIX = lambda: poule('la paonne')      # choisie par R le 29/12 : ses animations sont dans `poule_anime.py`      # celle posée dans les images, en attendant son choix
def pose(im, q, x, y):
    """(x, y) : le milieu de ses pattes, au sol"""
    q = Image.fromarray(q); im.alpha_composite(q, (round(x-q.width/2), round(y-q.height+1)))
