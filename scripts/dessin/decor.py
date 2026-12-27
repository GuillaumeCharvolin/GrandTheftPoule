"""Ce qui se trouve dehors, à part les bâtiments : ponts, enclos, épaves, antres, chantiers, buissons, tombes, coffres cachés, l'ardoise de la taverne, l'abri du bord du chemin.
Chaque dessin : `NOM(stade, pays, var=…)` -> (image, ox, oy), comme `village.py`. python3 decor.py -> art/nature/decor-dehors.png ; python3 decor.py <png> <nom:stade:pays:var> …"""
import sys; sys.dont_write_bytecode = True
import functools, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import art_
from facades import *
import flotte as FL, village as VI, rochers as R_, cueillette as CU
BLANCHI = gam('2c2620 50463a 786a58 a09078 c8b89c'); PONT_ = gam('38200e 60391c 8a5a30 b0804c d4a870'); JOINT = gam('24262e 40444e 646a74 8e949c b8bcc0'); TERRE = gam('2c1a10 4a2e1c 6c4628 8e6440 ac845c'); MOUSSES = gam('16280e 2c4a18 4c7426 78a03c a8c868')
def bois_(x0, x1, y0, y1, z0, z1, m=CHENE, axe=None, dt=1, g=None, **k): return pave(x0, x1, y0, y1, z0, z1, m, 'bois', g=g or groupe(), dt=dt, **({'axe': axe} if axe else {}), **k)
def pieu(x, y, h, m=CHENE, r=2.2): return tour(x, y, 0, h, ((0, r), (h-1.4, r), (h, r*.5)), m, 'uni', g=groupe(), k_=.7, dt=1)
# ─── les ponts ───
MA = dict(h=7, l=14)
def paves(im, ox, oy):
    """le dessus d'un pont de pierre : les mêmes pavés que les places (`sols.py`), un ton plus sombre à l'ombre du parapet"""
    import sols as SO
    t = np.array(SO.matiere('pave'))[..., :3]; px = im.load(); J = {tuple(int(v) for v in c)[:3]: k for k, c in enumerate(JOINT)}
    for x in range(im.width):
        for y in range(im.height):
            k = J.get(px[x, y][:3]) if px[x, y][3] == 255 else None
            if k is not None: c = t[y % t.shape[0], x % t.shape[1]]; px[x, y] = tuple(int(v*(1 if k > 3 else .72 if k > 1 else .5)) for v in c)+(255,)
def pont(stade=1, pays='plaines', var=0, l=104, p=44):
    """on le traverse ; var 0 : de gauche à droite (on voit ses arches ou ses pilotis), 1 : du nord au sud. Le bois, puis la pierre, puis la pierre et le fer"""
    L = []; H = 10
    if var == 0:
        a = l/2+12
        if stade == 1:
            L += [bois_(x, x+8, -p, 0, H-3, H-(i*5 % 3)*.5, PONT_, 'y', 1-(i*7 % 3 == 0), graine=int(x)) for i, x in enumerate(np.arange(-a, a-4, 8))]+[bois_(-a, a, -1, 1, H-7, H-3, FONCE)]+[tour(x, -1, -10, H-3, ((-10, 3), (H-3, 3)), CHENE, 'douves', g=groupe(), dt=1) for x in (-l/3, 0, l/3)]
            for y in (-p+1.6, -1): L += [bois_(x-2, x+2, y-2, y+2, H, H+15, CHENE, 'z') for x in np.linspace(-a+4, a-4, 5)]+[rondin(-a+4, a-4, y, H+z, 1.5, CHENE, 'uni', g=groupe(), dt=1) for z in (7, 13)]
        else:
            m = MOELLON if stade == 2 else TAILLE; q = groupe(); L += [pave(-a, a, -p, 0, H-4, H, JOINT, 'uni', g=groupe(), dt=1, graine=4), pave(-a, a, -3, 0, -12, H-4, m, 'maconne', **MA, g=q, dt=1, graine=8)]
            for y in (-p+4, 0): L += [pave(-a, a, y-4, y, H, H+9, m, 'maconne', **MA, g=groupe(), dt=1, graine=3), pave(-a-1, a+1, y-5, y+1, H+9, H+11.4, m, 'uni', g=groupe(), dt=1)]+[pave(x-4, x+4, y-6, y+1.6, H, H+15, m, 'maconne', **MA, g=groupe(), dt=1, graine=9) for x in (-a+4, a-4)]
            if stade > 2: L += [pave(-a+9, a-9, .2, 1, H+3, H+5.4, FER, 'fer', g=groupe(), dt=0)]+sum(([bois_(x-1, x+1, y-1, y+1, H+15, H+24, FER)]+M.lanterne(x, y-3, H+24) for x in (-a+4, a-4) for y in (0,)), [])
        def arches(im, ox, oy):
            if stade == 1: return
            d = ImageDraw.Draw(im)
            for x in (-l/4, l/4): d.ellipse((ox+x-17, oy-H+5, ox+x+17, oy+34), fill=N); d.ellipse((ox+x-16, oy-H+6, ox+x+16, oy+33), fill=hx('0c1c30'))
            px = im.load()
            for x in range(im.width):
                for y in range(min(im.height-1, oy+13), im.height): px[x, y] = (0, 0, 0, 0)
        return rends(L, l+60, 130, bas=40, peint=[paves, arches])
    a = l/2+6; w = p/2
    if stade == 1:
        L += [bois_(-w, w, y, y+8, H-3, H-(i*5 % 3)*.5, PONT_, 'x', 1-(i*7 % 3 == 0), graine=int(y)) for i, y in enumerate(np.arange(-2*a, -4, 8))]+[bois_(-w+3, -w+8, -3, 0, -8, H-3, FONCE, 'z'), bois_(w-8, w-3, -3, 0, -8, H-3, FONCE, 'z')]
        for x in (-w+1, w-1): L += [bois_(x-2, x+2, y-2, y+2, H, H+15, CHENE, 'z') for y in np.linspace(-2*a+3, -3, 5)]+[pave(x-1.4, x+1.4, -2*a+3, -3, H+z-1.4, H+z+1.4, CHENE, 'uni', g=groupe(), dt=1) for z in (7, 13)]
    else:
        m = MOELLON if stade == 2 else TAILLE; L += [pave(-w, w, -2*a, 0, H-4, H, JOINT, 'uni', g=groupe(), dt=1, graine=4), pave(-w, w, -3, 0, -8, H-4, m, 'maconne', **MA, g=groupe(), dt=1, graine=8)]
        for x in (-w+2, w-2): L += [pave(x-2.6, x+2.6, -2*a, 0, H, H+9, m, 'maconne', **MA, g=groupe(), dt=1, graine=3), pave(x-3.4, x+3.4, -2*a-1, 1, H+9, H+11.4, m, 'uni', g=groupe(), dt=1)]+[pave(x-4, x+4, y-6, y+1.6, H, H+15, m, 'maconne', **MA, g=groupe(), dt=1, graine=9) for y in (-2*a+6, 0)]
        if stade > 2: L += sum((M.lanterne(x, -3, H+16) for x in (-w+2, w-2)), [])
    return rends(L, p+70, round(l+150), bas=36, peint=[paves])
# ─── l'enclos ───
def lisse(x0, x1, y, m=CHENE):
    n = max(1, round((x1-x0)/26)); return [rondin(x0, x1, y-1.4, z, 1.5, m, 'uni', g=groupe(), dt=1) for z in (7, 13)]+[bois_(x0+(x1-x0)*k/n-2, x0+(x1-x0)*k/n+2, y-3.4, y+.4, 0, 18, m, 'z') for k in range(n+1)]
def lisse_cote(x, y0, y1, m=CHENE):
    n = max(1, round((y1-y0)/26)); return [pave(x-1.5, x+1.5, y0, y1, z-1.5, z+1.5, m, 'uni', g=groupe(), dt=1) for z in (7, 13)]+[bois_(x-2, x+2, y0+(y1-y0)*k/n-2, y0+(y1-y0)*k/n+2, 0, 18, m, 'z') for k in range(1, n)]
def enclos(stade=1, pays='montagnes', var=0, l=170, p=90):
    """la bergerie : des lisses, une barrière qui bâille, un abreuvoir, une mangeoire de foin sous un auvent"""
    a = l/2; e = -20; T = toit(-a+10, -a+54, 20, 24, pays, y=-p+30, p=.5, e=3, dx=4)
    L = lisse(-a, a, -p)+lisse_cote(-a, -p, 0)+lisse_cote(a, -p, 0)+lisse(-a, e, 0)+lisse(e+34, a, 0)+[penche((e+2+11, 8, 7+6*k), (25, 1.8, 3), rz=38, m=CHENE, t='uni', g=(q := groupe()), dt=1) for k in (0, 1)]+[penche((e+2+11, 8, 10), (24, 1.8, 2.4), rz=38, ry=-22, m=CHENE, t='uni', g=groupe(), dt=1)]
    L += [bois_(x-2, x+2, y-2, y+2, 0, 24, CHENE, 'z') for x in (-a+14, -a+50) for y in (-p+13, -p+28)]+T+[bois_(-a+17, -a+47, -p+14, -p+25, 4, 12, FONCE), pave(-a+19, -a+45, -p+16, -p+23, 12, 15, CHAUME, 'chaume', g=groupe(), dt=1)]
    L += [pave(a-46, a-14, -p+14, -p+26, 0, 9, PIERRE, 'maconne', h=5, l=11, g=(q := groupe()), dt=1, graine=4), pave(a-43, a-17, -p+17, -p+23, 9, 9.2, EAU, 'uni', g=groupe(), dt=0)]
    return rends(L, l+50, p+80, bas=30, peint=[lambda im, ox, oy: [im.putpixel((ox+round(a)+x, oy-p+y), tuple(EAU[k])) for x, y, k in ((-40, 10, 3), (-39, 10, 3), (-38, 10, 4), (-30, 12, 3), (-29, 12, 3), (-24, 9, 4), (-23, 9, 3), (-36, 13, 1), (-35, 13, 1), (-22, 12, 1))]])
# ─── l'épave ───
def epave(stade=1, pays='port', var=0):
    """une coque éventrée, échouée : le bordé déchiré, les membrures à nu, le mât abattu"""
    Lo, l, H = 128, 46, 26; P = FL.contour(Lo, l); K = [FL.tranche(P, H, 0, 5, BLANCHI, -1.5, graine=5, x1=26, dt=-1)]
    for z, x1 in ((3, 22), (9, 6), (15, 14), (21, -10)): K += [dict(q, m=BLANCHI if q['m'] is not FONCE else FONCE) for q in FL.bastingue(P, H, z, 4, BLANCHI, x1=x1, e=2, lisse=BLANCHI)]
    for i, x in enumerate((20, 33, 45, 55)):
        w = l*(.96, .84, .62, .36)[i]; h = (24, 21, 24, 18)[i]
        for s in (-1, 1):
            y = -l/2+s*w/2; g = groupe(); K += [penche((x, y-s*3.2, 5), (3.6, 9, 3.4), rx=s*24, m=BLANCHI, t='uni', g=g, dt=1), bois_(x-1.8, x+1.8, y-1.8, y+1.8, 5, h-(4 if s > 0 else 0)*(i % 2+1), BLANCHI, 'z', g=g)]
    K += [bois_(18, 66, -l/2-2.4, -l/2+2.4, 0, 4, FONCE), penche((69, -l/2, 14), (4, 5, 30), ry=24, m=BLANCHI, t='bois', g=groupe(), dt=1)]
    K += [penche((-8, 15, 3.4), (96, 5.4, 5.4), rz=-9, m=PONT_, t='bois', g=groupe(), dt=1), penche((22, 14, 5), (4, 36, 4), rz=-14, m=PONT_, t='uni', g=groupe(), dt=1), penche((-36, -l/2, 17), (5.4, 5.4, 26), m=PONT_, t='bois', g=groupe(), dt=1)]
    def toile(im, ox, oy):
        d = ImageDraw.Draw(im); q = [(26, -8), (44, -12), (58, -6), (55, 4), (47, 1), (42, 8), (36, 3), (28, 6)]; d.polygon([(ox+a, oy+8+b) for a, b in q], fill=tuple(TOILE[2]), outline=N); [d.line((ox+a, oy+8+b, ox+a-2, oy+8+c), fill=tuple(TOILE[1])) for a, b, c in ((36, -8, 1), (45, -9, 0), (52, -6, 0))]; d.line((ox+30, oy+2, ox+43, oy-2), fill=tuple(TOILE[4]))
    im, ox, oy = rends(K, 240, 130, bas=36, peint=[toile]); return im, ox, oy
# ─── l'antre des loups ───
OS_ = grille(('kk......kk', 'kwk....kwk', '.kwwwwwwk.', 'kwkkkkkkwk', 'kk......kk'), dict(w=gam('d8ccb0')[0])); CRANE = grille(('.kkkkk.', 'kwwwwuk', 'kwkwkuk', 'kwwwwuk', '.kkwuk.', '..kkk..'), dict(w=gam('e8dcc4')[0], u=gam('a89878')[0]))
def antre(stade=1, pays='hors', var=0):
    """un trou bas sous les rochers, des os devant, des yeux au fond (var 1 : éteints, l'antre est vide ; 2 : un seul monstre, les yeux rouges)"""
    g = 700
    def trou(im, ox, oy):
        d = ImageDraw.Draw(im); d.rectangle((ox-25, oy-30, ox+25, oy), fill=hx('08080e')); d.polygon([(ox-25, oy), (ox-20, oy-5), (ox+20, oy-5), (ox+25, oy)], fill=hx('22222a'))
        if var != 1: [d.point((ox+x+i, oy-11+y), fill=hx(c)) for x, y in ((-12, 0), (3, -3))[:2-var//2] for i, c in zip((0, 4, 1, 3), ('ffc820', 'ffc820', '7a4a00', '7a4a00') if not var else ('ff5a20', 'ff5a20', 'b82410', 'b82410'))]
    def sol_(im, ox, oy): colle(im, ox-14, oy+9, OS_); colle(im, ox+17, oy+7, CRANE)
    return rends([], 190, 130, bas=34, peint=[VI.devant([(-44, -10, 44, 26, 34, g), (2, -18, 62, 28, 44, g+1), (46, -10, 40, 26, 30, g+2)]), trou, VI.devant([(-37, 2, 26, 20, 23, g+3), (37, 2, 26, 20, 21, g+4)]), lambda im, ox, oy: im.alpha_composite((i := R_.rocher([R_.bloc(0, -10, 64, 20, 13, g+5, .1, .87, irr=.6)], g+5, mousse=.35, taille=(120, 80, 60, 60))), (ox-60, oy-60-20)), sol_])
# ─── le chantier : on renforce un bâtiment ───
def chantier(stade=2, pays='plaines', var=0):
    """un échafaudage contre la façade, et les matières au pied : des planches, des pierres, du fer au dernier stade"""
    L = []; X = (-44, -15, 15, 44)
    for y in (6, 22): L += [bois_(x-1.6, x+1.6, y-1.6, y+1.6, 0, 62, CHENE, 'z') for x in X]
    for z in (28, 54): L += [bois_(-48, 48, y, y+4.4, z, z+2, PONT_, graine=z+y) for y in (5, 10, 15, 20)]+[rondin(-47, 47, 24, z-1.4, 1.3, CHENE, 'uni', g=groupe(), dt=1)]
    L += [penche((0, 25, 42), (32, 1.6, 2), ry=s*41, m=CHENE, t='uni', g=groupe(), dt=1) for s in (1,)]+FL.echelle(-30, 26, 0, 30)
    L += [dict(q) for q in M.planches(64, 24, 5, 40)]+[pave(60+i*11-j*0, 70+i*11, 34, 42, j*6, 6+j*6, PIERRE, 'uni', g=groupe(), dt=1-j % 2) for j in range(2) for i in range(3-j)]
    if stade > 2: L += sum((M.lingot(-64+i*13, 32, 0) for i in range(2)), [])+M.lingot(-57, 32, 4)
    else: L += M.tonneau(-62, 30)[:]
    return rends(L, 230, 130, bas=60)
# ─── de petites choses ───
def buisson(stade=1, pays='hors', var=0):
    """un buisson épais au bord du chemin : on s'y cache à deux (var : 0 vert, 1 sombre, 2 d'altitude)"""
    im = Image.new('RGBA', (90, 70)); T = (A.VERT, A.SOMBRE, A.SAPIN)[var]; ox, oy = 45, 56; o = Image.new('RGBA', im.size); ImageDraw.Draw(o).ellipse((ox-28, oy-7, ox+24, oy+6), fill=(0, 0, 0, 88)); im.alpha_composite(o)
    A.feuillage(im, [(ox-4, oy-28, 14, 9), (ox+12, oy-24, 13, 9), (ox-17, oy-20, 12, 9), (ox+3, oy-16, 16, 10), (ox+20, oy-13, 11, 8), (ox-14, oy-9, 14, 9), (ox+8, oy-6, 15, 8)], T, 'ronde', 4+var); return im, ox, oy
def tombe(stade=1, pays='plaines', var=0):
    """un tertre, une croix de bois ou une dalle, un petit bouquet : ce que le mort avait est dessous"""
    L = [tour(0, -1, 0, 5, ((0, 15), (3, 13), (5, 8)), TERRE, 'uni', g=groupe(), k_=.5, dt=1)]
    if var == 0: L += [bois_(-1.8, 1.8, -10, -7, 0, 26, CHENE, 'z', g=(q := groupe())), bois_(-8, 8, -9.6, -6.6, 15, 19, CHENE, g=q)]
    else: L += [pave(-8, 8, -11, -6, 0, 18, PIERRE, 'uni', g=(q := groupe()), dt=1), pave(-6, 6, -11, -6, 18, 21, PIERRE, 'uni', g=q, dt=1)]
    def fleurs_(im, ox, oy): import moisson as MO; [MO.fleur(im, ox+x, oy+y, s, k) for k, (x, y, s) in enumerate(((-7, 2, 'coquelicot'), (-3, 4, 'bleuet'), (2, 3, 'coquelicot')))]
    return rends(L, 60, 60, bas=16, peint=[fleurs_])
def butin(stade=1, pays='hors', var=0):
    """le coffre caché : à moitié sous les feuilles"""
    def f(im, ox, oy): i = Image.new('RGBA', im.size); A.feuillage(i, [(ox-17, oy-8, 9, 6), (ox-10, oy-1, 9, 5), (ox+17, oy-1, 8, 5)], A.SOMBRE, 'petite', 6); im.alpha_composite(i)
    return rends(M.coffre(0, 0), 80, 60, bas=16, peint=[f])
def pancarte(stade=1, pays='plaines', var=0):
    """à l'entrée d'un pays : un poteau, deux planches en flèche, le nom gravé"""
    L = [bois_(-2.4, 2.4, -4, 0, 0, 44, CHENE, 'z'), tour(0, -1, 0, 4, ((0, 7), (4, 5)), PIERRE, 'uni', g=groupe(), dt=0)]
    for s, z, a, b in ((1, 30, -9, 22), (-1, 17, -9, 20)):
        q = groupe(); x0, x1 = (a, b) if s > 0 else (-b, -a); L.append(pave(x0, x1, 0, 2, z, z+11, CHENE, 'bois', lame=5, g=q, dt=1, graine=z)); p = x1 if s > 0 else x0
        L += [pave(*sorted((p+s*k, p+s*(k+1.4))), 0, 2, z+k, z+11-k, CHENE, 'uni', g=q, dt=1) for k in (1, 2.4, 3.8, 5)]
    def grave(im, ox, oy):
        px = im.load(); c = tuple(FONCE[1])
        for (s, z), l in (((1, 30), (3, 2, 4, 2, 3)), ((-1, 17), (2, 4, 3, 2))):
            x = ox+(-3 if s > 0 else -15)
            for n in l:
                for i in range(n): px[x+i, oy-z-7] = px[x+i, oy-z-4] = c
                x += n+1
    return rends(L, 90, 90, bas=30, peint=[grave])
def grand_arbre(stade=1, pays='plaines', var=0):
    """l'arbre où l'on monte pour voir loin : le vieux chêne, une échelle contre le tronc, un plancher dans les branches"""
    t = A.quel('1B'); im = t.copy(); z = 52; m = CHENE
    L = [pave(-24, 24, -12, 6, z, z+4, m, 'bois', lame=6, g=groupe(), dt=1, graine=3)]+[pave(x-1.6, x+1.6, 3, 6, z+4, z+17, FONCE, axe='z', g=groupe(), dt=1) for x in (-23, -8, 8, 23)]+[rondin(a, b, 4.6, z+y, 1.4, m, 'uni', g=groupe(), dt=1) for y in (10, 16) for a, b in ((-24, -8), (8, 24))]
    L += [pave(x-1.6, x+1.6, 6, 8, 0, z+9, m, axe='z', g=groupe(), dt=1) for x in (-6.5, 6.5)]+[pave(-6, 6, 6, 7.4, h, h+2, m, 'uni', g=groupe(), dt=1) for h in range(6, z, 7)]
    a, ox, oy = rends(L, 80, 110, bas=20); a = np.array(a); a[a[..., 3] < 255] = 0; b = Image.fromarray(a); im.alpha_composite(b, (A.CX-ox, A.SOL-oy)); return im, A.CX, A.SOL
def panneau(stade=1, pays='plaines', var=0):
    """l'ardoise devant la taverne : les commandes s'y écrivent à la craie, sous un petit toit"""
    L = [bois_(x-2, x+2, -4, 0, 0, 40, CHENE, 'z') for x in (-22, 22)]+[pave(-20, 20, -3, -1, 9, 35, FONCE, 'uni', g=(q := groupe()), dt=1), pave(-18, 18, -2.4, -.4, 11, 33, NOIR, 'uni', g=groupe(), dt=0)]+toit(-22, 22, 6, 39, pays, y=2, p=.7, e=3, dx=4)
    def craie(im, ox, oy):
        px = im.load(); c = hx('c8ccd0')
        for j, (a, b) in enumerate(((-14, 2), (-14, 9), (-14, -1), (-14, 5))):
            for x in range(a, b): (x*7+j) % 6 and px.__setitem__((ox+x, oy-29+j*5), c)
            px[ox+12, oy-29+j*5] = px[ox+13, oy-29+j*5] = tuple(OR[3])
    return rends(L, 90, 80, bas=16, peint=[craie])
def abri(stade=1, pays='hors', var=0):
    """un abri de branches au bord du chemin : on y dort sur la paille quand on n'a rien"""
    L = [penche((s*13, -16, 14), (2.6, 34, 30), ry=s*42, m=MOUSSES if s < 0 else CHAUME, t='chaume', g=groupe(), dt=0) for s in ()]+[bois_(x-1.8, x+1.8, -30, -27, 0, 30, CHENE, 'z') for x in (-19, 19)]+[rondin(-23, 23, -28, 30, 1.8, CHENE, 'uni', g=groupe(), dt=1)]
    L += [penche((-22+i*5.6, -15, 15.4), (5.2, 36, 2), rx=-45, m=(FONCE, CHENE)[i % 2], t='uni', g=groupe(), dt=1) for i in range(0)]
    T = toit(-22, 22, 26, 18, 'hors', y=-6, p=.55, e=3, dx=4); return rends(M.paillasse(0, 0, 24, 30)+[bois_(x-1.8, x+1.8, -8, -5, 0, 19, CHENE, 'z') for x in (-19, 19)]+T, 90, 80, bas=16)
DEHORS = dict(pont=pont, enclos=enclos, epave=epave, antre=antre, chantier=chantier, buisson=buisson, tombe=tombe, butin=butin, panneau=panneau, pancarte=pancarte, grand_arbre=grand_arbre, abri=abri)
VI.BATIMENTS.update(DEHORS)
TOUT = ['pont:1:plaines', 'pont:2:plaines', 'pont:3:plaines', 'pont:1:plaines:1', 'pont:2:plaines:1', 'enclos:1:montagnes', 'epave:1', 'antre:1:hors', 'antre:1:hors:1', 'chantier:2', 'chantier:3', 'buisson:1:hors', 'buisson:1:hors:1', 'buisson:1:hors:2', 'tombe:1:plaines', 'tombe:1:plaines:1', 'butin:1:hors', 'panneau:1:plaines', 'panneau:1:montagnes', 'abri:1:hors']
if __name__ == '__main__': v = sys.argv[1:]; a = VI.planche(v[1:] or TOUT); a.resize((a.width*2, a.height*2), 0).convert('RGB').save(v[0] if v else art_('decor-dehors.png'))
