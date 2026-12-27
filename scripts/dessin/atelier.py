"""L'atelier de l'outilleur, modèle des autres : on y entre par la façade, c'est un autre endroit. La pièce et ses meubles sont en volume (`volumes.py`, `meubles.py`) ; quatre établis, un comptoir et son coffre près de la porte, la forge au fond. Aucun stock montré, pas d'animation pour la vente.
Il fabrique toujours le même objet, l'outil à tout faire (`outils.py`, 'outil' : hache, pic et pointe), en bois, en pierre ou en fer ; c'est dans la main qu'il prend la forme du métier (l'épée du garde).
Le geste : le manche dans l'étau, la tête posée dessus ; des petits coups de marteau qui l'enfoncent à peine, un grand élan, boum : elle descend d'un coup, la pointe du manche en sort, l'outil saute dans sa main, il le montre et le range (comme la cueillette). On voit toujours le manche entre l'étau et la tête.
Rien n'est dessiné pour les gens : des images du corps qui existent, et le marteau de `outils.py`.
`python3 scripts/dessin/atelier.py` → art/patrons/outilleur.gif ; `… atelier.py cycle` → outilleur.png et outil.png (l'icône de l'inventaire)"""
import sys; sys.dont_write_bytecode = True
import functools, math, os, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw
import arbres as A, bucheron as B, outils as O, rochers as R_, meubles as M
from arbres import N, gam
from volumes import solide, pave, taille, CHENE, FONCE, SOL, PIERRE, CREPI, FER, OR, VERT, CENDRE
hx = lambda s: gam(s)[0]
W_, H_ = 384, 288; FOND, HAUT, MUR = 74, 64, 8      # la pièce ; le pied du mur du fond ; sa hauteur ; l'épaisseur des autres murs, dont on ne voit que le dessus
PORTE = (172, 212); FEU = (192, 104)

# ─── la pièce ───
def sol_(X, Y):
    """ce que la lumière et les pas font au plancher : le soleil des fenêtres (il vient d'en haut à droite), le chemin usé de la porte à la forge, des taches"""
    d = np.zeros(X.shape, int); h, w = X.shape; b = R_.bruit(3, w, h, 6); C = R_.cellules(8, w, h, 21, .4)+R_.cellules(9, w, h, 9, .4)*.5; d += np.where(C > 1.15, 1, np.where(C < -1.1, -1, 0))
    for x in FENETRES:
        for a in (-13, 2):
            for c, e in ((8, 27), (31, 50)):
                y = Y-FOND; m = (y > c) & (y < e) & (X+y*.55 > x+a) & (X+y*.55 < x+a+11); d[m] = 3
    return d
FENETRES = (78, 306)
@functools.lru_cache(None)
def piece():
    """toutes les formes de la pièce, avec leur pied au sol (ce qui passe devant ou derrière les gens)"""
    L = [pave(0, W_, FOND, H_+90, -5, 0, SOL, lame=8, long=66, g=1, dt=sol_, graine=4), pave(0, W_, FOND-9, FOND, 0, HAUT, CREPI, 'crepi', g=2, graine=7, dt=1), pave(0, W_, FOND-9, FOND+2, 0, 15, PIERRE, 'maconne', g=2, h=8, l=19, graine=11, ombre=1), pave(0, W_, FOND-30, FOND, HAUT, HAUT+3, FONCE, g=5, lame=9, sans_ombre=1)]
    def pose(y, q): [f.setdefault('pied', y) for f in q]; L.extend(q)
    pose(0, M.poutres(0, W_, FOND, HAUT, (11, 112, 274, 373))); [pose(0, M.fenetre(x, FOND, 24)) for x in FENETRES]
    # les murs coupés : leur dessus, et la porte en bas
    for a, b, c, e in ((0, MUR, FOND-8, H_+90), (W_-MUR, W_, FOND-8, H_+90), (0, PORTE[0], H_+HAUT-9, H_+90), (PORTE[1], W_, H_+HAUT-9, H_+90)): L.append(pave(a, b, c, e, HAUT-1, HAUT, FONCE, lame=5, g=5, pied=999, sans_ombre=1, axe='y' if b-a == MUR else 'x', dt=-1))
    x, y = FEU; pose(y, M.forge(x, y)); pose(y+3, M.soufflet(x-52, y+1)); pose(y+32, M.enclume(x+1, y+32))
    pose(y, M.sac(x-76, y-4)); pose(y, M.tonneau(x+47, y, 'eau')); pose(y+2, M.meule(x+77, y+2)); pose(0, M.panneau(x+37, x+74, FOND, 23, 43)); pose(0, M.etagere(x-72, x-37, FOND, 27)); pose(y, M.planches(17, FOND+16, 4, 42)); pose(y, M.tonneau(x+130, y-6, 'manches', 8, 17)); pose(0, M.etagere(330, 366, FOND, 25)); pose(y, M.caisse(355, y-6, 'fer', 24)); pose(0, M.lanterne(112, FOND+3, 30)); pose(0, M.lanterne(274, FOND+3, 30)); pose(y, M.balai(56, y-14))
    for (x, y), s, _, p, _ in OUTILLEURS: pose(y-2, M.etabli(x, y-1, s, p)); dos, devant = M.etau(x, y-1, s); pose(y-1, dos); pose(y+1, devant)
    x, y = 192, 194; pose(y, M.chevalet(x, y)); pose(y+3, M.seau(x+33, y+4)); a, b, c = COMPTOIR; pose(c, M.comptoir(a, b, c)); pose(COFFRE[1], M.coffre(*COFFRE)); pose(c, M.tabouret(a-12, c-3))
    pose(276, M.buches(32, 274, 4)); pose(270, M.buches(66, 272, 2)); pose(272, M.caisse(330, 272, 'pierre', 28)); pose(272, M.caisse(360, 270, 'pierre', 24)); pose(272, M.tonneau(300, 272)); pose(273, M.souche(96, 272, 7, 8)); q = M.groupe(); L.append(pave(PORTE[0]-6, PORTE[1]+6, 264, 279, 0, .6, VERT, 'uni', g=q, pied=1)); L.append(pave(PORTE[0]-3, PORTE[1]+3, 266, 277, .6, .8, OR, 'uni', g=q, pied=1, dt=-1)); L.append(pave(PORTE[0]-1, PORTE[1]+1, 268, 275, .8, 1, VERT, 'uni', g=q, pied=1))
    return L
@functools.lru_cache(None)
def fond():
    """l'image de la pièce, et le pied de ce qui est à chaque pixel"""
    L = piece(); T = (W_, H_, 0, 0); im, I = solide(L, T, plat=(1, 2), graine=3, carte=True); M.cloue(im, L, T); a = np.array(im); a[I < 0] = N; im = Image.fromarray(a).copy(); pied = np.array([q.get('pied', 0) for q in L]+[0])[I]; r = random.Random(8); px = im.load()
    for (x, y), s, _, p, _ in OUTILLEURS:      # les copeaux et la poussière, sous chaque étau
        for k in range((26, 14, 10)[p-1]):
            u, v = round(x+s*3+r.gauss(0, 15)), y+r.randint(0, 13); 0 < u < W_-3 and v < H_-3 and I[v, u] == 0 and copeau(px, u, v, k, p)
    colle(im, 91, 251, dessin('hache', 3, 1, 135)); px = im.load()
    for k in range(40): u, v = round(192+r.gauss(0, 16)), 191+r.randint(-3, 10); I[v, u] == 0 and copeau(px, u, v, k, 1)
    return im, pied
def feu(im, x, y, t):
    """les flammes : cinq langues qui montent et penchent, trois aplats, des étincelles ; tout revient au même point à la fin de la boucle"""
    k = t//3; n = L_//3; w = lambda a, b=0: math.sin(2*math.pi*(k*a/n)+b); px = im.load(); r = random.Random(5)
    LANGUES = [(-11, 9, 4.2, 4, 0), (-5, 15, 5, 5, 2), (1, 19, 5.6, 3, 4), (7, 14, 5, 6, 1), (12, 8, 4, 4, 5)]
    for c, e in (('c8280c', 1.), ('f07010', .76), ('ffb828', .52), ('fff0a0', .28)):
        for a, h, l, v, f in LANGUES:
            H = h*e*(.82+.18*w(v, f)+.1*w(v+7, f*2)); pli = 2.2*w(v+3, f)
            for z in range(round(H)):
                u = z/H; q = l*e*(1-u)**.75*(1+.35*math.sin(u*3)); m = a+pli*u*u+.8*math.sin(u*5+f+2*math.pi*k*v/n)*u
                for i in range(math.ceil(m-q), math.floor(m+q)+1): px[x+i, y-z] = hx(c)
    for i in range(7):
        p = (k+r.randrange(n)) % 26; X, Y = x+r.randint(-13, 13)+round(2*math.sin(p*.5+i)), y-12-p; p < 15 and px.__setitem__((X, Y), hx('ffd860' if p < 8 else 'e87818'))
@functools.lru_cache(None)
def lueur(e):
    """la lumière du feu sur ce qui l'entoure : deux aplats au bord irrégulier, qui respirent"""
    Y, X = np.mgrid[0:H_, 0:W_]; b = R_.bruit(21, W_, H_, 9)*5; D_ = np.hypot(X-FEU[0], (Y-FEU[1]-4)*1.25)+b; bas = Y > FEU[1]-34; a = np.zeros((H_, W_, 4), np.uint8); a[..., :3] = (255, 138, 36); a[..., 3] = np.where(bas & (D_ < 48+e), 46, np.where(bas & (D_ < 78+e*1.5), 24, 0)); return Image.fromarray(a, 'RGBA')
def copeau(px, x, y, k, p):
    T = gam({1: 'a87840 d8a868 f0cc90', 2: '6c6664 8e867e b2a898', 3: '40526e 8098b4 c4d4e4'}[p])
    for i, j, c in (((0, 0, 1), (1, -1, 2), (2, 0, 1), (2, 1, 0)), ((0, 0, 0), (1, 0, 1), (2, -1, 2)), ((0, 0, 2), (0, 1, 1), (1, 1, 0)))[k % 3][:4 if p == 1 else 2]: px[x+i, y+j] = T[c]
# ─── l'outil dans l'étau ───
PIED, HAUTEUR = 14, 23      # de la main au sol, le bas du manche est pris dans l'étau, plus haut que le sol ; le dessus de la tête, une fois enfoncée (la pointe en sort : elle est au bout du manche)
dessin = functools.lru_cache(None)(O.dessin)
def colle(im, x, y, o):
    px = im.load()
    for (i, j), c in o.items():
        if 0 <= x+i < im.width and 0 <= y+j < im.height: px[x+i, y+j] = c
def outil(im, x, y, nom, palier, s, angle=0): colle(im, round(x)-1, round(y)-1, dessin(nom, palier, s, angle))
def dans_l_etau(im, x, y, s, palier, e, tremble=0):
    """e : de combien la tête dépasse encore ; None : le manche seul"""
    m = y-1-PIED; x += tremble
    if e == 0: outil(im, x, m, 'outil', palier, s)
    else: outil(im, x, m, 'outil manche', palier, s); e is not None and outil(im, x, m-e, 'outil tête', palier, s)
# ─── le geste ───
PAS = 25; e0 = 6      # de l'outilleur à l'étau ; ce que la tête dépasse au début
# (la vue du corps, son pas, son avancée ; le marteau : x, hauteur au-dessus de là où il tape (None : il pend), angle ; l'autre main : x, hauteur)
POSES = {'repos': ('E', None, 0, (8, None, 22.5), (-1, 11)), 'pose': ('E', 4, 2, (6, None, 22.5), (18, 16)), 'prêt': ('E', None, 0, (12, 3, 22.5), (13, 9)), 'lève': ('E', None, 0, (11, 5, 0), (13, 9)), 'tape': ('E', None, 1, (12, 1, 67.5), (12, 9)), 'rebond': ('E', None, 0, (12, 2, 45), (13, 9)),
         'élan': ('E', 0, -2, (8, 6, -22.5), (15, 9)), 'haut': ('SE', 0, -4, (6, 9, -45), (17, 9)), 'descend': ('E', None, 0, (11, 6, 22.5), (13, 9)), 'boum': ('E', 4, 4, (9, 1, 67.5), (9, 9)), 'recul': ('E', None, 0, (9, 9, 0), (13, 9)), 'attrape': ('SE', 0, -2, (-7, 9, -135), (17, 18)), 'montre': ('SE', None, -3, (-9, 9, -135), (18, 16)), 'range': ('E', None, -1, (8, None, 22.5), (6, 11))}
TOC = ['prêt', 'lève', 'lève', 'tape', 'tape', 'rebond', 'prêt', 'prêt', 'prêt']; FORT = ['prêt', 'prêt', 'élan', 'élan']+['haut']*7+['descend']+['boum']*2+['recul']*9; CHOC = 12
ENFONCE = (6, 6, 5, 5, 4, 4)      # ce que la tête dépasse, coup après coup : on dirait qu'elle n'avance pas
ARRIVE, VOL, MONTRE = 18, 11, 24      # il sort le manche puis la tête ; l'outil saute dans sa main ; il le montre
def lui(im, x, y, s, nom, qui, vise, tient=None, entre=None):
    """tient : l'outil fini dans l'autre main ; entre : ce qu'on dessine entre son corps et ses mains (l'étau)"""
    vue, pas, d, (sx, sz, an), (ax, az) = POSES[nom]; vue = vue if s > 0 else MIROIR[vue]; X = x+s*d; me, ou, id_ = qui; im.alpha_composite(A.ombre(), (X-9, y-2)); P = O.dessin_main(O.main_de(me, ou, 0, id_))
    main = lambda u, z: colle(im, X+s*u-1+(s < 0), y-z-1, P); marteau = lambda: colle(im, X+s*sx-1+(s < 0), y-(11 if sz is None else vise+sz)-1, dessin('marteau', 3, s if an >= 0 else -s, abs(an))); z = 11 if sz is None else vise+sz; dos = nom in ('attrape', 'montre')
    if dos: marteau(); main(sx, z)
    if nom == 'repos': main(ax, az)
    im.alpha_composite(B.corps(me, ou, vue, pas, qui=id_), (X-(16 if s > 0 else 15), y-36))
    if entre: entre()
    if tient: outil(im, X+s*ax, y-az, *tient)
    if nom != 'repos': main(ax, az)
    if not dos: marteau(); main(sx, z)
MIROIR = {'E': 'O', 'SE': 'SO', 'NE': 'NO', 'S': 'S', 'N': 'N'}
def arc(p, q, u, h): return p[0]+(q[0]-p[0])*u, p[1]+(q[1]-p[1])*u-4*h*u*(1-u)
ECLATS = {1: gam('b8622c e4bc74 f8dca4'), 2: gam('645a50 8c8074 d0c4b0'), 3: gam('ffa800 ffe070 ffffff')}
def eclats(im, x, y, sol, t, n, force, g, palier):
    """des copeaux, des éclats de pierre ou des étincelles : ils sautent, retombent, disparaissent"""
    r = random.Random(g); px = im.load()
    for k in range(n):
        u, w, vie = r.uniform(-1.5, 1.5)*force, r.uniform(.9, 2.2)*force, r.randint(8, 15); T = ECLATS[palier]; c = T[k % 3]
        if not 0 <= t < vie: continue
        X, Y = round(x+u*t), round(min(sol, y-w*t+.16*t*t))
        for i, j in ((0, 0), (1, 0), (0, 1))[:3 if k % 2 and t < vie-3 else 1]:
            if 0 <= X+i < im.width and 0 <= Y+j < im.height: px[X+i, Y+j] = c
def eclair(im, x, y, t):
    d = ImageDraw.Draw(im)
    for k in range(8):
        a = math.radians(45*k+22.5); u, v = (4, 9) if t == 0 else (9, 13) if t == 1 else (13, 15); d.line((x+u*math.cos(a), y+u*math.sin(a), x+v*math.cos(a), y+v*math.sin(a)), fill=OR[3] if t < 2 else OR[2])
FORT_ = ARRIVE+len(TOC)*len(ENFONCE); PART = FORT_+CHOC+9; ATTRAPE = PART+VOL; FINI = ATTRAPE+MONTRE      # le grand coup ; l'outil quitte l'étau ; il l'attrape ; il l'a rangé
def etape(im, X, Y, s, qui, palier, t, g=0):
    """un outilleur et son étau (X, Y), à l'instant t de son travail (après la fin : il souffle)"""
    hy = X-s*PAS; choc = FORT_+CHOC; e, pose, tr, tient = None, 'repos', 0, None; m = Y-1-PIED
    if t < ARRIVE: pose = 'pose' if 2 <= t < ARRIVE-1 else 'repos'
    elif t < FORT_: q, i = divmod(t-ARRIVE, len(TOC)); pose = TOC[i]; e = (*ENFONCE, ENFONCE[-1])[q+(i >= 3)]; tr = s if i == 3 else 0
    elif t < PART: pose = FORT[t-FORT_]; e = ENFONCE[-1] if t < choc else 0; tr = (0, s, -s, s, 0)[min(4, t-choc)] if t >= choc else 0
    elif t < ATTRAPE: pose = 'recul' if t < PART+2 else 'attrape'
    elif t < FINI-2: pose = 'montre'; tient = ('outil', palier, s, 0)
    elif t < FINI: pose = 'range'
    def etau():
        main = hy+s*20, Y-16      # d'où partent les morceaux : sa main
        if 3 <= t < 8: x, y = arc(main, (X, m), (t-2)/5, 6); outil(im, x, y, 'outil manche', palier, s)
        elif 8 <= t < 15: dans_l_etau(im, X, Y, s, palier, None)
        elif 15 <= t < ARRIVE: dans_l_etau(im, X, Y, s, palier, e0)
        elif e is not None: dans_l_etau(im, X, Y, s, palier, e, tr)
        if 10 <= t < 15: x, y = arc(main, (X, m-e0), (t-9)/5, 8); outil(im, x, y, 'outil tête', palier, s)
    lui(im, hy, Y, s, pose, qui, HAUTEUR+(e or 0), tient, etau)
    for q in range(len(ENFONCE)): eclats(im, X, Y-HAUTEUR-4, Y+4, t-(ARRIVE+len(TOC)*q+3), 3, .7, q+g*9, palier)
    eclats(im, X, Y-HAUTEUR+4, Y+6, t-choc, 16, 1.25, 40+g, palier)
    if 0 <= t-choc < 3: eclair(im, X, Y-HAUTEUR, t-choc)
    if PART <= t < ATTRAPE: u = (t-PART+1)/VOL; x, y = arc((X, m), (hy+s*15, Y-18), u, 24); outil(im, x, y, 'outil', palier, s, round(-360*u/45)*45 % 360)
    if 0 <= t-ATTRAPE < 4: brille(im, hy+s*15, Y-16-13, t-ATTRAPE)
def rect(d, x0, y0, x1, y1, c): d.rectangle((x0, y0, x1, y1), fill=c)
def brille(im, x, y, t):
    """un petit éclat blanc sur l'outil neuf"""
    px = im.load(); l = (1, 3, 2, 1)[t]; [px.__setitem__((x+i, y+j), FER[3]) for k in range(-l, l+1) for i, j in ((k, 0), (0, k))]
# ─── la scène ───
OUTILLEURS = (((60, 156), 1, ('outilleur', 'plaines', 'clemence_hautepierre'), 2, 0), ((324, 156), -1, ('outilleur', 'plaines', 'ivon_tenaille'), 3, 104), ((60, 216), 1, ('outilleur', 'plaines', 'barnabe_plumet'), 1, 130), ((324, 216), -1, ('outilleur', 'plaines', 'lison_copeau'), 1, 52))
VENDEUR = ('outilleur', 'plaines', 'anselme_copeau'); COMPTOIR = (146, 226, 262); COFFRE = (250, 260); L_ = 156
def image(t):
    f = eclaire(t); im = f.copy(); Q = [((x, y), lambda im, x=x, y=y, s=s, qui=qui, p=p, dec=dec, g=g: etape(im, x, y, s, qui, p, (t+dec) % L_, g)) for g, ((x, y), s, qui, p, dec) in enumerate(OUTILLEURS)]
    Q.append(((186, 241), lambda im: vendeur(im, 186, 241)))
    for (x, y), dessine in sorted(Q, key=lambda q: q[0][1]): dessine(im); im.paste(f, (0, 0), masque(y))
    return im
@functools.lru_cache(4)
def eclaire(t): im = fond()[0].copy(); o = lueur((0, 1, 2, 1, 3, 1)[t//6 % 6 if t < L_-12 else 0]); im.paste(Image.alpha_composite(im, o), (0, 0), masque_sol()); feu(im, FEU[0], FEU[1]-19, t); return im
@functools.lru_cache(None)
def masque_sol(): return Image.fromarray(((fond()[1] == 0)*255).astype(np.uint8))
@functools.lru_cache(None)
def masque(y): return Image.fromarray(((fond()[1] > y)*255).astype(np.uint8))
def vendeur(im, x, y): me, ou, id_ = VENDEUR; im.alpha_composite(A.ombre(), (x-9, y-2)); o = O.tient(me, ou, None, 'S', 3, 0, 0, 0, None, id_); im.alpha_composite(o, (x-16-O.DX, y-36-O.DY))
def cycle():
    """le geste, du manche à l'outil neuf, pour les trois matières"""
    K = 3; l, h = 100, 84; q = ARRIVE+len(TOC); C = (('le manche', 7), ('la tête', 13), ('des petits coups', q+3), ("il prend son élan", FORT_+7), ('boum', FORT_+CHOC), ("l'outil saute", PART+6), ("l'outil neuf", ATTRAPE+5)); im = Image.new('RGBA', (l*len(C), h*3), FONCE[2]); T = []
    for n, k in enumerate((3, 0, 1)):
        (x, y), s, qui, p, dec = OUTILLEURS[k]
        for j, (mot, t) in enumerate(C):
            a = x-42 if s > 0 else x-58; im.alpha_composite(image((t-dec) % L_).crop((a, y-70, a+l, y-70+h)), (j*l, n*h)); n or T.append((j*l+l//2, 2, mot, 24))
    im = im.resize((im.width*K, im.height*K), 0); A.ecrit(im, T, K); im.convert('RGB').save(os.path.join(A.D, 'outilleur.png'))
def icones():
    """l'outil dans sa case de l'inventaire, et ce qu'il devient en main"""
    K = 4; FORMES = ('hache', 'pioche', 'bêche', 'faux', 'serpe', 'canne', 'houlette', 'marteau', 'pelle', 'aiguille', 'épée'); l, h = 27, 42; g = 104; im = Image.new('RGBA', (g+l*len(FORMES)+8, h*4+16), FONCE[2]); d = ImageDraw.Draw(im); T = [(76, 3, 'dans le sac', 26), (g+l*len(FORMES)//2, 3, 'en main', 26)]
    for n, mot in enumerate(('vieux', 'bois', 'pierre', 'fer')):
        y = 16+n*h; T.append((26, y+14, mot, 30)); rect(d, 58, y, 94, y+36, N); rect(d, 59, y+1, 93, y+35, FONCE[4]); rect(d, 61, y+3, 93, y+35, FONCE[1]); rect(d, 61, y+3, 91, y+33, FONCE[3]); outil(im, 77, y+21, 'outil', n, 1)
        for k, f in enumerate(FORMES): D_ = dessin(f, n, 1, 0); Y = [q[1] for q in D_]; colle(im, g+k*l+11-(f in ('hache', 'faux', 'serpe', 'aiguille'))*2, y+18-(min(Y)+max(Y))//2, D_)
    im = im.resize((im.width*K, im.height*K), 0); A.ecrit(im, T, K); im.convert('RGB').save(os.path.join(A.D, 'outil.png'))
if __name__ == '__main__' and 'geste' in sys.argv:
    T = [int(q) for q in sys.argv[4].split(',')]; k = int(sys.argv[3]); (x, y), s, *_, dec = OUTILLEURS[k]; w, h = 100, 92; W = Image.new('RGBA', (w*5, h*((len(T)+4)//5)))
    for j, t in enumerate(T): a = x-42 if s > 0 else x-58; W.alpha_composite(image((t-dec) % L_).crop((a, y-78, a+w, y-78+h)), (j % 5*w, j//5*h))
    W.resize((W.width*3, W.height*3), 0).convert('RGB').save(sys.argv[2])
elif __name__ == '__main__' and 'vue' in sys.argv: image(int(sys.argv[3])).resize((W_*3, H_*3), 0).convert('RGB').save(sys.argv[2])
elif __name__ == '__main__' and 'cycle' in sys.argv: cycle(); icones()
elif __name__ == '__main__': O.gif('outilleur.gif', [image(t).resize((W_*2, H_*2), 0) for t in range(L_)], 50, 18)
