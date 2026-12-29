"""La bande-annonce (R, 29/12 : « un genre de gif pour donner envie de jouer au jeu », « montre pas tout, choisis un lieu stylé ou deux ») : la nuit, quelqu'un vole la poule d'or en haut du trésor ; sur l'esplanade du trône, tout le monde lui court après ; elle s'arrête, ses plumes de feu s'ouvrent, le titre tombe. La poule est l'oiseau de feu de `poule_anime.py`.
python3 bande_annonce.py -> art/poule-d-or/bande-annonce.gif et .mp4 ; python3 bande_annonce.py vue <png> <t,t,…>"""
import sys; sys.dont_write_bytecode = True
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); _v = sys.argv[:]; sys.argv = ['x']
import functools, math, random, subprocess, tempfile
from multiprocessing import Pool
from vivre import *
import lettres as LE, titre as TI, poule_anime as PA, nuit as NU, sols as SO, vie as V
W, H, M_ = 640, 360, 70      # l'écran, et la marge où l'on entre et d'où l'on sort
ICI = os.path.dirname(os.path.abspath(__file__)); OU = os.path.join(ICI, '..', '..', 'art', 'poule-d-or'); CACHE = os.path.join(tempfile.gettempdir(), 'bande-annonce')
VOLEUSE = Q('rosalie_ablette'); va = lambda t, a, b: min(1., max(0., (t-a)/(b-a))); doux = lambda u: u*u*(3-2*u); sort = lambda u: 1-(1-u)**3
def rebond(u): return 1+2.2*(u-1)**3+1.2*(u-1)**2 if u < 1 else 1.
# ─── les deux lieux ───
def decor(nom):
    p = os.path.join(CACHE, nom+'.png')
    if not os.path.exists(p):
        os.makedirs(CACHE, exist_ok=True); import plan as PL, monde as MO
        if nom == 'trone': MO.lieu(48-M_/160, 11.44, 52+M_/160, 13.69).rend().convert('RGB').save(p)
        else:      # le grand trésor au bout de la cour du roi : la médaille du renard devant ses marches
            import maisons_du_roi as MR
            X, Y = 103.2, 62.6; q = PL.COEURS['la cour du roi']; PL.COEURS['la cour du roi'] = (*q[:4], [o for o in q[4] if o[0] not in ('ecurie', 'charrette', 'caisses', 'paille', 'abreuvoir', 'mat') and not (o[0] in ('arbre', 'reverbere', 'reverbere_g') and o[2] < 0)])      # ce que le trésor recouvre, et l'écurie, refusée
            c = MO.lieu(X-2-M_/160, 60.6, X+2+M_/160, 63.2).rend().convert('RGBA'); I = SO.pre(W+2*M_, 900); I.alpha_composite(c, (0, 480)); t, ox, oy = MR.tresor(3, poule=False); b = t.getbbox(); t = t.crop(b); I.alpha_composite(t, (0, 40), (602-W//2-M_, 0, min(t.width, 602+W//2+M_), t.height)); d = ImageDraw.Draw(I); x0, y0 = 602-(602-W//2-M_), 40
            for k, (w, h) in enumerate(((21, 29), (17, 24), (12, 17))): d.ellipse((W//2+M_-w, y0+216-h, W//2+M_+w, y0+216+h), fill=tuple(VITRE[k+1]))
            for q in (-7, 7): d.line((W//2+M_+q, y0+190, W//2+M_+q, y0+242), fill=tuple(FONCE[1]), width=2)
            d.line((W//2+M_-19, y0+216, W//2+M_+19, y0+216), fill=tuple(FONCE[1]), width=2); I.convert('RGB').save(p)
    return Image.open(p).convert('RGBA')
decor = functools.lru_cache(None)(decor)
def met(im, a, x, y):
    """poser une image, même à moitié dehors"""
    x, y = round(x), round(y)
    if -a.width < x < im.width and -a.height < y < im.height: im.alpha_composite(a, (max(0, x), max(0, y)), (max(0, -x), max(0, -y)))
# ─── les gens, la poule ───
def poule_(im, x, y, vue, anim, t, sol=True):
    x, y = round(x), round(y)
    if sol: PA.ombre(im, x, y, 9)
    met(im, Image.fromarray(PA.image('feu', vue, anim, t)), x-20, y-27)
def pas(u): return int(u/7) % 8
def court(im, x, y, qui, vue, u, porte=None, epee=False, t=0):
    if not 24 < x < im.width-24: return
    y = round(y); s = 1 if vue in ('E', 'NE', 'SE') else -1; pose_(im, x, y, qui, vue, pas(u))
    if porte:
        h = (0, 1, 1, 0)[t % 4]; poule_(im, x, y-28-h, vue, 'affoler', t, False)
        for q in (-9, 7): colle(im, round(x)+q, y-31-h, main(qui))
    elif epee: colle(im, round(x)+9*s, y-20, O.dessin('épée', 3, s, 22.5)); colle(im, round(x)+9*s, y-20, main(qui))
def alerte(im, x, y, t):
    """il a vu : un point d'exclamation qui saute au-dessus de sa tête"""
    h = round(6*math.sin(min(1, t/5)*math.pi)); g = mots('!', 2, (255, 214, 70)); met(im, g, x-g.width//2, y-56-h)
# ─── les mots ───
@functools.lru_cache(None)
def mots(t, k=2, c=(255, 244, 214), trait=True):
    x = 0; P = []
    for q in t: G, w = LE.glyphe(q); P += [(x+a, b) for a, b in G]; x += w+1
    m = np.zeros((14, x+1), bool)
    for a, b in P: m[b+3, a] = True
    m = np.pad(m, 1); m = TI.double(m) if k == 2 else m; m = np.pad(m, 2); a = np.zeros(m.shape+(4,), np.uint8)
    if trait: a[TI.gonfle(m, 2 if k == 2 else 1)] = N
    a[m] = c+(255,); return Image.fromarray(a)
OR5, ACIER = gam('7a2c08 d8741c f4a830 ffd050 fff4b8'), gam('4a5470 8c98b0 c4ccd8 e4e8ec ffffff')
@functools.lru_cache(None)
def logo():
    a, _, _ = TI.grosses('GRAND THEFT', ACIER, 6, 6, 5, 3); b, X, k = TI.grosses('POULE', OR5, 12, 10, 9, 3); return a, b, X+[b.width], k
# ─── les plumes de feu ───
FEU = [tuple(int(c[i:i+2], 16) for i in (0, 2, 4)) for c in ('5a1208', '9c2408', 'd84a10', 'f48420', 'fcb838', 'ffe070', 'fff8c8')]
def plume(d, x, y, an, long, courbe, larg, t, fond=0):
    """une plume : une tige nue au départ, puis des barbes couchées vers le bout, un œil d'or ; rouge sombre près de la poule, l'or au bout. Elle s'arque, retombe, et ondule comme une flamme"""
    if long < 10: return
    n = max(12, round(long/4.4)); P = []; a = an; px, py = x, y
    for i in range(n+1): P.append((px, py, a)); u = i/n; a += (courbe*(.35+2.6*u**2)+math.sin(t*.13+u*3.4+an*3)*.16)/n; px += math.cos(a)*long/n; py -= math.sin(a)*long/n
    w = lambda u: 0 if u < .16 else larg*math.sin(min(1, (u-.16)/.6)*math.pi/2)**.8*(1 if u < .84 else 1-.35*(u-.84)/.16); B = []
    for i in range(n+1):
        u = i/n; l = w(u); X, Y, a = P[i]
        if l < 1.2: continue
        for s in (1, -1):
            b = a+s*(.95-.5*u); L = l*(1.05 if (i*2+(s > 0)) % 5 else .72); c = .3+4.6*u**1.25+(.7 if i % 3 == 0 else 0)+(.55 if s*courbe <= 0 else -.35)-fond; B.append((X, Y, X+math.cos(b)*L*1.25, Y-math.sin(b)*L*1.25, FEU[max(0, min(5, round(c)))]))
    for e, q in ((9, 1), (0, 0)):
        for X, Y, X1, Y1, c in B: d.line((X, Y, X1, Y1), fill=(0, 0, 0, 255) if q else c+(255,), width=8 if q else 4); q and d.ellipse((X1-3, Y1-3, X1+3, Y1+3), fill=(0, 0, 0, 255))
        for k in range(n):
            u = k/n; v = max(1, round(3-1.6*u)); d.line((P[k][0], P[k][1], P[k+1][0], P[k+1][1]), fill=(0, 0, 0, 255) if q else FEU[max(0, min(6, round(1.4+4.8*u)-fond))]+(255,), width=v+5 if q else v)
    if fond: return
    X, Y, a = P[round(n*.9)]; r = larg*.66
    for e, c, o in ((r+1.8, (0, 0, 0), 0), (r, FEU[5], 0), (r*.72, FEU[1], 0), (r*.42, FEU[4], .4)): d.ellipse((X-e+o, Y-e-o, X+e+o, Y+e-o), fill=c+(255,))
def roue(im, x, y, t):
    """la grande roue : un rang court et sombre derrière, un rang long devant ; du bas vers le haut, chacune passe devant sa voisine"""
    d = ImageDraw.Draw(im)
    for i, (a, l) in enumerate(((77, 226), (59, 236), (42, 226), (25, 206), (8, 190))):
        for s in (1, -1): plume(d, x, y, math.radians(90+s*a), l*rebond(va(t, i*1.2, 13+i*1.2)), s*.7, 10, t+i*7+s, 1)
    for i, (a, l) in enumerate(((84, 300), (67, 312), (50, 296), (33, 268), (16, 246), (0, 236))):
        for s in ((1, -1) if a else (1,)): plume(d, x, y, math.radians(90+s*a), l*rebond(va(t, 2+i*1.4, 16+i*1.4)), s*(.95 if a > 40 else .6 if a else .1), 13, t+i*5+s*2)
def braises(im, x, y, t, n, g, large, haut):
    """des étincelles qui montent et s'éteignent"""
    px = im.load()
    for k in range(n):
        r = random.Random(g*997+k); v = r.randint(26, 46); q = (t+r.randint(0, v)) % v; u = q/v; a = x+r.uniform(-1, 1)*large+math.sin(t*.12+k)*5; b = y-u*haut*r.uniform(.6, 1.1); c = FEU[max(1, 6-int(u*6))]+(255,)
        for i, j in ((0, 0), (1, 0), (0, 1), (1, 1)) if u < .4 else ((0, 0), (1, 0)) if u < .7 else ((0, 0),):
            if 0 <= int(a)+i < im.width and 0 <= int(b)+j < im.height: px[int(a)+i, int(b)+j] = c
def bandes(im, k=1.):
    h = round(30*k); d = ImageDraw.Draw(im); h and (d.rectangle((0, 0, W, h-1), fill=N), d.rectangle((0, H-h, W, H), fill=N))
def sous_titre(im, t, u, k=1.):
    if u <= 0: return
    c = (255, 244, 214); g = mots(t, 2, tuple(int(v*min(1, u)) for v in c), False); im.alpha_composite(g, ((W-g.width)//2, H-31))
# ─── 1. le vol ───
VOL = 106; SOL = 40+690      # le pied des marches dans l'image
def vol(t):
    im = decor('tresor').copy(); oy = 40; cy = round(SOL-272-doux(va(t, 6, 34))*262); X = lambda x: x-602+W//2+M_; Y = lambda y: y+oy; hx, hy = X(612), Y(412); L = []; feux = [(X(q), Y(610), 105) for q in (506, 700)]+[(X(602), Y(225), 96, .66)]+[(X(a), Y(b), 74, .66) for a, b in ((382, 92), (822, 92), (376, 338), (828, 338))]
    for q, v in ((500, 'S'), (704, 'S')): L.append((Y(692), lambda q=q, v=v: (pose_(im, X(q), Y(692), Q('tanguy_recif')[:0]+('garde', 'plaines', 'josse_sillon' if q < 600 else 'thomas_javelle'), v))))
    pris = 80; tt = max(0, min(19, (t-24)//2)); g = ('garde', 'plaines', 'raoul_gerbier')
    if t < pris:
        if t < 66: L.append((hy, lambda: poule_(im, hx, hy, 'E', 'pondre', tt)))
        else: L.append((hy, lambda: poule_(im, hx+(t % 2), hy, 'E', 'affoler', t)))
    if t >= 66:
        def oeuf(): o = Image.fromarray(PA.image('feu', 'E', 'pondre', 19)).crop((5, 21, 12, 30)); im.alpha_composite(o, (round(hx)-15, round(hy)-6))
        L.append((hy-1, oeuf))
    gx = X(520)+max(0, t-94)*5; L.append((Y(398), lambda: (pose_(im, gx, Y(398), g, 'O' if t < 84 else 'E', pas((t-94)*5) if t > 94 else None))))
    if t >= 46:
        x0, x1, x2 = X(700), X(684), hx+17; y1 = Y(414)
        if t < 57: u = va(t, 46, 57); x, y = x0+(x1-x0)*u, Y(520)+(y1-Y(520))*u; f = lambda: met(im, corps(VOLEUSE, 'NO', 4), x-15, y-math.sin(u*math.pi)*46-36)
        elif t < 62: f = lambda: V.accroupi(im, x1, y1, VOLEUSE, 'O', b=5)
        elif t < 76: u = va(t, 62, 76); x = x1+(x2-x1)*u; f = lambda: court(im, x, y1, VOLEUSE, 'O', (x1-x))
        elif t < pris+3: f = lambda: V.accroupi(im, x2, y1, VOLEUSE, 'O', b=4)
        elif t < 94: u = va(t, pris+3, 94); x = x2+(X(716)-x2)*u; f = lambda: court(im, x, y1, VOLEUSE, 'E', x-x2, True, t=t)
        else:
            u = va(t, 94, 108); x = X(716)+u*84; y = y1-math.sin(min(1, u*1.25)*math.pi)*40+u*u*150
            def f():
                met(im, corps(VOLEUSE, 'E', 2), x-16, y-36); poule_(im, x, y-28, 'E', 'affoler', t, False)
                for q in (-9, 7): colle(im, round(x)+q, round(y)-31, main(VOLEUSE))
        L.append((900 if t < 57 or t >= 94 else y1+1, f))
    [f() for _, f in sorted(L, key=lambda q: q[0])]
    for a, b, e, g_ in ((hx, hy, pris-2, 3), (hx, hy-6, pris+1, 7), (X(690), y1 if t >= 46 else 0, 92, 5)): V.plumes(im, round(a), round(b)-10, t-e, g_) if t >= e else None
    px, py = (hx, hy) if t < pris+3 else (x, y1-30 if t < 94 else y-30); feux.append((px, py, 84+3*math.sin(t*.4)))
    im = im.crop((0, cy, im.width, cy+H)); im = NU.nuit(im, [(a, b-cy, *q) for a, b, *q in feux], 1.).convert('RGBA'); 84 <= t < 100 and alerte(im, gx, Y(398)-cy, t-84); return im.crop((M_, 0, M_+W, H))
# ─── 2. tout le monde la veut ───
FUITE_, STOP, BOUM = 58, 106, 142; CX, CY = W//2+M_, 262
FOULE = [(VOLEUSE, 24, 150), (('garde', 'plaines', 'josse_sillon'), -4, 178), (('garde', 'plaines', 'thomas_javelle'), 200, 172), (('garde', 'plaines', 'raoul_gerbier'), 158, 150), (Q('aldric_plainval'), 176, 214), (Q('perrine_troquet'), 47, 176), (Q('soazig_rivage'), 133, 176), (Q('guillemette_sillon'), 8, 232), (Q('ermeline_colporte'), 188, 246), (Q('morwenna_rouille'), -14, 236)]
def regard(dx, dy): return ('E', 'NE', 'N', 'NO', 'O', 'SO', 'S', 'SE')[round(math.degrees(math.atan2(-dy, dx))/45) % 8]
def esplanade(t):
    """t : depuis le début de la poursuite ; après BOUM, le même lieu sous le titre"""
    im = decor('trone').copy(); L = []; feux = [(M_+58, 338, 96+4*math.sin(t*.5)), (M_+582, 338, 96+4*math.sin(t*.43+2))]
    x = M_+120+t*8.4
    if x < im.width: L.append((300, lambda: court(im, x, 300, VOLEUSE, 'E', x, True, t=t))); feux.append((x, 270, 84))
    for i in range(3): q = x-86-i*40-(i == 2)*10; q < im.width and L.append((296+i*7, lambda q=q, i=i: court(im, q, 296+i*7, FOULE[1+i][0], 'E', q+i*17, epee=True)))
    if t >= FUITE_:      # après BOUM, `final` la dessine, devant ses plumes
        u = va(t, FUITE_, STOP); hx = im.width+20-(im.width+20-CX)*u; v, an, k = ('O', 'affoler', t) if u < 1 else (('SO', 'SE', 'S')[min(2, (t-STOP)//9)], 'picorer', 0) if t < BOUM else ('S', 'picorer', 10); t < BOUM and L.append((CY, lambda: poule_(im, hx, CY, v, an, k)))
        r = 84+3*math.sin(t*.4)+(330*sort(va(t, BOUM, BOUM+12)) if t >= BOUM else 0); feux.append((hx, CY-12, r))
        for i, (qui, an_, ray) in enumerate(FOULE):
            a = math.radians(an_); sx, sy = CX+math.cos(a)*ray, CY+math.sin(a)*ray*.42; t0 = FUITE_+10+i*4; d = im.width+24-sx; tv = d/9.2; q = va(t, t0, t0+tv); X = im.width+24-d*q; Y = round(sy)
            if t < t0: continue
            if q < 1: L.append((Y, lambda X=X, Y=Y, qui=qui, i=i: court(im, X, Y, qui, 'O', X+i*13, epee=0 < i < 4)))
            else:
                w = regard(CX-sx, CY-sy); z = va(t, BOUM+1, BOUM+9); X = sx+(8*z)*(1 if sx > CX else -1); h = round(math.sin(z*math.pi)*9)
                L.append((Y, lambda X=X, Y=Y, qui=qui, w=w, h=h, i=i: V_saute(im, X, Y, qui, w, h, 0 < i < 4)))
    [f() for _, f in sorted(L, key=lambda q: q[0])]
    for e in range(4, 80, 15):
        if t >= e: V.plumes(im, round(M_+120+e*8.4), 272, t-e, e)
    for e in range(FUITE_+6, STOP, 14):
        if t >= e: V.plumes(im, round(im.width+20-(im.width+20-CX)*va(e, FUITE_, STOP)), 250, t-e, e)
    im = NU.nuit(im, feux, 1., sombre=np.array((.35, .41, .6))).convert('RGBA'); [braises(im, a, 330, t, 7, g, 9, 60) for a, g in ((M_+58, 1), (M_+582, 2))]; return im.crop((M_, 0, M_+W, H))
@functools.lru_cache(None)
def arme_(qui, vue): return O.tient(qui[0], qui[1], 'épée', vue, niv=3, qui=qui[2])
def V_saute(im, x, y, qui, vue, h, epee=False):
    """debout, tourné vers elle ; h : le petit saut en arrière quand ses plumes s'ouvrent"""
    V.ombre(im, x, y); met(im, arme_(tuple(qui), vue) if epee else V.entier(tuple(qui), vue), x-(15 if vue == 'O' else 16)-O.DX, y-h-36-O.DY)
# ─── 3. le titre ───
FIN = 122; SLOGAN = ('Une poule pour les unir,', 'et dans l’or les noyer...')      # le slogan est de R (29/12)
def final(t):
    im = esplanade(BOUM+t); u = sort(va(t, 2, 16)); a = np.array(im).astype(float); yy = np.arange(H)[:, None, None]; k = np.clip((250-yy)/60, 0, 1)*u*.5; a[..., :3] = a[..., :3]*(1-k)+np.array((14, 8, 30))*k; im = Image.fromarray(a.astype(np.uint8))
    bas = im.crop((0, 0, W, H)); c = Image.new('RGBA', (W, H)); roue(c, W//2, CY-14, t); v = va(t, 12, 24)
    if v: a = np.array(c); yy, xx = np.mgrid[0:H, 0:W]; e = np.hypot((xx-W/2)/232, (yy-100)/112); f = np.where(e < .86, .46, np.where(e < 1, .7, 1.)); a[..., :3] = a[..., :3]*(1-v*(1-f))[..., None]; c = Image.fromarray(a)      # derrière le titre, les plumes s'éteignent à moitié : on lit le nom d'abord
    im.alpha_composite(c)
    PA.ombre(im, W//2, CY+11, 9); p = Image.fromarray(PA.image('feu', 'S', 'picorer', 10)); im.alpha_composite(p, (W//2-20, CY-27+round(11*va(t, 0, 6)))); braises(im, W//2, CY+10, t, 46, 9, 290, 250)
    A_, B, X, kb = logo(); sec = 0; y = 24
    if t >= 12: q = va(t, 12, 20); z = -70+(y+70)*q*q if q < 1 else y-round(5*abs(math.sin((t-20)*.6))*max(0, 1-(t-20)/8)); met(im, A_, (W-A_.width)//2, z); sec = 2 if t in (20, 21) else 0
    x0 = (W-B.width)//2; yb = y+A_.height-2
    for i in range(5):
        t0 = 22+i*3; q = va(t, t0, t0+6)
        if q <= 0: continue
        l = B.crop((X[i]-(4 if i == 0 else 5), 0, X[i+1]-5 if i < 4 else B.width, B.height)); z = yb-(1-q)**2*120 if q < 1 else yb-round(4*abs(math.sin((t-t0-6)*.7))*max(0, 1-(t-t0-6)/6)); xl = x0+X[i]-(4 if i == 0 else 5); met(im, l, xl, z); sec = 1 if t == t0+6 else sec
    if 60 <= t < 74:      # un éclat passe sur les lettres
        a = np.array(im); g = np.zeros((H, W), bool); q = np.array(B).astype(int); m = q[..., 3] > 0; f = np.isin(q[..., 0]*65536+q[..., 1]*256+q[..., 2], [int(c[0])*65536+int(c[1])*256+int(c[2]) for c in OR5[1:]]); g[yb:yb+B.height, x0:x0+B.width] = f & m; xx, yy = np.meshgrid(np.arange(W), np.arange(H)); s = x0+(t-60)/14*(B.width+80)-20; g &= np.abs(xx+yy*.5-60-s) < 9; a[g] = tuple(OR5[4]); im = Image.fromarray(a)
    if t >= 46:      # l'œuf tombe dans le creux du L
        q = va(t, 46, 53); o = OB.oeuf(); o = o.crop(o.getbbox()); xo = x0+X[3]+31; ys = yb+kb+84-26-o.height+(12-12); z = ys-(1-q*q)*150 if q < 1 else ys-round(7*abs(math.sin((t-53)*.5))*max(0, 1-(t-53)/9)); met(im, o, xo, z)
    G = [mots(q, 2) for q in SLOGAN]; e = 4; x = (W-sum(g.width for g in G)-e*(len(G)-1))//2      # en deux temps, chacun rebondit
    for i, g in enumerate(G):
        q = t-56-i*18
        if q >= 0: met(im, g, x, H-34-round(6*abs(math.sin(q*.6))*max(0, 1-q/8)))
        x += g.width+e
    if t < 5: a = np.array(im).astype(float); e = (.85, .7, .45, .25, .1)[t]; a[..., :3] = a[..., :3]*(1-e)+np.array((255, 226, 150))*e; im = Image.fromarray(a.astype(np.uint8))
    if sec: o = Image.new('RGBA', (W, H), N); o.paste(im, (0, sec)); im = o
    bandes(im, 1-sort(va(t, 0, 8))); return im
import objets as OB
TOUT = VOL+BOUM+FIN
def image(t):
    if t < VOL:
        im = vol(t); bandes(im); sous_titre(im, 'Une seule poule pond de l’or.', min(va(t, 26, 32), 1-va(t, 82, 88))); f = .7+.3*va(t, 0, 5)
    elif t < VOL+BOUM: s = t-VOL; im = esplanade(s); bandes(im); sous_titre(im, 'Et tout le monde la veut.', min(va(s, 14, 20), 1-va(s, 100, 106))); f = 1
    else: im = final(t-VOL-BOUM); f = 1-va(t, TOUT-6, TOUT)
    im = im.convert('RGB'); return im if f >= 1 else Image.fromarray((np.array(im)*f).astype(np.uint8))
def _un(t): return image(t).tobytes()
if __name__ == '__main__':
    decor('trone'); decor('tresor')
    if _v[1:2] == ['vue']:
        T = [int(q) for q in _v[3].split(',')]
        with Pool(4) as p: F = [Image.frombytes('RGB', (W, H), b) for b in p.imap(_un, T)]
        n = 2 if len(F) > 1 else 1; o = Image.new('RGB', (W*n, H*((len(F)+n-1)//n))); [o.paste(f, (i % n*W, i//n*H)) for i, f in enumerate(F)]; o.save(_v[2])
    else:
        with Pool(4) as p: F = [Image.frombytes('RGB', (W, H), b) for b in p.imap(_un, range(TOUT), 6)]
        K = (10, 60, 90, 130, 200, 250, 290, 340); m = Image.new('RGB', (W, H*8+160*4)); [m.paste(F[k], (0, i*H)) for i, k in enumerate(K)]      # la palette : huit images, et trois fois plus de poids pour les gens et la poule, tout petits
        for i, (k, x, y) in enumerate(((60, 240, 200), (90, 340, 190), (130, 210, 240), (200, 400, 230), (240, 240, 230), (270, 60, 210), (270, 410, 210), (340, 240, 236))): m.paste(F[k].crop((x, y, x+160, y+80)).resize((320, 160), 0), (i % 2*320, H*8+i//2*160))
        pal = m.quantize(255, dither=0)
        G = [f.resize((W*2, H*2), 0).quantize(palette=pal, dither=0) for f in F]; os.makedirs(OU, exist_ok=True); G[0].save(os.path.join(OU, 'bande-annonce.gif'), save_all=True, append_images=G[1:], duration=50, loop=0)
        q = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '20', '-i', '-', '-vf', f'scale={W*3}:{H*3}:flags=neighbor', '-c:v', 'libx264', '-crf', '16', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', os.path.join(OU, 'bande-annonce.mp4')], stdin=subprocess.PIPE); [q.stdin.write(f.tobytes()) for f in F]; q.stdin.close(); q.wait()
        print(len(F), 'images', round(len(F)/20, 1), 's', {n: round(os.path.getsize(os.path.join(OU, n))/1e6, 1) for n in ('bande-annonce.gif', 'bande-annonce.mp4')})
