"""La souche et la chute des trois chênes qu'on coupe (1A, 1D, 1E). L'arbre est une donnée : à chaque image on tourne ses POINTS autour de l'entaille,
puis on le redessine ; aucun pixel n'est tourné, et la lumière vient toujours d'en haut à droite, qu'il tombe à gauche ou à droite.
`python3 scripts/dessin/chute.py` → art/patrons/chute.gif (et -lente), arbres-chenes.png"""
import sys; sys.dont_write_bytecode = True
import functools, math, os, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw
import arbres as A, outils
from arbres import N, hx, gam, VERT, ECORCE, COUPES
LARGE, HAUT, X0, SOL, COUPE = 268, 158, 134, 122, 11      # l'image, le pied, la hauteur de l'entaille (à la hauteur du genou)
COEUR = gam('8a5a24 c08c48 e4bc74 f8dca4')

def grand(f):
    """les outils de arbres.py, sur une image plus large"""
    def g(*a, **k):
        avant = A.W, A.H, A.CX, A.SOL; A.W, A.H, A.CX, A.SOL = LARGE, HAUT, X0, SOL
        try: return f(*a, **k)
        finally: A.W, A.H, A.CX, A.SOL = avant
    return g
def scie(chemins):
    """les lignes de l'arbre coupées à la hauteur de l'entaille : (la souche, ce qui tombe)"""
    sous, sur = [], []
    for c in chemins:
        b, h = [q for q in c if q[1] <= COUPE], [q for q in c if q[1] > COUPE]
        if b and h:
            i = next(k for k, (p, q) in enumerate(zip(c, c[1:])) if (p[1] <= COUPE) != (q[1] <= COUPE)); p, q = c[i], c[i+1]; t = (COUPE-p[1])/(q[1]-p[1]); m = tuple(p[k]+(q[k]-p[k])*t for k in range(3)); b, h = b+[m], [m]+h
        if len(b) > 1: sous.append(b)
        if len(h) > 1: sur.append(h)
    return sous, sur
def milieu(code): c = scie(COUPES[code]['tronc'])[1][0][0]; return c[0], c[2]
def tourne(q, code, sens, angle, retard, pose):
    """un point (x, h) de l'arbre debout → le même quand l'arbre penche. retard : le haut et les feuilles traînent derrière le tronc ; pose (0 à 1) : couché, il s'écrase un peu et glisse de la souche"""
    mx, mw = milieu(code); px = mx+sens*mw*.8; x, h = q[0]-px, q[1]-COUPE; a = math.radians(max(0, angle-retard*max(0, h)/80)); c, s = math.cos(a), math.sin(a)
    X, Y = x*c+sens*h*s, -sens*x*s+h*c; axe = h*c
    if pose and Y < axe: Y = axe+(Y-axe)*(1-.45*pose)
    return px+X+sens*7*pose, COUPE+Y-10*pose+min(7, max(0, h)*.08)*pose
def ombre(im, code, sens, angle, seule):
    """debout, l'ombre de l'arbre ; en tombant, celle de la couronne se détache du pied et s'étale"""
    l0, h0, _ = COUPES[code].get('ombre', (26, 7, 0)); k = math.sin(math.radians(angle)); o = Image.new('RGBA', im.size); d = ImageDraw.Draw(o); haut = max(t[1] for t in COUPES[code]['devant'])
    def plaque(x, y, l, h): k = h-1; d.polygon([(x-l+k, y-h), (x+l-k, y-h), (x+l, y-h+k), (x+l, y+h-k), (x+l-k, y+h), (x-l+k, y+h), (x-l, y+h-k), (x-l, y-h+k)], fill=(0, 0, 0, 120))
    plaque(X0, SOL, 15 if seule else round(l0-(l0-15)*k), 5 if seule else round(h0-2*k))
    if angle and not seule: plaque(round(X0+sens*(haut*.82)*k), round(SOL+3*k-(6 if angle > 75 else 0)), round(l0+(haut*.42-l0)*k), round(h0+6*k))
    im.alpha_composite(o)
def souche(im, code, sens=1):
    """les racines et le bas du tronc sont ceux de l'arbre : rien ne bouge quand il tombe"""
    A.bois(im, [A.bas(c, X0) for c in scie(COUPES[code]['tronc'])[0]], ECORCE, 5, 5); mx, mw = milieu(code); d = ImageDraw.Draw(im); x, y = X0+mx, SOL-COUPE; l = round(mw+.6)
    d.ellipse((x-l-1, y-4, x+l+1, y+3), fill=N); d.ellipse((x-l, y-3, x+l, y+2), fill=COEUR[2]); d.arc((x-l+2, y-2, x+l-2, y+1), 0, 360, fill=COEUR[1]); d.point((x, y), fill=COEUR[0]); d.line((x+l-3, y-2, x+l-1, y-1), fill=COEUR[3])
    for i in range(3): d.point((x+sens*(l-1), y-3-i), fill=COEUR[2] if i < 2 else N)      # les éclats du côté où il est tombé
@functools.lru_cache(None)      # une image par position : les arrêts ne se redessinent pas
@grand
def image(code, sens=1, angle=0., retard=0., pose=0., feuilles=True, entaille=0, secoue=0, debout=True, buches=0):
    """une image : l'arbre debout (entaillé, secoué), penché, couché, nu, en bûches, ou la souche seule"""
    im = Image.new('RGBA', (LARGE, HAUT)); e = COUPES[code]; ombre(im, code, sens, angle, not debout)
    if not debout or angle: souche(im, code, sens)
    if debout:
        def pts(l, r): return [[tourne(q, code, sens, angle, retard*r, pose)+tuple(q[2:]) for q in c] for c in l]
        def touffes(l): return A.bas([(x+secoue*(h/70), h)+tuple(q) for (x, h, *q) in ((*tourne(t, code, sens, angle, retard*1.7, pose), *t[2:]) for t in l)], X0)
        fond, dev = touffes(e['fond']), touffes(e['devant'])
        if feuilles and fond: A.garnit(im, A.feuillage(im, fond, [VERT[0], VERT[0], VERT[1], VERT[1]], 'ronde', 3), VERT)
        bois_ = pts(e['tronc'] if not angle else scie(e['tronc'])[1], 1); t = A.bois(im, [A.bas(c, X0) for c in bois_], ECORCE, e.get('fentes', 9) if not angle else 0, 5)
        if angle:      # la coupe claire au bout du tronc
            px = im.load(); mx, mw = milieu(code); a = math.radians(angle)
            for j in range(-round(mw), round(mw)+1): x, h = tourne((mx+j, COUPE+.4), code, sens, angle, 0, pose); q = (round(X0+x), round(SOL-h)); px[q] = COEUR[2] if abs(j) < mw-1 else COEUR[1]
        if entaille:
            px = im.load(); mx, mw = milieu(code); b = round(X0+mx-sens*mw)
            for k in range(entaille):
                for j in range(-(entaille-k)//2, (entaille-k)//2+1): px[b+sens*k, SOL-COUPE+j] = COEUR[2] if j > -(entaille-k)//2 else COEUR[0]
        if feuilles: A.feuillage(im, dev, VERT, 'ronde', 11, sur=t)
    for i in range(buches): buche(im, X0+sens*(26+(i % 3 if i < 3 else i-2.5)*13), SOL+4-(7 if i > 2 else 0))
    return im
def buche(im, x, y):
    """une bûche de l'arbre : couchée, le bout clair vers la droite"""
    d = ImageDraw.Draw(im); x, y = round(x), round(y); d.rectangle((x-7, y-4, x+5, y+3), fill=N); d.rectangle((x-6, y-3, x+4, y+2), fill=ECORCE[2]); d.line((x-6, y-3, x+4, y-3), fill=ECORCE[3]); d.line((x-6, y+2, x+4, y+2), fill=ECORCE[0]); d.line((x-6, y+1, x+4, y+1), fill=ECORCE[1])
    d.ellipse((x+2, y-4, x+8, y+3), fill=N); d.ellipse((x+3, y-3, x+7, y+2), fill=COEUR[2]); d.point((x+5, y), fill=COEUR[0]); d.point((x+6, y-2), fill=COEUR[3])

# l'horloge de la chute, 50 ms par image : trois coups, un craquement, la chute qui accélère, un rebond, puis les feuilles s'envolent et il reste les bûches et la souche
COUPS = {8: 3, 18: 5, 28: 7}; TOMBE = [.8, 1.4, 1.2, 2, 3, 4.4, 6.4, 9, 12.6, 17.4, 24, 32, 42, 55, 70, 86, 82, 81, 83, 86]; DEBUT = 34; SOL_ = DEBUT+15; NU = DEBUT+38; FIN = NU+22; TOTAL = FIN+14
def etape(code, sens, i):
    if i < DEBUT:
        n = max([v for k, v in COUPS.items() if i >= k], default=0); k = next((i-c for c in COUPS if 0 <= i-c < 5), None); im = image(code, sens, entaille=n, secoue=0 if k is None else sens*(2, -1.4, 1, -.6, 0)[k])
    elif i < NU:
        k = min(i-DEBUT, len(TOMBE)-1); v = TOMBE[k]-TOMBE[max(0, k-1)]; im = image(code, sens, TOMBE[k], min(16, max(-5, v*1.1)) if i-DEBUT < len(TOMBE) else 0, min(1, max(0, (TOMBE[k]-55)/31)))
    else: im = image(code, sens, debout=False, buches=5 if i < FIN else 0)
    return volent(im.copy(), code, sens, i)
def volent(im, code, sens, i):
    """les feuilles qui se détachent à chaque coup, à l'impact, puis quand la couronne s'en va ; un peu de poussière là où elle touche"""
    d = ImageDraw.Draw(im); r = random.Random(code)
    for t0, n, couche in [(c, 4, 0) for c in COUPS]+[(SOL_, 26, 1), (NU, 60, 1)]:
        for _ in range(n):
            a, vx, vy, c, h = r.uniform(-1, 1), r.uniform(-1.4, 1.4), r.uniform(.6, 2.6), r.choice(VERT[1:]), r.uniform(-1, 1); t = i-t0
            if not 0 <= t < 16: continue
            x, y0 = (X0+a*30, SOL-52+h*6) if not couche else (X0+sens*70+a*36, SOL-10+h*18); y = y0-(vy*t-.16*t*t if couche else -1.5*t)
            if y < SOL+22-h*6: x += vx*t*.8+math.sin(t*.8+a*6); d.rectangle((x, y, x+1, y+(t//2 % 2)), fill=c)
    t = i-SOL_
    if 0 <= t < 10:      # la poussière : derrière l'arbre, autour de l'endroit où la couronne touche ; elle s'écarte et se défait
        p = Image.new('RGBA', im.size); d = ImageDraw.Draw(p)
        for k in range(14):
            a = math.pi*2*k/14+r.uniform(-.2, .2); l = r.uniform(4, 7.5)*(1-t/10); x, y = X0+sens*70+math.cos(a)*(34+t*2.6), SOL+4+math.sin(a)*(13+t*.8)-t*.8; d.ellipse((x-l, y-l*.75, x+l, y+l*.75), fill=hx(r.choice(('9cac74', '88a060', 'b4bc8c')), 200-t*14))
        p.alpha_composite(im); im = p
    return im

PLAN = (('1D', -1, 134, 0), ('1A', 1, 232, 12), ('1E', 1, 396, 24))      # (l'arbre, le côté où il tombe, son pied, son retard)
def film():
    """le bûcheron ne bouge pas encore : son geste vient après"""
    l = 520; fond = A.herbe(l, HAUT); lui = {s: outils.tient('bûcheron', 'plaines', 'hache', 'E' if s > 0 else 'O') for s in (1, -1)}; F = []
    for i in range(TOTAL+24):
        im = fond.copy()
        for c, s, x, dec in PLAN:
            a = etape(c, s, max(0, min(TOTAL-1, i-dec))); im.alpha_composite(a, (max(0, x-X0), 0), (max(0, X0-x), 0, min(LARGE, l-x+X0), HAUT)); ux = x-s*22; im.alpha_composite(A.ombre(), (ux-9, SOL-2)); im.alpha_composite(lui[s], (ux-42, SOL-52))
        F.append(im.resize((l*2, HAUT*2), 0))
    return F
def cycle():
    """les trois chênes : debout, tombés, la souche, le jeune (1C) qui repousse au même endroit"""
    K = 3; cols = (60, 142, 312, 410); im = A.herbe(470, 146*3); textes = []
    for j, (c, s) in enumerate((('1A', 1), ('1D', 1), ('1E', 1))):
        y = j*146
        for x, a, n in ((cols[0], image(c), f'{c}. debout'), (cols[1], etape(c, 1, NU-1), None), (cols[2], etape(c, 1, TOTAL-1), 'la souche')): im.alpha_composite(a, (max(0, x-X0), max(0, y)), (max(0, X0-x), 0, min(LARGE, 470-x+X0), 146)); n and textes.append((x, y+SOL+9, n, 18))
        textes.append((cols[1]+55, y+SOL+9, 'tombé', 18)); A.coller(im, A.quel('1C'), cols[3], y+SOL); textes.append((cols[3], y+SOL+9, 'le jeune (1C)', 18))
    im = im.resize((im.width*K, im.height*K), 0); A.ecrit(im, textes, K); im.convert('RGB').save(os.path.join(A.D, 'arbres-chenes.png'))
if __name__ == '__main__':
    F = film(); outils.gif('chute.gif', F, 50); outils.gif('chute-lente.gif', F[DEBUT-8:NU+30], 150); cycle()
