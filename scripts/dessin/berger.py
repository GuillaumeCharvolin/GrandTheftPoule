"""Le berger : il accroche le mouton au cou avec sa houlette et tire, plusieurs fois, pour rien : le mouton s'arc-boute et recule ; et d'un coup, boum, le mouton saute sur ses épaules (le rythme demandé par l'utilisateur)
Ni sang ni mise à mort. Un mouton adulte s'attrape, un agneau non. Retour en trois images : rien, un agneau, le mouton.
Le mouton est un volume recalculé à chaque pose (des boules de laine, un cou, une tête, quatre pattes), jamais une image tournée ; le berger est un corps qui existe déjà, déplacé de quelques pixels.
python3 berger.py -> berger.gif ; `cycle` -> berger.png"""
from base import art_
import sys; sys.dont_write_bytecode = True
import functools, math, os, random
import numpy as np
from PIL import Image, ImageDraw
import arbres as A, bucheron as B, moisson as M, outils as O, rochers as R_
from arbres import N, gam, hx
PRE = gam('38561f 47692a 587e34 7ea24a'); LAINE = gam('8c8494 c0b4b4 e8dccc fffaf0'); PEAU = gam('2c2630 463e4c 6a6070 948a98')

# ─── le mouton ───
# la laine : un œuf bien rond, bordé de bosses régulières comme un nuage ; (0, 0) = entre ses pattes, au sol ; (devant, haut, long, haut)
OEUF = (-1.4, 11.4, 9.4, 6.4); BOSSES = [(OEUF[0]+OEUF[2]*math.cos(a), OEUF[1]+OEUF[3]*math.sin(a), 3.3) for a in (math.radians(12+32.7*k) for k in range(11))]
RONDS = [(-1.4+dx, 11.4+dz) for dz, dec in ((6.4, 2.6), (2.2, 0), (-2, 2.6), (-6.2, 0)) for dx in (-10.4+dec, -5.2+dec, dec, 5.2+dec, 10.4+dec)]      # les bosses du milieu, en quinconce : elles font onduler la lumière
POSES_M = {      # tête : (devant, haut, angle : 0 = droit devant, 90 = vers le sol) ; pattes : où se pose chaque pied (arrière, avant) ; penche : le dos recule ; haut : le corps s'abaisse
 'debout': dict(tete=(12.5, 15, 28), pieds=(-8, -5, 4, 7)), 'broute': dict(tete=(13, 5.5, 62), pieds=(-8, -5, 4, 7), bas=.4), 'broute2': dict(tete=(12.4, 4.6, 70), pieds=(-8, -5, 4, 7), bas=.4),
 'pris': dict(tete=(13.6, 11.6, 24), pieds=(-7, -4, 5, 9), penche=-1), 'tient': dict(tete=(15.4, 9.6, 8), pieds=(-3, 1, 9, 12.5), penche=-3, bas=1.6), 'tient2': dict(tete=(15.8, 9, 14), pieds=(-2.4, 1.6, 9.6, 13), penche=-3.4, bas=2),
 'porte': dict(tete=(13.6, 12.4, 14), pieds=(0, 0, 0, 0)),
 'recule': dict(tete=(11, 16.5, 16), pieds=(-9.5, -5, 2, 6.5), penche=-1.4, bas=-.8)}
GRAND, PETIT = .85, .54      # le mouton, l'agneau
@functools.lru_cache(None)
def mouton(s=1, pose='debout', k=GRAND, tourne=0, saut=False, pattes=True):
    """{(x, y): couleur}, (0, 0) = son pied ; s : vers où il regarde ; k : sa taille (PETIT : l'agneau) ; tourne : le corps bascule (en l'air)"""
    p = POSES_M[pose]; pen, bas = p.get('penche', 0), p.get('bas', 0); G = {}; Z = {}; a = math.radians(tourne); grosse = 1.12 if k > .7 else 1.42
    def E(f, z): f, z = f*k, z*k; c = 9*k; f, z = f*math.cos(a)+(z-c)*math.sin(a), c+(z-c)*math.cos(a)-f*math.sin(a); return s*f, -z      # l'écran
    def corps(f, z): return f+pen*z/12, z-bas
    def boule(f, z, r, tons, plat=1., gros=None):
        """gros : le grand volume dont elle fait partie (devant, haut, long, haut) ; c'est lui qui prend la lumière, la boule ne fait que l'onduler"""
        x, y = E(f, z); r *= k; g = gros and (*E(*gros[:2]), gros[2]*k, gros[3]*k)
        for i in range(math.floor(x-r)-1, math.ceil(x+r)+2):
            for j in range(math.floor(y-r)-1, math.ceil(y+r)+2):
                u, v = (i-x)/r, (j-y)/(r*plat); d = u*u+v*v
                if d > 1: continue
                l = .55*u-.75*v-.25*d
                if g: U, V = (i-g[0])/g[2], (j-g[1])/g[3]; l = .5*U-.72*V+.05+l*.16
                G[i, j] = tons[3 if l > .5 else 2 if l > -.18 else 1 if l > -.6 else 0]
    def patte(f0, z0, f1, z1, fond):
        x0, y0 = E(f0, z0); x1, y1 = E(f1, z1); n = max(2, round(math.hypot(x1-x0, y1-y0)*2))
        for q in range(n+1):
            x, y = round(x0+(x1-x0)*q/n), round(y0+(y1-y0)*q/n); G[x, y] = PEAU[0 if fond else 1]; G[x+1, y] = PEAU[0 if fond else 2]
    P = p['pieds'] if not saut else (-13, -10, 9, 12); h = 0 if not saut else 2.5
    for q in (1, 3) if pattes else (): f, z = corps((-6, 0, 0, 5.4)[q], 6); patte(f, z, P[q], h, True)
    f, z = corps(-13, 11.5); boule(f, z, 2, LAINE)
    TOUT = (*corps(*OEUF[:2]), 12.6, 9.6)
    for q in (0, 2) if pattes else (): f, z = corps((-8, 0, 3.6)[q], 6); patte(f, z, P[q], h, False)
    tf, tz, ta = p['tete']; tf, tz = (tf, tz) if k > .7 else (tf+1.5, tz+1.5)
    for f, z, r in BOSSES: boule(*corps(f, z), r, LAINE, 1., TOUT)
    x0, y0 = E(*corps(*OEUF[:2])); C = [E(*corps(*q)) for q in RONDS]
    for i in range(-14, 15):
        for j in range(-14, 15):
            u, v = i*math.cos(a)+s*j*math.sin(a), j*math.cos(a)-s*i*math.sin(a)      # l'œuf bascule avec le corps
            if (u/(OEUF[2]*k))**2+(v/(OEUF[3]*k))**2 > 1: continue
            x, y = round(x0)+i, round(y0)+j; U, V = i/(12.6*k), j/(9.6*k); d = min(math.hypot(x-p_, y-q_) for p_, q_ in C)/(3.1*k); l = .5*U-.72*V+.12-.26*d*d
            G[x, y] = LAINE[3 if l > .42 else 2 if l > -.22 else 1 if l > -.62 else 0]
    cf, cz = corps(6.6, 12)      # le cou, de la poitrine à la nuque
    for q in (.25, .6): boule(cf+(tf-1.5-cf)*q, cz+(tz-cz)*q, 3.5-q*.6, LAINE, 1., TOUT)
    # la tête : un museau sombre, une oreille qui pend, un œil
    c, d = math.cos(math.radians(ta)), math.sin(math.radians(ta)); T = lambda u, w: (tf+u*c-w*d*0+w*d, tz-u*d+w*c)
    for q in range(5): boule(*T(-.5+q*1.05, 0), (2.9-q*.24)*grosse, PEAU)
    boule(*T(-1.8, 2.2), 2.5*grosse, LAINE)      # le toupet
    x, y = E(*T(-1.4, .4)); x, y = round(x), round(y)
    for i, j, t in ((0, 0, 3), (-s, 1, 2), (-s, 0, 3), (-2*s, 1, 2), (-2*s, 2, 1)): G[x+i, y+j] = PEAU[t]
    x, y = E(*T(1.5, .9)); x, y = round(x), round(y); G[x, y] = hx('ffffff'); G[x+s, y] = N
    return G
def dessine(im, x, y, P): M.rang(im, [(x, y, P)])
def cou(pose): p = POSES_M[pose]; f, z, _ = p['tete']; return round((f-4.2)*GRAND), round((z-1)*GRAND)      # où passe la houlette
def floc(im, x, y, k):
    """un petit flocon de laine, sans contour"""
    px = im.load(); x, y = round(x), round(y); px[x, y] = px[x+1, y] = LAINE[3]; px[x, y+1] = LAINE[2]; px[x+1, y+1] = LAINE[1]
    if k % 2: px[x-1, y+1] = LAINE[1]; px[x, y-1] = LAINE[3]
def vole(im, x, y, sol, t, n, force, g):
    """la laine arrachée : elle saute, puis descend en se balançant, et reste par terre"""
    r = random.Random(g)
    for k in range(n):
        u, w, v = r.uniform(-1.5, 1.5), force*r.uniform(.6, 1.1), r.uniform(0, 7); e = t-k % 2
        if e < 0: continue
        X, Y = x+u*8*(1-.88**e), y-w*9*(1-.8**e)+max(0, e-4)*.8; bas = sol+v; floc(im, X+(math.sin(e*.5+k)*1.5 if Y < bas else 0), min(Y, bas), k)
def vide(im, x, y):
    """le mouton n'est plus là : l'herbe couchée, un peu de laine, sans contour, on marche dessus"""
    px = im.load()
    for i, j, l in ((-9, 0, 7), (0, 3, 9), (5, -1, 6), (-4, -2, 5)):      # des mèches d'herbe couchées, pleines
        for q in range(l): px[x+i+q, y+j] = PRE[3 if 0 < q < l-1 else 2]; px[x+i+q, y+j+1] = PRE[1]
    floc(im, x-5, y, 1); floc(im, x+6, y+2, 0)

# ─── le geste ───
PAS = 33      # du berger au mouton
# la vue du corps, son pas, son avancée, la houlette (la main avant : x, hauteur ; l'angle), l'autre main (None : sur le manche)
POSES = {'repos': ('E', None, 0, (9, 11, 0), (3, 9)), 'tend': ('E', 4, 2, (9, 12, 45), None), 'accroche': ('E', 4, 3, (9, 12, 74), None), 'tire': ('E', 4, 0, (9, 12, 74), None), 'tire2': ('E', 4, -1, (9, 12, 74), None), 'glisse': ('E', None, -3, (9, 10, 45), None),
         'haut': ('SE', 4, 1, (9, 17, 22.5), None), 'force': ('E', 4, -2, (9, 12, 74), None), 'force2': ('E', 4, -3, (9, 12, 74), None), 'boum': ('SE', 0, -5, (13, 15, 11), (-8, 14)), 'attend': ('SE', None, -4, (15, 10, 0), (-8, 15)), 'porte': ('SE', None, -4, (15, 10, 0), (-7, 10))}
COUP = ['tend', 'tend', 'accroche', 'tire', 'tire2', 'tire', 'tire2', 'glisse']+['repos']*7
DERNIER = ['tend']+['haut']*5+['accroche']+['tire', 'tire2', 'tire', 'tire2', 'force', 'force2', 'force', 'force2', 'force2']+['boum']*3+['attend']*6+['porte']*22+['repos']*2; CHOC, BOUM = 6, 16; VOL = 9; DEBUT = 6; IMPACT = 2
TIENT = {'accroche': 'pris', 'tire': 'tient', 'tire2': 'tient2', 'force': 'tient', 'force2': 'tient2'}      # le mouton pendant qu'on tire
RETOUR = [('recule', 1, 2), ('recule', 3, 0), ('debout', 2, 1), ('debout', 0, 0)]      # quand elle glisse : sa pose, son recul, son petit saut
MIROIR = M.MIROIR
def duree(n): return DEBUT+len(COUP)*(n-1)+len(DERNIER)
def pose(t, n):
    if t < DEBUT: return 'repos', -1, 0
    q, i = divmod(t-DEBUT, len(COUP))
    if q < n-1: return COUP[i], q, i
    i = t-DEBUT-len(COUP)*(n-1); return (DERNIER[i] if i < len(DERNIER) else 'repos'), n-1, i
def crochet(nom):
    """où est le creux de la houlette, compté depuis le berger au repos"""
    _, _, d, (hx_, hz, an), _ = POSES[nom]; a = math.radians(an); return d+hx_+14*math.sin(a)+3*math.cos(a), hz+14*math.cos(a)-3*math.sin(a)
def lui(im, x, y, s, nom, qui, derriere=None, devant=None):
    vue, pas, d, (ux, uz, an), autre = POSES[nom]; vue = vue if s > 0 else MIROIR[vue]; X = x+s*d; me, ou, id_ = qui; im.alpha_composite(A.ombre(), (X-9, y-2)); derriere and derriere(X, y)
    im.alpha_composite(B.corps(me, ou, vue, pas, qui=id_), (X-(16 if s > 0 else 15), y-36)); P = O.main_de(me, ou, 0, id_); devant and devant(X, y)
    def main(u, z): px = im.load(); [px.__setitem__((X+s*u-1+i, y-z-1+j), c) for (i, j), c in O.dessin_main(P).items()]
    autre and main(*autre); px = im.load(); [px.__setitem__((X+s*ux-1+i, y-uz-1+j), c) for (i, j), c in O.dessin('houlette', 3, s if an >= 0 else -s, abs(an)).items()]; main(ux, uz)
    if not autre: a = math.radians(an); main(round(ux-6*math.sin(a)), round(uz-6*math.cos(a)))
def epaules(im, X, y, s, bas=0):
    """le mouton couché sur ses épaules, derrière la tête ; il regarde de l'autre côté de la houlette"""
    dessine(im, X, y-9+bas, mouton(-s, 'porte', pattes=False))
def pattes(im, X, y, s, bas=0):
    """les pattes qui pendent devant, deux de chaque côté"""
    G = {}
    for u in (-7, 6):
        for z in range(9, 16): G[s*u, -z+bas] = PEAU[1]; G[s*u+1, -z+bas] = PEAU[2]
    dessine(im, X, y, G)
def etape(im, x, y, s, t, n, qui):
    """(x, y) : le mouton au repos ; s : de quel côté regarde le berger ; le mouton lui fait face"""
    nom, q, i = pose(t, n); der = q == n-1; hx_ = x-s*PAS
    if der and i >= BOUM:
        e = i-BOUM
        if e < VOL:      # il saute par-dessus la houlette et fait un tour sur lui-même
            u = (e+1)/VOL; X = x-s*(PAS+4)*u*.98; h = 12*u+4*28*u*(1-u); vide(im, x, y); M.ombre(im, round(x-s*PAS*u), y+1, 9); saute = lambda *_: dessine(im, round(X), round(y-h), mouton(-s, 'debout', GRAND, round(-360*u), True)); fin = e >= VOL-3      # il retombe derrière sa tête
            lui(im, hx_, y, s, nom, qui, saute if fin else None); fin or saute()
        elif nom == 'porte' or nom == 'attend': b = {0: 3, 1: 2, 2: -1}.get(e-VOL, 0); vide(im, x, y); lui(im, hx_, y, s, 'porte', qui, lambda X, Y: epaules(im, X, Y, s, b), lambda X, Y: pattes(im, X, Y, s, b))
        else: vide(im, x, y); lui(im, hx_, y, s, nom, qui)
        vole(im, x-s*6, y-10, y, e, 9, 1.5, 3)
    else:
        m, dx, h = 'debout', 0, 0
        if t < 3: m = 'broute'
        elif nom in TIENT: m = TIENT[nom]; dx = -s*round(crochet('accroche')[0]-crochet(nom)[0]-(cou(m)[0]-cou('pris')[0]))
        elif q >= 0 and nom in ('glisse', 'repos') and i >= COUP.index('glisse') and not der:
            k = i-COUP.index('glisse')
            if k < len(RETOUR): m, r_, h = RETOUR[k]; dx = s*r_
        M.ombre(im, x+dx, y+1, 12); dessine(im, x+dx, y-h, mouton(-s, m)); lui(im, hx_, y, s, nom, qui)
    for c in range(n-1): vole(im, x-s*8, y-11, y, t-(DEBUT+len(COUP)*c+COUP.index('glisse')), 2, .7, c+11)

# ─── l'alpage : une prairie rase de montagne, des plaques de cailloux au pied des rochers et des sapins ; on marche dessus, donc pas de contour noir ───
CAILLOU = gam('4c4a42 66645a 827f72 a29e8e')
def sol(w, h, pieds, g=6):
    Xs, Ys = np.meshgrid(np.arange(w), np.arange(h)); C = R_.cellules(g+53, w, h, 17, .42)+R_.cellules(g+54, w, h, 8, .42)*.5; e = R_.bruit(g, w, h, 26)*9+R_.bruit(g+1, w, h, 8)*4; pres = np.min([np.hypot(Xs-x, (Ys-y)*1.7)-r_ for x, y, r_ in pieds], 0)+e
    T = np.array(PRE+CAILLOU, np.uint8); a = T[np.where(pres < 0, 4+np.select([C > .85, C < -.9], [2, 0], 1), np.where(pres < 2.5, 0, np.select([C > .95, C < -.95], [2, 0], 1)))]; im = Image.fromarray(a).convert('RGBA'); r = random.Random(g); q = im.load()
    for _ in range(w*h//150):
        x, y = r.randrange(3, w-5), r.randrange(3, h-4)
        if pres[y, x] < -5:      # un caillou : une face claire, son ombre
            for i, j, k in ((0, 0, 6), (1, 0, 7), (2, 0, 6), (0, 1, 5), (1, 1, 5), (2, 1, 4), (0, 2, 4), (1, 2, 4)): q[x+i, y+j] = tuple(int(v) for v in T[k])
        elif pres[y, x] > 4: q[x, y] = q[x, y+1] = PRE[3]; q[x+2, y+1] = PRE[3]
    return im
def fleur(im, x, y, k):
    """une petite fleur des montagnes : cinq pétales et un cœur, son ombre"""
    px = im.load(); c, o = ((hx('fff4d8'), hx('e8b428')), (hx('f0c838'), hx('a86818')), (hx('9878d8'), hx('f0e088')))[k % 3]; px[x, y+2] = px[x, y+3] = PRE[0]; px[x+1, y+3] = PRE[0]
    for i, j in ((-1, 0), (1, 0), (0, -1), (0, 1)): px[x+i, y+j] = c
    px[x, y] = o
@functools.lru_cache(None)
def roche(g, l): return R_.rocher([R_.bloc(-l*.2, 0, l*1.15, l*.8, l*.8, g), R_.bloc(l*.6, 2, l*.6, l*.55, l*.45, g+5)], g, taille=(64, 56, 32, 44))
def arbre(im, code, x, y): im.alpha_composite(A.quel(code), (max(0, x-A.CX), max(0, y-A.SOL)), (max(0, A.CX-x), max(0, A.SOL-y), 400, 400))
CUEILLE = {(196, 122): (1, 4, ('berger', 'montagnes', 'gisele_toison')), (106, 176): (-1, 5, ('berger', 'montagnes', 'garin_houlette'))}; IMAGE = 18
def broute(t, g):
    """les autres : ils broutent, lèvent la tête un moment, recommencent"""
    t = (t+g*37) % 90; return 'debout' if t < 26 else ('broute', 'broute2')[(t//6) % 2]
def film(Z=3):
    """un alpage : des moutons qui broutent, un agneau, deux bergers"""
    import ville
    w, h, m = 320, 210, 130; P = lambda x, y: (m+x, m+y); AR = [('2F', 22, 66), ('2D', 58, 54), ('2F', 262, 52), ('2E', 300, 68), ('2C', 4, 134), ('2D', 316, 150)]; RO = [(112, 58, 3, 15), (146, 52, 8, 11), (214, 56, 12, 13), (28, 196, 5, 10), (286, 200, 9, 9)]
    TR = {(70, 100): (1, 0, GRAND), (118, 112): (-1, 1, GRAND), (94, 126): (1, 2, PETIT), (262, 112): (-1, 3, GRAND), (212, 176): (1, 5, GRAND), (240, 188): (-1, 4, PETIT)}; fin = duree(5)+4; occ = [*TR, *CUEILLE, *((X-v[0]*PAS, Y) for (X, Y), v in CUEILLE.items())]
    f = sol(w+2*m, h+2*m, [(*P(x, y), 17) for _, x, y in AR]+[(*P(x, y), l*1.7) for x, y, g, l in RO]); r = random.Random(8); Q = []; pris = []
    for _ in range(900):
        x, y = r.randint(8, w-10), r.randint(70, h-8)
        if len(pris) < 13 and all(math.hypot(x-a, (y-b)*1.5) > 24 for a, b in occ) and all(math.hypot(x-a, (y-b)*1.5) > 22 for a, b in pris+[(a, b) for _, a, b in AR]+[(a, b) for a, b, *_ in RO]): pris.append((x, y)); [fleur(f, m+x+i, m+y+j, len(pris)) for i, j in ((0, 0), (6, 3), (-4, 5))[:1+len(pris) % 3]]
    Q += [(y, lambda im, x=x, y=y, g=g, l=l: (M.ombre(im, *P(x, y-1), l+5, 6), im.alpha_composite(roche(g, l), (m+x-32, m+y-44)))) for x, y, g, l in RO]
    Q += [(y, lambda im, c=c, x=x, y=y: arbre(im, c, *P(x, y))) for c, x, y in AR]; bandes = {}
    for y, d in Q: bandes.setdefault(y, Image.new('RGBA', f.size)); d(bandes[y])
    F = []
    for t in range(fin+3*IMAGE):
        im = f.copy()
        for x, y in sorted([*TR, *CUEILLE, *((None, y) for y in bandes)], key=lambda p: p[1]):
            if x is None: im.alpha_composite(bandes[y]); continue
            X, Y = P(x, y)
            if (x, y) in TR: s, g, k = TR[x, y]; M.ombre(im, X, Y+1, 12 if k == GRAND else 8); dessine(im, X, Y, mouton(s, broute(t, g), k)); continue
            s, n, qui = CUEILLE[x, y]
            if t < fin: etape(im, X, Y, s, t, n, qui); continue
            e = (t-fin)//IMAGE
            if e == 0: vide(im, X, Y)
            else: k = (PETIT, GRAND)[e-1]; M.ombre(im, X, Y+1, 12 if e == 2 else 8); dessine(im, X, Y, mouton(-s, broute(t, 1), k))
            lui(im, X-s*PAS, Y, s, 'repos', qui)
        F.append(im.crop((m, m, m+w, m+h)).resize((w*Z, h*Z), 0))
    return F
def cycle():
    """du premier coup au retour"""
    K = 4; l, h, n = 110, 84, 4; d = DEBUT+len(COUP)*(n-1); im = sol(l*4, h*2, [(-99, -99, 1)], 9); T = []; qui = ('berger', 'montagnes', 'gisele_toison')
    for k, nom in enumerate(('un mouton', 'il résiste', 'encore', 'boum', 'sur les épaules', 'plus rien', 'un agneau', 'un mouton')):
        o = Image.new('RGBA', (300, 260)); x, y = 150, 150
        if k < 5: etape(o, x, y, 1, (0, DEBUT+3, d+13, d+BOUM+3, d+BOUM+VOL+6)[k], n, qui)
        elif k == 5: vide(o, x, y)
        else: M.ombre(o, x, y+1, 8 if k == 6 else 12); dessine(o, x, y, mouton(-1, 'debout', PETIT if k == 6 else GRAND))
        a = x-70 if k < 5 else x-l//2; im.alpha_composite(o.crop((a, y-68, a+l, y-68+h)), (k % 4*l, k//4*h)); T.append((k % 4*l+l//2, k//4*h+2, nom, 24))
    im = im.resize((im.width*K, im.height*K), 0); A.ecrit(im, T, K); im.convert('RGB').save(art_('berger.png'))
if __name__ == '__main__' and 'geste' in sys.argv:      # pour vérifier : geste <png> <images séparées par des virgules> <côté>
    L = [int(v) for v in sys.argv[3].split(',')]; s_ = int(sys.argv[4]); l, h = 96, 70; im = A.herbe(l*6, h*((len(L)+5)//6))
    for k, t in enumerate(L):
        o = Image.new('RGBA', (300, 260)); etape(o, 150, 150, s_, t, 3, ('berger', 'montagnes', 'gisele_toison' if s_ > 0 else 'garin_houlette')); a = 150-(68 if s_ > 0 else 28); im.alpha_composite(o.crop((a, 92, a+l, 92+h)), (k % 6*l, k//6*h))
    im.resize((im.width*3, im.height*3), 0).save(sys.argv[2])
if __name__ == '__main__' and 'cycle' in sys.argv: cycle()
elif __name__ == '__main__' and 'geste' not in sys.argv: F = film(); print(len(F)); O.gif('berger.gif', F, 50)
