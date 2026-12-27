"""La souche et la chute des trois chênes qu'on coupe (1A, 1D, 1E). L'arbre est une donnée : à chaque image on tourne ses POINTS autour de l'entaille,
puis on le redessine ; aucun pixel n'est tourné, et la lumière vient toujours d'en haut à droite, qu'il tombe à gauche ou à droite.
`python3 scripts/dessin/chute.py` → art/gestes/chute.gif (et -lente), arbres-chenes.png"""
import sys; sys.dont_write_bytecode = True
import functools, math, os, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import art_
from PIL import Image, ImageDraw
import arbres as A, bucheron as B, outils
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
def defaites(code): l = COUPES[code]['devant']; return sorted(range(len(l)), key=lambda k: -l[k][1])      # la couronne se défait de la cime vers le tronc
def milieu(code): c = scie(COUPES[code]['tronc'])[1][0][0]; return c[0], c[2]
def tourne(q, code, sens, angle, retard, pose):
    """un point (x, h) de l'arbre debout → le même quand l'arbre penche. retard : le haut et les feuilles traînent derrière le tronc ; pose (0 à 1) : couché, il s'écrase un peu et glisse de la souche"""
    mx, mw = milieu(code); px = mx+sens*mw*.8; x, h = q[0]-px, q[1]-COUPE; a = math.radians(max(0, angle-retard*max(0, h)/80)); c, s = math.cos(a), math.sin(a)
    X, Y = x*c+sens*h*s, -sens*x*s+h*c; axe = h*c
    if pose and Y < axe: Y = axe+(Y-axe)*(1-.45*pose)
    return px+X+sens*7*pose, COUPE+Y-10*pose+min(7, max(0, h)*.08)*pose
def ombre(im, code, sens, angle, seule, garnie=1.):
    """debout, l'ombre de l'arbre ; en tombant, celle de la couronne se détache du pied et s'étale"""
    l0, h0, _ = COUPES[code].get('ombre', (26, 7, 0)); k = math.sin(math.radians(angle)); o = Image.new('RGBA', im.size); d = ImageDraw.Draw(o); haut = max(t[1] for t in COUPES[code]['devant'])
    def plaque(x, y, l, h): k = h-1; d.polygon([(x-l+k, y-h), (x+l-k, y-h), (x+l, y-h+k), (x+l, y+h-k), (x+l-k, y+h), (x-l+k, y+h), (x-l, y+h-k), (x-l, y-h+k)], fill=(0, 0, 0, 120))
    plaque(X0, SOL, 15 if seule else round(l0-(l0-15)*k), 5 if seule else round(h0-2*k))
    if angle and not seule: plaque(round(X0+sens*(haut*.82)*k), round(SOL+3*k-(6 if angle > 75 else 0)), round((l0+(haut*.42-l0)*k)*garnie), max(4, round((h0+6*k)*garnie)))
    im.alpha_composite(o)
def souche(im, code):
    """les racines et le bas du tronc sont ceux de l'arbre : rien ne bouge quand il tombe ; le dessus est aussi large que le tronc, cerné de noir, avec ses cernes"""
    b = Image.new('RGBA', im.size); t = A.bois(b, [A.bas(c, X0) for c in scie(COUPES[code]['tronc'])[0]], ECORCE, 5, 5); y = SOL-COUPE; b.paste((0, 0, 0, 0), (0, 0, LARGE, y)); im.alpha_composite(b); px = im.load()
    rang = [x for x, h in t if h == y+1]; x0, x1 = min(rang), max(rang); cx, l = (x0+x1)/2, (x1-x0)/2; dans = lambda x, h, a, b: ((x-cx)/a)**2+((h-y)/b)**2 <= 1; face = {(x, h) for x in range(x0, x1+1) for h in range(y-3, y+4) if dans(x, h, l+.3, 3.4)}
    for q in face:
        for v in A.voisins(q):
            if v not in face and v[1] <= y+1: px[v] = N
    for x, h in face:
        bord = dans(x, h, l*.68, 2.3) and not dans(x, h, l*.42, 1.3); px[x, h] = COEUR[1] if bord else COEUR[3] if x > cx+l*.3 and h < y+1 else COEUR[2]
    px[round(cx), y] = COEUR[0]
    for x, h in face:      # sous le bord de la coupe, l'écorce est à l'ombre
        if (x, h+1) not in face and px[x, h+1] != N: px[x, h+1] = ECORCE[0]
@functools.lru_cache(None)      # une image par position : les arrêts ne se redessinent pas
@grand
def image(code, sens=1, angle=0., retard=0., pose=0., reste=99, entaille=0, secoue=0, debout=True, buches=0):
    """une image : l'arbre debout (entaillé, secoué), penché, couché (il lui reste tant de touffes), en bûches, ou la souche seule"""
    im = Image.new('RGBA', (LARGE, HAUT)); e = COUPES[code]; ombre(im, code, sens, angle, not debout, .45+.55*min(1, reste/len(e['devant'])))
    if not debout or angle: souche(im, code)
    if debout:
        def pts(l, r): return [[tourne(q, code, sens, angle, retard*r, pose)+tuple(q[2:]) for q in c] for c in l]
        def touffes(l): return A.bas([(x+secoue*(h/70), h)+tuple(q) for (x, h, *q) in ((*tourne(t, code, sens, angle, retard*1.7, pose), *t[2:]) for t in l)], X0)
        fond, dev = touffes(e['fond']), touffes(e['devant'])
        if reste > 0 and fond: A.garnit(im, A.feuillage(im, fond, [VERT[0], VERT[0], VERT[1], VERT[1]], 'ronde', 3), VERT)
        bois_ = pts(e['tronc'] if not angle else scie(e['tronc'])[1], 1); b = Image.new('RGBA', im.size); t = A.bois(b, [A.bas(c, X0) for c in bois_], ECORCE, e.get('fentes', 9) if not angle else 0, 5); px = b.load()
        if not angle: A.ecorce_nue(b, code, -sens, max(3, entaille))
        else:      # la coupe claire : les derniers pixels du tronc, collés au trait noir
            A.ecorce_nue(b, code, ou=lambda q: tourne(q, code, sens, angle, retard, pose), dans=set(t)); tr = set(t); mx, mw = milieu(code)
            (x0, h0), (x1, h1) = (tourne((mx, COUPE+d), code, sens, angle, 0, pose) for d in (0, 6)); L = math.hypot(x1-x0, h1-h0); ux, uy = (x0-x1)/L, (h1-h0)/L
            bout = {q for q in tr if (q[0]-X0-x0)*ux+(q[1]-SOL+h0)*uy > -1.8 and px[q] != N and (round(q[0]+ux), round(q[1]+uy)) not in tr}
            for q in bout:
                if any(v in bout for v in A.voisins(q)) or angle < 80: px[q] = COEUR[3]
        im.alpha_composite(b)
        if reste > 0: A.feuillage(im, dev, VERT, 'ronde', 11, sur=t, sans=defaites(code)[:max(0, len(dev)-reste)])
    for i in range(buches): buche(im, X0+sens*(26+(i % 3 if i < 3 else i-2.5)*13), SOL+4-(7 if i > 2 else 0))
    return im
def buche(im, x, y):
    """une bûche de l'arbre : couchée, le bout clair vers la droite"""
    d = ImageDraw.Draw(im); x, y = round(x), round(y); d.rectangle((x-7, y-4, x+5, y+3), fill=N); d.rectangle((x-6, y-3, x+4, y+2), fill=ECORCE[2]); d.line((x-6, y-3, x+4, y-3), fill=ECORCE[3]); d.line((x-6, y+2, x+4, y+2), fill=ECORCE[0]); d.line((x-6, y+1, x+4, y+1), fill=ECORCE[1])
    d.ellipse((x+2, y-4, x+8, y+3), fill=N); d.ellipse((x+3, y-3, x+7, y+2), fill=COEUR[2]); d.point((x+5, y), fill=COEUR[0]); d.point((x+6, y-2), fill=COEUR[3])

# l'horloge de la chute, 50 ms par image : trois coups, un craquement, la chute qui accélère, un rebond, puis la couronne se défait touffe par touffe ; restent les bûches et la souche
COUPS = {5+B.IMPACT+len(B.COUP)*k: v for k, v in enumerate((4, 6, 8))}; TOMBE = [.8, 1.4, 1.2, 2, 3, 4.4, 6.4, 9, 12.6, 17.4, 24, 32, 42, 55, 70, 86, 82, 81, 83, 86]; DEBUT = max(COUPS)+6; SOL_ = DEBUT+15; NU = DEBUT+34; BUCHES = NU+22; FIN = BUCHES+22; TOTAL = FIN+12
def etape(code, sens, i):
    if i < DEBUT:
        n = max([v for k, v in COUPS.items() if i >= k], default=0); k = next((i-c for c in COUPS if 0 <= i-c < 5), None); im = image(code, sens, entaille=n, secoue=0 if k is None else sens*(2, -1.4, 1, -.6, 0)[k])
    elif i < NU:
        k = min(i-DEBUT, len(TOMBE)-1); v = TOMBE[k]-TOMBE[max(0, k-1)]; im = image(code, sens, TOMBE[k], min(16, max(-5, v*1.1)) if i-DEBUT < len(TOMBE) else 0, min(1, max(0, (TOMBE[k]-55)/31)))
    elif i < BUCHES: im = image(code, sens, 86, 0, 1, reste=max(0, len(COUPES[code]['devant'])-(i-NU)//2))
    else: im = image(code, sens, debout=False, buches=5 if i < FIN else 0)
    return volent(im.copy(), code, sens, i)
FEUILLE = [('..###..', '.#lll#.', '#lmmmd#', '.#####.'), ('...##.', '..#ll#', '.#lmd#', '#lmd#.', '#md#..', '.##...'), ('.##...', '#ll#..', '#mml#.', '.#mml#', '..#dm#', '...##.'), ('.####.', '#lmmd#', '.####.')]      # à plat, penchée à droite, à gauche, sur la tranche
TEINTES = [gam('0a7a22 34a02c 7cc848'), gam('00521a 0a7a22 34a02c'), gam('34a02c 74b838 b4dc5c')]
@functools.lru_cache(None)
def lachers(code, sens):
    """chaque feuille : (son départ, d'où, son élan, où elle se pose…)"""
    r = random.Random(code); L = []; touffes = [(tourne(t, code, sens, 86, 0, 1), t) for t in COUPES[code]['devant']]
    def f(t0, x, h, vx, saut, sol): L.append((t0+r.randint(0, 3), X0+x+r.uniform(-1, 1), SOL-h, vx, saut, SOL+sol, r.uniform(0, 6.28), r.randint(0, 2)))
    for c in COUPS:
        for _ in range(2): t = r.choice(COUPES[code]['devant']); f(c, t[0]+r.uniform(-.6, .6)*t[2], t[1]-t[3], 0, 0, r.uniform(-4, 12))
    for (x, h), t in touffes:      # l'impact : elles sautent, s'écartent, puis redescendent
        for _ in range(2): f(SOL_, x+r.uniform(-1, 1)*t[2], h+r.uniform(-.5, 1)*t[3], r.uniform(-2.4, 2.4), r.uniform(8, 26), r.uniform(-6, 20))
    for k, ((x, h), t) in enumerate(touffes[n] for n in defaites(code)):      # puis chaque touffe se défait
        for _ in range(4): f(NU+2*k, x+r.uniform(-.8, .8)*t[2], h+r.uniform(-.8, .8)*t[3], r.uniform(-.9, .9), r.uniform(0, 7), r.uniform(-6, 20))
    return L
def volent(im, code, sens, i):
    """les feuilles : elles se balancent en tombant et se penchent du côté où elles glissent, se posent, puis s'effacent ; un peu de poussière là où la couronne touche"""
    d = ImageDraw.Draw(im); r = random.Random(code)
    for t0, x0, y0, vx, saut, sol, ph, teinte in sorted(lachers(code, sens), key=lambda f: f[5]):
        t = i-t0
        if t < 0: continue
        def ou(t): return x0+vx*7*(1-math.exp(-t/6))+5*math.sin(ph+t*.32)-5*math.sin(ph), y0-saut*(1-math.exp(-t/2.5))+1.5*max(0, t-2)+.6*math.cos(2*(ph+t*.32))
        pose = max(3, (sol-y0+saut)/1.5+2); v = math.cos(ph+min(t, pose)*.32)
        if t > pose+16: continue
        x, y = ou(min(t, pose)); k = 0 if t >= pose else 1 if v > .55 else 2 if v < -.55 else 3 if abs(v) < .15 else 0; c = dict(zip('dml', TEINTES[teinte])); f = FEUILLE[k]
        px = im.load(); a = 255 if t < pose+11 else 130
        for j, l in enumerate(f):
            for n, q in enumerate(l):
                X, Y = round(x)-3+n, round(y)-2+j
                if q != '.' and 0 <= X < LARGE and 0 <= Y < HAUT and (a == 255 or px[X, Y][3] == 0): px[X, Y] = (N if q == '#' else c[q])[:3]+(a,)
    t = i-SOL_
    if 0 <= t < 10:      # la poussière : derrière l'arbre, autour de l'endroit où la couronne touche ; elle s'écarte et se défait
        p = Image.new('RGBA', im.size); d = ImageDraw.Draw(p)
        for k in range(14):
            a = math.pi*2*k/14+r.uniform(-.2, .2); l = r.uniform(4, 7.5)*(1-t/10); x, y = X0+sens*70+math.cos(a)*(34+t*2.6), SOL+4+math.sin(a)*(13+t*.8)-t*.8; d.ellipse((x-l, y-l*.75, x+l, y+l*.75), fill=hx(r.choice(('9cac74', '88a060', 'b4bc8c')), 200-t*14))
        p.alpha_composite(im); im = p
    return im

PLAN = (('1D', -1, 134, 0), ('1A', 1, 232, 12), ('1E', 1, 396, 24))      # (l'arbre, le côté où il tombe, son pied, son retard)
def lui(i):
    """ce que fait le bûcheron à l'instant i : trois coups, puis il dégage sa hache et regarde l'arbre tomber"""
    if i < 5: return 'prêt'
    k = i-5; return B.COUP[k % len(B.COUP)] if k < 3*len(B.COUP) else 'sort' if k < 3*len(B.COUP)+3 else 'prêt'
def film():
    """le coup de hache, puis la chute"""
    l = 520; fond = A.herbe(l, HAUT); F = []
    for i in range(TOTAL+24):
        im = fond.copy()
        for c, s, x, dec in PLAN:
            t = max(0, min(TOTAL-1, i-dec)); a = etape(c, s, t); im.alpha_composite(a, (max(0, x-X0), 0), (max(0, X0-x), 0, min(LARGE, l-x+X0), HAUT)); ux = x+B.place(c, s); im.alpha_composite(A.ombre(), (ux-9, SOL-1)); im.alpha_composite(B.pose(lui(t), s), (ux-B.X0, SOL+1-B.SOL))
            for k in COUPS: B.copeaux(im, ux+s*(B.portee()-4), SOL-14, s, t-k, k)
        F.append(im.resize((l*2, HAUT*2), 0))
    return F
def cycle():
    """les trois chênes : debout, tombés, la souche, le jeune (1C) qui repousse au même endroit"""
    K = 3; cols = (60, 142, 312, 410); im = A.herbe(470, 146*3); textes = []
    for j, (c, s) in enumerate((('1A', 1), ('1D', 1), ('1E', 1))):
        y = j*146
        for x, a, n in ((cols[0], image(c), f'{c}. debout'), (cols[1], etape(c, 1, NU-1), None), (cols[2], etape(c, 1, TOTAL-1), 'la souche')): im.alpha_composite(a, (max(0, x-X0), max(0, y)), (max(0, X0-x), 0, min(LARGE, 470-x+X0), 146)); n and textes.append((x, y+SOL+9, n, 18))
        textes.append((cols[1]+55, y+SOL+9, 'tombé', 18)); A.coller(im, A.quel('1C'), cols[3], y+SOL); textes.append((cols[3], y+SOL+9, 'le jeune (1C)', 18))
    im = im.resize((im.width*K, im.height*K), 0); A.ecrit(im, textes, K); im.convert('RGB').save(art_('arbres-chenes.png'))
if __name__ == '__main__':
    F = film(); outils.gif('chute.gif', F, 50); outils.gif('chute-lente.gif', F[5+len(B.COUP)*2:BUCHES+30], 150); cycle()
