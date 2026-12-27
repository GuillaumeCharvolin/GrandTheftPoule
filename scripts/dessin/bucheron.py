"""Le coup de hache, pour n'importe quel personnage, SANS dessiner une seule image de plus (règle de l'utilisateur, 26/12) :
le corps est une image qui existe déjà (debout, ou une image de sa marche), déplacée de quelques pixels ; seules la main et la hache, deux pièces à part, bougent par-dessus.
De profil seulement : un chêne n'a qu'un côté où frapper. `chute.py` le joue devant les arbres."""
import sys; sys.dont_write_bytecode = True
import functools, math, os, random
from PIL import Image, ImageDraw
import arbres as A, outils as O, lambda_ as L, tenues8 as U
from arbres import N, gam
COEUR = gam('8a5a24 c08c48 e4bc74 f8dca4'); ECLAT = gam('b4c8dc f4f8fc')
LARGE, HAUT, X0, SOL = 112, 88, 56, 76      # l'image, le pied qui ne bouge pas
# une pose : (l'image du corps : None debout, sinon l'image de la marche ; de combien il se déplace ; la main, devant lui et au-dessus du sol ; l'angle de la hache : 0 debout, + vers l'avant)
# l'élan est la première image de la marche, la frappe la cinquième : le pied de devant de l'une est celui de derrière de l'autre, il reste planté, l'autre jambe passe devant
POSES = {
 'prêt': (None, 0, 8, 12, 22.5), 'lève': (None, 0, 9, 17, 0), 'monte': (None, 0, 9, 23, -22.5), 'élan': (0, -3, 7, 27, -45), 'haut': (0, -3, 5, 28, -67.5),
 'descend': (None, 0, 9, 24, 0), 'frappe': (4, 3, 8, 10, 45), 'touche': (4, 3, 8, 10, 45), 'tire': (4, 2, 8, 10, 45), 'sort': (None, 0, 8, 12, 45)}
# un coup : 18 images de 50 ms ; il monte, il attend, il frappe en deux images, la hache reste plantée, il l'arrache
COUP = ['sort', 'prêt', 'lève', 'monte', 'monte', 'élan', 'élan', 'haut', 'haut', 'haut', 'descend', 'frappe', 'touche', 'touche', 'touche', 'touche', 'tire', 'tire']; IMPACT = COUP.index('frappe'); PLANTEE = ('frappe', 'touche', 'tire')
TAILLE = None     # la taille, selon l'âge (`gestes.grandit`)
PORTE = None      # dehors : ce que quelqu'un porte (`vie.equipe`), l'armure ou le sac
@functools.lru_cache(None)
def corps(me, ou, dir, pas, niv=0, sac=0, qui=None):
    if not niv and not sac and qui and PORTE: niv, sac = PORTE(qui)
    U.face(me); L.COUPE.update({0: 5, 1: 5})
    try: im = O.corps(me, ou, dir, niv, sac, pas or 0, None if pas is None else 'V1', qui); return TAILLE(im, qui) if TAILLE and qui else im
    finally: L.COUPE.clear()
@functools.lru_cache(None)
def portee(objet='hache'):
    """du pied planté au bout du tranchant, quand il touche"""
    _, d, x, h, a = POSES['touche']; a = angle(a, objet); return d+x+max(q[0] for q in O.dessin(objet, 3, 1, a))+round(math.cos(math.radians(a)))
def angle(a, objet): return min(a, 22.5 if objet == 'pioche' else 45)      # la pioche s'arrête un cran plus tôt : c'est sa pointe qui entre, pas son flanc
def trainee(im, nom, sens, objet='hache'):
    """le trait clair que laisse le tranchant pendant les deux images du coup : fin au départ, large à l'arrivée"""
    de = {'descend': 'haut', 'frappe': 'descend'}.get(nom)
    if not de: return
    (_, d0, x0, h0, a0), (_, d1, x1, h1, a1) = POSES[de], POSES[nom]; a1 = angle(a1, objet); dehors, dedans, n = [], [], 14; bout, devant = (13, 9) if objet == 'pioche' else (15, 5)
    for k in range(n+1):
        t = .25+.75*k/n; x, h, a = d0+x0+(d1+x1-d0-x0)*t, h0+(h1-h0)*t, math.radians(a0+(a1-a0)*t); l = 7*(k/n)**.8
        for L_, u in ((dehors, bout), (dedans, bout-l)): L_.append((X0+sens*(x+u*math.sin(a)+devant*math.cos(a)), SOL-(h+u*math.cos(a)-devant*math.sin(a))))
    d = ImageDraw.Draw(im); d.polygon(dehors+dedans[::-1], fill=ECLAT[0]); d.line(dehors[n//3:], fill=ECLAT[1], width=2)
def copeaux(im, x, y, sens, t, graine, tons=COEUR):
    """t images après le coup : quelques éclats de bois clair sautent du côté du bûcheron, retombent, restent un peu"""
    if not 0 <= t < 20: return
    r = random.Random(graine); px = im.load()
    for k in range(5):
        loin, saut, sol = 3+k*3+r.uniform(0, 4), r.uniform(5, 13), y+12+r.randint(0, 9); pose_ = 6+saut/5; u = min(t+1, pose_)/pose_; X, Y = round(x-sens*loin*u**.8), round(y+(sol-y)*u*u-saut*4*u*(1-u)); c = tons[3], tons[1+k % 2]
        for j, l in enumerate(('.##.', '#ab#', '.##.') if k % 2 else ('.#.', '#a#', '#b#', '.#.')):
            for i, q in enumerate(l):
                if q != '.' and 0 <= X+i < im.width and 0 <= Y+j < im.height: px[X+i, Y+j] = N if q == '#' else c['ab'.index(q)]
def place(code, sens):
    """où il pose le pied, compté depuis celui de l'arbre : le tranchant tombe pile dans la fente"""
    return -sens*(max(-sens*x for x, h in A.ecorcee(code) if h == 14)+portee()-3)
@functools.lru_cache(None)
def pose(nom, sens=1, me='bûcheron', ou='plaines', objet='hache', palier=3, niv=0, sac=0, plante=3, qui=None):
    """une image : lui et sa hache ; plantée, le bout du tranchant est caché dans le bois"""
    pas, d, x, h, a = POSES[nom]; a = angle(a, objet); im = Image.new('RGBA', (LARGE, HAUT)); im.alpha_composite(corps(me, ou, 'E' if sens > 0 else 'O', pas, niv, sac, qui), (X0+sens*d-(16 if sens > 0 else 15), SOL-36)); px = im.load()
    mx = X0+x+d-1 if sens > 0 else X0-x-d-1; my = SOL-h; dx, dy = round(sens*math.cos(math.radians(a))), round(math.sin(math.radians(a))); fond = X0+sens*(portee(objet)-plante)
    trainee(im, nom, sens, objet)
    for (i, j), c in O.dessin(objet, palier, sens, a).items():
        q = mx+dx+i, my+dy+j
        if not (nom in PLANTEE and (q[0]-fond)*sens > 0): px[q] = c
    for (i, j), c in O.dessin_main(O.main_de(me, ou, niv, qui)).items(): px[mx+i, my+j] = c
    return im
def tous():
    """le même coup pour n'importe qui, en boucle : rien n'est dessiné pour eux"""
    QUI = [('bûcheron', 'plaines', 0, 0, '1A', 1), ('fermier', 'plaines', 0, 1, '1E', 1), ('garde', 'montagnes', 2, 0, '1D', -1), ('tavernier', 'port', 0, 0, '1A', 1)]; l, h, sol = 112, 118, 106; F = []
    for i in range(len(COUP)*2):
        im = A.herbe(l*4, h)
        for k, (me, ou, niv, sac, code, s) in enumerate(QUI):
            x = k*l+(70 if s > 0 else 42); j = (i+k*5) % (len(COUP)*2); t = j % len(COUP)-IMPACT; dx = place(code, s); a = A.quel(code); im.alpha_composite(a, (max(0, x-A.CX+(s if t in (0, 2) else 0)), 0), (max(0, A.CX-x), A.SOL-sol, 112, A.SOL-sol+h))
            im.alpha_composite(A.ombre(), (x+dx-9, sol-1)); im.alpha_composite(pose(COUP[j % len(COUP)], s, me, ou, niv=niv, sac=sac), (max(0, x+dx-X0), sol+1-SOL), (max(0, X0-x-dx), 0)); copeaux(im, x+dx+s*(portee()-4), sol-14, s, t % len(COUP), k)
        F.append(im.resize((im.width*3, im.height*3), 0))
    return F
if __name__ == '__main__': O.gif('coup-de-hache.gif', tous(), 50)
