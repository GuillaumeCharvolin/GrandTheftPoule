"""Ce que tous les bâtiments partagent, vus de l'intérieur : la pièce (murs, plancher, fenêtres, porte, comptoir), qui passe devant ou derrière quoi, et le rythme du geste.
Un bâtiment = une `Salle`, ses meubles (`pose`), ce qui se dessine à la main par-dessus (`peint`), et ses postes de travail. Il y a plus de postes que de gens : un bâtiment garde de la marge (l'utilisateur, 27/12). Voir `atelier.py`, `moulin.py`."""
import sys; sys.dont_write_bytecode = True
import functools, math, os, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw
import arbres as A, bucheron as B, moisson as MO, outils as O, rochers as R_, meubles as M
from arbres import N, gam
from volumes import solide, pave, taille, CHENE, CUIR, FONCE, SOL, PIERRE, CREPI, FER, OR, VERT, CENDRE
FOND, HAUT, MUR = 74, 64, 8      # le pied du mur du fond ; sa hauteur ; l'épaisseur des autres murs, dont on ne voit que le dessus
hx = lambda s: gam(s)[0]
# ─── la pièce ───
class Salle:
    """W, H : sa taille ; porte : ses deux bords, en bas ; fenetres, poteaux : où, sur le mur du fond ; comptoir (x0, x1, y), coffre (x, y) ; feux : (x, y, portée) de ce qui éclaire le sol ; tissu, accent : les couleurs du royaume"""
    def __init__(s, W, H, porte, fenetres, poteaux, feux=(), tissu=VERT, accent=OR):
        s.W, s.H, s.porte, s.fenetres, s.feux, s.tissu, s.accent, s.mains = W, H, porte, fenetres, feux, tissu, accent, []; s.L = [pave(0, W, FOND, H+90, -5, 0, SOL, lame=8, long=66, g=1, dt=s.sol, graine=4), pave(0, W, FOND-9, FOND, 0, HAUT, CREPI, 'crepi', g=2, graine=7, dt=1), pave(0, W, FOND-9, FOND+2, 0, 15, PIERRE, 'maconne', g=2, h=8, l=19, graine=11, ombre=1), pave(0, W, FOND-30, FOND, HAUT, HAUT+3, FONCE, g=5, lame=9, sans_ombre=1)]
        s.pose(0, M.poutres(0, W, FOND, HAUT, poteaux)); [s.pose(0, M.fenetre(x, FOND, 24)) for x in fenetres]
        for a, b, c, e in ((0, MUR, FOND-8, H+90), (W-MUR, W, FOND-8, H+90), (0, porte[0], H+HAUT-9, H+90), (porte[1], W, H+HAUT-9, H+90)): s.L.append(pave(a, b, c, e, HAUT-1, HAUT, FONCE, lame=5, g=5, pied=999, sans_ombre=1, axe='y' if b-a == MUR else 'x', dt=-1))      # les murs coupés : leur dessus
    def sol(s, X, Y):
        """le soleil des fenêtres au plancher (il vient d'en haut à droite), et des taches"""
        d = np.zeros(X.shape, int); h, w = X.shape; C = R_.cellules(8, w, h, 21, .4)+R_.cellules(9, w, h, 9, .4)*.5; d += np.where(C > 1.15, 1, np.where(C < -1.1, -1, 0))
        for x in s.fenetres:
            for a in (-13, 2):
                for c, e in ((8, 27), (31, 50)): y = Y-FOND; d[(y > c) & (y < e) & (X+y*.55 > x+a) & (X+y*.55 < x+a+11)] = 3
        return d
    def pose(s, y, formes): [f.setdefault('pied', y) for f in formes]; s.L.extend(formes)      # y : le pied au sol
    def peint(s, f, y=None): s.mains.append((f, y))      # f(im, sol) dessine à la main, dans l'ordre ; y : son pied (None : c'est du sol, ou c'est posé sur un meuble) ; sol[y, x] : on est sur le plancher
    def ombre(s, x, y, l, h=7):
        """l'ombre ronde sous un meuble à pieds, seulement sur le plancher"""
        def f(im, sol):
            b = Image.new('L', im.size, 0); ImageDraw.Draw(b).ellipse((x-l//2, y-h//2, x+l//2, y+h//2), fill=80); im.paste(Image.alpha_composite(im, Image.new('RGBA', im.size, (0, 0, 0, 80))), (0, 0), Image.fromarray(((np.array(b) > 0) & sol).astype(np.uint8)*255))
        s.peint(f)
    def dalles(s, x0, x1, y0, y1, graine=12):
        """un dallage de pierre dans le plancher : jamais bord à bord avec les lames (l'utilisateur, 27/12 : « trop brut ») ; un rang de bordure en pierres longues, puis une lisse de bois encastrée, chevillée aux coins"""
        P = lambda a, b, c, e, z, m, t='uni', dt=0, **k: s.L.append(pave(a, b, c, e, 0, z, m, t, g=1, dt=dt, pied=0, **k)); haut = y0 <= FOND; b, l = 6, 5; Y = y0-(0 if haut else b+l); X0, X1, Y1 = x0-b-l, x1+b+l, y1+b+l
        P(X0-1, X1+1, Y-(not haut), Y1+1, .05, FONCE, dt=-3); P(X0, X1, Y, Y1, .1, FONCE, 'bois', -1, graine=5)      # le creux, puis la lisse
        [P(a, a+l, Y, Y1, .15, FONCE, 'bois', -1, axe='y', graine=6) for a in (X0, X1-l)]; P(X0, X1, Y1-l, Y1-l+1, .2, FONCE, dt=1); [P(a, a+1, Y, Y1-l, .2, FONCE, dt=0) for a in (X0, X1-1)]
        [P(a, a+2, c, c+2, .3, CHENE, dt=1) for a in (X0+2, X1-4) for c in ([] if haut else [Y+2])+[Y1-4]]
        P(x0-b-1, x1+b+1, Y+(0 if haut else l-1), y1+b+1, .3, PIERRE, dt=-4)      # le joint, la bordure, les dalles
        P(x0-b, x1+b, y1, y1+b, .4, PIERRE, 'maconne', 1, h=60, l=27, graine=graine+3); [P(a, a+b, Y+(0 if haut else l), y1+b, .45, PIERRE, 'maconne', 1, h=19, l=60, graine=graine+c) for c, a in ((5, x0-b), (6, x1))]
        P(x0, x1, y0, y1, .5, PIERRE, 'maconne', 0, h=11, l=21, graine=graine); P(x0, x1, y1-1, y1, .55, PIERRE, dt=-3); [P(a, a+1, Y, y1, .55, PIERRE, dt=-3) for a in (x0, x1-1)]
    def tapis(s):
        a, b = s.porte; c = s.H-11; q = M.groupe(); s.L += [pave(a-6, b+6, c-15, c, 0, .6, s.tissu, 'uni', g=q, pied=1), pave(a-3, b+3, c-13, c-2, .6, .8, s.accent, 'uni', g=q, pied=1, dt=-1), pave(a-1, b+1, c-11, c-4, .8, 1, s.tissu, 'uni', g=q, pied=1)]
    @functools.cached_property
    def fond(s):
        """l'image de la pièce vide de gens ; et le pied de ce qui est à chaque pixel"""
        T = (s.W, s.H, 0, 0); im, I = solide(s.L, T, plat=(1, 2), graine=3, carte=True); M.cloue(im, s.L, T, I); a = np.array(im); a[I < 0] = N; im = Image.fromarray(a).copy(); pied = np.array([q.get('pied', 0) for q in s.L]+[0])[I]
        for f, y in s.mains:
            avant = np.array(im); f(im, I == 0)
            if y is not None: pied = np.where((np.array(im) != avant).any(-1), y, pied)
        lueur = s.lueur(); im.paste(Image.alpha_composite(im, lueur), (0, 0), Image.fromarray(((pied == 0)*255).astype(np.uint8))); return im, pied
    def lueur(s):
        """la lumière du feu sur le plancher : un aplat au bord irrégulier (immobile : le feu s'animera avec « rendre le monde vivant »)"""
        Y, X = np.mgrid[0:s.H, 0:s.W]; b = R_.bruit(21, s.W, s.H, 9)*5; a = np.zeros((s.H, s.W, 4), np.uint8); a[..., :3] = (255, 138, 36); bas = Y > min((y for _, y, _ in s.feux), default=s.H)-34
        d = np.min([np.hypot(X-x, (Y-y-4)*1.25)+b-r for x, y, r in s.feux] or [X*0+1], 0)      # plusieurs feux : une seule tache, sans couture
        if len(s.feux) > 1: d = -np.log(sum(np.exp(-(np.hypot(X-x, (Y-y-4)*1.25)+b-r)/26) for x, y, r in s.feux))*26+10
        a[bas & (d < 0), 3] = 34
        return Image.fromarray(a, 'RGBA')
    @functools.lru_cache(None)
    def masque(s, y): return Image.fromarray(((s.fond[1] > y)*255).astype(np.uint8))
    def image(s, gens):
        """gens : (pied au sol, dessin) ; du fond vers l'avant, et les meubles de devant repassent dessus"""
        f = s.fond[0]; im = f.copy()
        for y, dessine in sorted(gens, key=lambda q: q[0]): dessine(im); im.paste(f, (0, 0), s.masque(y))
        return im
def debout(im, x, y, qui, dir='S'): me, ou, id_ = qui; im.alpha_composite(A.ombre(), (x-9, y-2)); o = O.tient(me, ou, None, dir, 3, 0, 0, 0, None, id_); im.alpha_composite(o, (x-16-O.DX, y-36-O.DY))
def miettes(im, sol, x, y, k, T, n=4):
    """un copeau, une miette par terre : seulement sur le plancher, jamais sur un meuble"""
    P = [(x+i, y+j, c) for i, j, c in (((0, 0, 1), (1, -1, 2), (2, 0, 1), (2, 1, 0)), ((0, 0, 0), (1, 0, 1), (2, -1, 2)), ((0, 0, 2), (0, 1, 1), (1, 1, 0)))[k % 3][:n]]
    if all(0 <= a < im.width and 0 <= b < im.height and sol[b, a] for a, b, _ in P): [im.putpixel((a, b), T[c]) for a, b, c in P]
# ─── dessiner ce qui bouge ───
dessin = functools.lru_cache(None)(O.dessin)
def colle(im, x, y, o):
    px = im.load()
    for (i, j), c in o.items():
        if 0 <= x+i < im.width and 0 <= y+j < im.height: px[x+i, y+j] = c
def outil(im, x, y, nom, palier, s, angle=0): colle(im, round(x)-1, round(y)-1, dessin(nom, palier, s, angle))
def arc(p, q, u, h): return p[0]+(q[0]-p[0])*u, p[1]+(q[1]-p[1])*u-4*h*u*(1-u)
def rect(d, x0, y0, x1, y1, c): d.rectangle((x0, y0, x1, y1), fill=c)
def eclats(im, x, y, sol, t, n, force, g, T):
    """des copeaux, des étincelles, des miettes : ils sautent, retombent, disparaissent"""
    r = random.Random(g); px = im.load()
    for k in range(n):
        u, w, vie = r.uniform(-1.5, 1.5)*force, r.uniform(.9, 2.2)*force, r.randint(8, 15); c = T[k % 3]
        if not 0 <= t < vie: continue
        X, Y = round(x+u*t), round(min(sol, y-w*t+.16*t*t))
        for i, j in ((0, 0), (1, 0), (0, 1))[:3 if k % 2 and t < vie-3 else 1]:
            if 0 <= X+i < im.width and 0 <= Y+j < im.height: px[X+i, Y+j] = c
def eclair(im, x, y, t):
    d = ImageDraw.Draw(im)
    for k in range(8):
        a = math.radians(45*k+22.5); u, v = (4, 9) if t == 0 else (9, 13) if t == 1 else (13, 15); d.line((x+u*math.cos(a), y+u*math.sin(a), x+v*math.cos(a), y+v*math.sin(a)), fill=OR[3] if t < 2 else OR[2])
def brille(im, x, y, t):
    """un petit éclat blanc sur l'objet neuf"""
    px = im.load(); l = (1, 3, 2, 1)[t]; [px.__setitem__((x+i, y+j), FER[3]) for k in range(-l, l+1) for i, j in ((k, 0), (0, k))]
LIN = gam('2c4a20 527030 7c9440 a4b45c ccd488'); COUPE_LIN = gam('4c5a24 868a44 b8b064 dcd090 f4ecc0'); BLEUET = gam('2440a0 3c68d8 6498f4 a8ccff fff4c8')      # le lin coupé, ses fleurs (les couleurs de `cueillette.py`)
def fleur_de_lin(S, C, k):
    """une tige qui dépasse, sa fleur au bout"""
    for x, y in C: S[round(x), round(y)] = LIN[2+k % 2]
    for i, j, c in ((0, 0, 4), (-1, 0, 1), (1, 0, 2), (0, 1, 1), (0, -1, 3), (1, -1, 3), (-1, -1, 2), (1, 1, 1), (-1, 1, 1)): S[round(x)+i, round(y)+j] = BLEUET[c]
@functools.lru_cache(None)
def botte(g=0, sorte='blé'):
    """une botte couchée, les tiges coupées vers nous, les épis (ou les fleurs du lin) au fond ; comptée depuis le bas de son bout rond"""
    r = random.Random(g); S = {}; T = MO.MUR if sorte == 'blé' else LIN; R, L = 7, 15; bord = lambda i: round((R*R-i*i)**.5) if abs(i) <= R else 0
    for k in sorted(range(7), key=lambda k: -abs(k-3)): u = (k-3)/3; C = [(u*(R-1)+math.sin(math.radians(u*30))*j, -R-L-2+abs(u)*3-math.cos(math.radians(u*30))*j) for j in range(10)]; MO.epi_(S, C, T, 1.75) if sorte == 'blé' else k % 2 == 0 and fleur_de_lin(S, C[:(7, 0, 9, 0, 6, 0, 8)[k]], k)
    for i in range(-R, R+1):      # le dessus : des tiges dans la longueur, le lien au milieu
        u = i/R; t = r.random(); n = (3 if u > .15 else 2 if u > -.5 else 1)-(t < .35)+(t > .8 and u > -.2)
        for y in range(-R-bord(i)//2-L, -R+1): S[i, y] = T[max(0, min(4, n-((y*3+i*5) % 11 == 0)))]
        for j, c in ((0, 4), (1, 2), (2, 1)): S[i, -R-9-round(bord(i)*.55)+j+3] = CUIR[max(0, c-(u < -.4))]
    T = T if sorte == 'blé' else COUPE_LIN
    for i in range(-R, R+1):      # le bout rond : les tiges coupées
        for j in range(-R, R+1):
            d = math.hypot(i, j)
            if d < R+.4: S[i, j-R] = T[0] if d > R-.8 and j < 1 else T[1] if d > R-.8 else T[max(1, min(4, (3 if i-j > 2 else 2)+(1 if (q := r.random()) < .3 else -1 if q > .74 else 0)-(i-j < -6)))]
    for q in list(S):
        for v in A.voisins(q): v in S or S.__setitem__(v, N)
    return S
def pose_ombre(im, x, y, o, l):
    """un petit objet posé par terre, avec son ombre"""
    b = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(b).ellipse((x-l//2, y-4, x+l//2+3, y+1), fill=(0, 0, 0, 80)); im.alpha_composite(b); colle(im, x, y, o)
def tas(im, x, y, bottes, rangs=(3, 2, 1)):
    """les bottes empilées comme les bûches"""
    for k, n in enumerate(rangs):
        for i in range(n): colle(im, round(x+(i-(n-1)/2)*15), y-k*13-(i*5+k*3) % 2, bottes[(i+k*2) % len(bottes)])
# ─── le rythme : des petits coups qui n'avancent presque pas, un grand élan, boum, l'objet saute dans sa main, il le montre et le range ───
TOC = ['prêt', 'lève', 'lève', 'tape', 'tape', 'rebond', 'prêt', 'prêt', 'prêt']; FORT = ['prêt', 'prêt', 'élan', 'élan']+['haut']*7+['descend']+['boum']*2+['recul']*9; CHOC = 12; COUPS = 6
ARRIVE, VOL, MONTRE = 18, 11, 24      # il prépare ; l'objet saute dans sa main ; il le montre
FORT_ = ARRIVE+len(TOC)*COUPS; PART = FORT_+CHOC+9; ATTRAPE = PART+VOL; FINI = ATTRAPE+MONTRE; L_ = 156      # le grand coup ; l'objet part ; il l'attrape ; il l'a rangé ; toute la boucle
MIROIR = {'E': 'O', 'SE': 'SO', 'NE': 'NO', 'S': 'S', 'N': 'N'}
def moment(t):
    """à l'instant t : la pose, quel petit coup, quelle image de ce coup, et les images depuis le choc"""
    if t < ARRIVE: return ('pose' if 2 <= t < ARRIVE-1 else 'repos'), -1, 0, t-FORT_-CHOC
    if t < FORT_: q, i = divmod(t-ARRIVE, len(TOC)); return TOC[i], q, i, t-FORT_-CHOC
    return (FORT[t-FORT_] if t < PART else 'recul' if t < PART+2 else 'attrape' if t < ATTRAPE else 'montre' if t < FINI-2 else 'range' if t < FINI else 'repos'), COUPS, t-FORT_, t-FORT_-CHOC
def planche(nom, rangs, mots, w=100, h=84, K=3):
    """le geste en images : rangs : une fonction t -> la pièce, et le coin de ce qu'on y découpe ; mots : une liste de (mot, instant), la même pour tous, ou une par rang"""
    n = len(mots[0]) if isinstance(mots[0], list) else len(mots); im = Image.new('RGBA', (w*n, h*len(rangs)), FONCE[2]); T = []
    for j, (image, a, b) in enumerate(rangs):
        for i, (mot, t) in enumerate(mots[j] if isinstance(mots[0], list) else mots): im.alpha_composite(image(t).crop((a, b, a+w, b+h)), (i*w, j*h)); (j == 0 or isinstance(mots[0], list)) and T.append((i*w+w//2, j*h+2, mot, 24))
    im = im.resize((im.width*K, im.height*K), 0); A.ecrit(im, T, K); im.convert('RGB').save(os.path.join(A.D, nom))
