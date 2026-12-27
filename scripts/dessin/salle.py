"""Ce que tous les bâtiments partagent, vus de l'intérieur : la pièce (murs, plancher, fenêtres, porte, comptoir), qui passe devant ou derrière quoi, et le rythme du geste.
Un bâtiment = une `Salle`, ses meubles (`pose`), ce qui se dessine à la main par-dessus (`peint`), et ses postes de travail. Il y a plus de postes que de gens : un bâtiment garde de la marge (l'utilisateur, 27/12). Voir `atelier.py`, `moulin.py`."""
import sys; sys.dont_write_bytecode = True
import functools, math, os, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import art_
import numpy as np
from PIL import Image, ImageDraw
import arbres as A, bucheron as B, moisson as MO, outils as O, rochers as R_, meubles as M
from arbres import N, gam
from volumes import solide, pave, taille, tour, rondin, CHENE, CUIR, FONCE, SOL, PIERRE, CREPI, FER, OR, VERT, CENDRE
FOND, HAUT, MUR = 74, 64, 8      # le pied du mur du fond ; sa hauteur ; l'épaisseur des autres murs, dont on ne voit que le dessus
hx = lambda s: gam(s)[0]; DALLE = gam('3a3230 5c5048 7e7062 a08e7a c4b49c'); TERRE = gam('332822 4e3e32 6a5644 846e58 a08a70'); MOELLON = gam('3a3432 5c524c 80746a a4968a c8bcac')      # la pierre du sol et des murs, un peu plus chaude que celle des soubassements
# ─── la pièce ───
def clou_(q):
    x, y = (q['x0']+q['x1'])/2-.5, (q['y0']+q['y1'])/2; l = q['x1']-q['x0'] > q['y1']-q['y0']; return M.clous([q], *([(q['x0']+2, y, q['z1']), (q['x1']-3, y, q['z1'])] if l else [(x, q['y0']+3, q['z1']), (x, q['y1']-2, q['z1'])]), m=FER)[0]
NUIT = False      # le soir : les vitres sont noires, plus de soleil au plancher, le foyer et les lanternes éclairent (`nuit.dedans`)
class Salle:
    """W, H : sa taille ; porte : ses deux bords, en bas ; fenetres, poteaux : où, sur le mur du fond ; comptoir (x0, x1, y), coffre (x, y) ; feux : (x, y, portée) de ce qui éclaire le sol ; tissu, accent : les couleurs du royaume"""
    def __init__(s, W, H, porte, fenetres, poteaux, feux=(), tissu=VERT, accent=OR, stade=1, cote=None, roche=0):
        """cote : une porte dans un mur de côté, ('G' ou 'D', haut, bas), ou une liste (on traverse le bâtiment) ; porte=(W, W) : pas de porte en bas. stade 0 : un camp, des rondins et de la terre ; 1 : du bois, un peu de pierre ; 2 : des murs de pierre, une bordure de dalles ; 3 : tout en dalles, le bois ferré (décidé, 27/12)"""
        s.W, s.H, s.porte, s.fenetres, s.feux, s.tissu, s.accent, s.stade, s.mains, s.cote = W, H, porte, fenetres, feux, tissu, accent, stade, [], cote
        s.L = [pave(0, W, FOND, H+90, -5, 0, *((SOL, 'bois') if stade < 3 else (DALLE, 'maconne')), **(dict(lame=8, long=66) if stade < 3 else dict(h=15, l=31, calme=1)), g=1, dt=s.sol, graine=4)]
        if stade == 0:
            s.L = [pave(0, W, FOND, H+90, -5, 0, TERRE, 'terre', g=1, dt=s.sol, graine=4)]+[rondin(0, W, FOND-4.5, 4+8*k, 4.6, (FONCE, CHENE)[0], 'bois', g=20+k, graine=k*3+2, lame=5) for k in range(8)]+[pave(0, W, FOND-34, FOND, HAUT, HAUT+3, FONCE, g=5, lame=9, sans_ombre=1)]
            for x in poteaux: s.pose(0, [tour(x, FOND-1, 0, HAUT+1, ((0, 6), (HAUT, 5.4)), CHENE, 'uni', g=(q := M.groupe()), dt=lambda A, B: R_.cellules(5, A.shape[1], A.shape[0], 5).round().clip(-1, 0).astype(int)), *[tour(x, FOND-1, z, z+4, ((0, 6.4), (99, 6.4)), M.CORDE, 'osier', g=q, dt=0) for z in (14, 44)]])
            s.murs(); return
        s.L += [pave(0, W, FOND-9, FOND, 0, HAUT, CREPI, 'crepi', g=2, graine=7, dt=1) if stade == 1 else pave(0, W, FOND-9, FOND, 0, HAUT, MOELLON, 'maconne', g=2, h=9, l=21, graine=7, dt=1), *([] if roche else [pave(0, W, FOND-9, FOND+2, 0, 15, PIERRE, 'maconne', g=2, h=8, l=19, graine=11, ombre=1)]), pave(0, W, FOND-30, FOND, HAUT, HAUT+3, FONCE, g=5, lame=9, sans_ombre=1)]
        if roche: s.rocher(roche)
        s.pose(0, M.poutres(0, W, FOND, HAUT, poteaux, bas=not roche)); [s.pose(0, M.fenetre(x, FOND, 24, stade=stade)) for x in fenetres]
        if stade == 2: s.bordure()
        if stade == 3: s.pose(0, M.poteaux_ferres(poteaux, FOND, HAUT))
        s.murs()
    def rocher(s, graine):
        """adossé à la montagne : la roche brute monte derrière le mur du fond, haute aux coins, basse sous les fenêtres, et avance un peu sur le sol ; la maçonnerie finit au-dessus"""
        q = random.Random(graine); W = s.W; X, V, x, v = [], [], -8, 40
        while x < W+40:      # des blocs : un dessus presque plat, puis une cassure
            l = q.uniform(16, 34); X += [x, x+l]; V += [v, v+q.uniform(-4, 4)]; x += l+q.uniform(3, 7); v = min(50, max(24, v+q.choice((-1, 1))*q.uniform(6, 15)))
        u = np.arange(W); h = np.interp(u, X, V)+26*np.maximum(0, 1-np.minimum(u, W-1-u)/26)
        for f in s.fenetres: h = np.minimum(h, 16+np.maximum(0, np.abs(u-f)-21)*2.4)
        h = np.clip(np.round(h), 14, HAUT).astype(int); x = 0; f = dict(m=M.ROCHE, t='roche', graine=graine, g=7)
        while x < W:
            p = 1
            while x+p < W and h[x+p] == h[x]: p += 1
            z = int(h[x]); s.L += [pave(x, x+p, FOND-1, FOND+.4, 0, z, dt=1, **f), pave(x, x+p, FOND-1, FOND+.5, z-2, z, dt=2, **f), pave(x, x+p, FOND-1, FOND+.6, 0, 3, dt=-1, **f)]; x += p
    def cotes(s): c = getattr(s, 'cote', None); return sorted(c if isinstance(c, list) else [c] if c else [], key=lambda q: q[0] == 'D')      # les portes de côté, la gauche d'abord
    def murs(s):
        W, H, porte, stade = s.W, s.H, s.porte, s.stade
        L = [(0, MUR, FOND-8, H+90), (W-MUR, W, FOND-8, H+90), (0, porte[0], H+HAUT-9, H+90), (porte[1], W, H+HAUT-9, H+90)]
        for q, y0, y1 in s.cotes()[::-1]:      # le mur s'interrompt ; au-dessus du passage, on voit la tranche du mur
            k = 'GD'.index(q); a, b = L[k][:2]; L[k:k+1] = [(a, b, FOND-8, y0+HAUT), (a, b, y1+HAUT, H+90)]
            s.L += [pave(a, b, y0+HAUT-3, y0+HAUT, HAUT-13, HAUT-.02, *((FONCE, 'bois') if stade < 2 else (PIERRE, 'maconne')), g=5, pied=999, sans_ombre=1, dt=-1), pave(a, b, y0, y1, 0, .6, PIERRE if stade else FONCE, 'maconne' if stade else 'bois', g=1, pied=0, dt=1, h=11, l=30)]
        for a, b, c, e in L:      # les murs coupés : leur dessus
            if b <= a: continue
            v = b-a == MUR; s.L.append(pave(a, b, c, e, HAUT-1, HAUT, *((FONCE, 'bois') if stade < 2 else (PIERRE, 'maconne')), **(dict(lame=5, axe='y' if v else 'x', dt=-1) if stade < 2 else dict(h=15 if v else 9, l=60 if v else 19, dt=-1, graine=int(a) % 9+3)), g=5, pied=999, sans_ombre=1))
            if stade == 3:      # les agrafes de fer, une par travée
                for u in [c+60, (c+H+HAUT)/2+20] if v else [q for q in range(66, W-40, 116) if a+12 < q < b-24]:
                    if u+11 < e or not v: s.L.append(clou_(pave(*((a+2, b-2, u, u+11) if v else (u, u+13, H+HAUT-6, H+HAUT-2)), HAUT-1, HAUT+.5, FER, 'uni', g=6, pied=999, sans_ombre=1, dt=-2)))
    def sol(s, X, Y):
        """le soleil des fenêtres au plancher (il vient d'en haut à droite), et des taches"""
        d = np.zeros(X.shape, int); h, w = X.shape; C = R_.cellules(8, w, h, 21, .4)+R_.cellules(9, w, h, 9, .4)*.5; d += np.where(C > 1.15, 1, np.where(C < -1.1, -1, 0))
        for x in () if NUIT else s.fenetres:
            for a in (-13, 2):
                for c, e in ((8, 27), (31, 50)): y = Y-FOND; d[(y > c) & (y < e) & (X+y*.55 > x+a) & (X+y*.55 < x+a+11)] = 3
        return d
    def tablee(self, u, v, stade=1, l=35):
        """une table et ses deux bancs, la même dans toutes les pièces : assez large pour que ce qu'on y pose ne touche jamais son bord (quatre places, à 13 pixels du milieu)"""
        R = lambda L: M.renforce(L, stade); self.pose(v-26, R(M.banc(u-l+4, u+l-4, v-26))); self.pose(v, R(M.table(u-l, u+l, v, 20))); self.pose(v+14, R(M.banc(u-l+4, u+l-4, v+14)))
    def pose(s, y, formes): [f.setdefault('pied', y) for f in formes]; s.L.extend(formes)      # y : le pied au sol
    def peint(s, f, y=None): s.mains.append((f, y))      # f(im, sol) dessine à la main, dans l'ordre ; y : son pied (None : c'est du sol, ou c'est posé sur un meuble) ; sol[y, x] : on est sur le plancher
    def ombre(s, x, y, l, h=7):
        """l'ombre ronde sous un meuble à pieds, seulement sur le plancher"""
        def f(im, sol):
            b = Image.new('L', im.size, 0); ImageDraw.Draw(b).ellipse((x-l//2, y-h//2, x+l//2, y+h//2), fill=80); im.paste(Image.alpha_composite(im, Image.new('RGBA', im.size, (0, 0, 0, 80))), (0, 0), Image.fromarray(((np.array(b) > 0) & sol).astype(np.uint8)*255))
        s.peint(f)
    def dalles(s, x0, x1, y0, y1, graine=12):
        """un dallage de pierre dans le plancher : jamais bord à bord avec les lames (l'utilisateur, 27/12 : « trop brut ») ; un rang de bordure en pierres longues, puis une lisse de bois encastrée, chevillée aux coins"""
        P = lambda a, b, c, e, z, m, t='uni', dt=0, **k: s.L.append(pave(a, b, c, e, 0, z+.6*(s.stade == 2), m, t, g=1, dt=dt, pied=0, **k)); haut = y0 <= FOND; b, l = 6, 5; Y = y0-(0 if haut else b+l); X0, X1, Y1 = x0-b-l, x1+b+l, y1+b+l
        P(X0-1, X1+1, Y-(not haut), Y1+1, .05, FONCE, dt=-3); P(X0, X1, Y, Y1, .1, FONCE, 'bois', -1, graine=5)      # le creux, puis la lisse
        [P(a, a+l, Y, Y1, .15, FONCE, 'bois', -1, axe='y', graine=6) for a in (X0, X1-l)]; P(X0, X1, Y1-l, Y1-l+1, .2, FONCE, dt=1); [P(a, a+1, Y, Y1-l, .2, FONCE, dt=0) for a in (X0, X1-1)]
        [P(a, a+2, c, c+2, .3, CHENE, dt=1) for a in (X0+2, X1-4) for c in ([] if haut else [Y+2])+[Y1-4]]
        P(x0-b-1, x1+b+1, Y+(0 if haut else l-1), y1+b+1, .3, PIERRE, dt=-4)      # le joint, la bordure, les dalles
        P(x0-b, x1+b, y1, y1+b, .4, PIERRE, 'maconne', 1, h=60, l=27, graine=graine+3); [P(a, a+b, Y+(0 if haut else l), y1+b, .45, PIERRE, 'maconne', 1, h=19, l=60, graine=graine+c) for c, a in ((5, x0-b), (6, x1))]
        P(x0, x1, y0, y1, .5, PIERRE, 'maconne', 0, h=11, l=21, graine=graine); P(x0, x1, y1-1, y1, .55, PIERRE, dt=-3); [P(a, a+1, Y, y1, .55, PIERRE, dt=-3) for a in (x0, x1-1)]
    def bordure(s, l=13):
        """au stade 2 : un rang de dalles le long des murs, une lisse de bois, et le plancher au milieu"""
        P = lambda a, b, c, e, z, m, t='uni', dt=0, **k: s.L.append(pave(a, b, c, e, 0, z, m, t, g=1, dt=dt, pied=0, **k)); X0, X1, Y0, Y1 = MUR, s.W-MUR, FOND, s.H-9
        for a, b, c, e, k in ((X0, X1, Y0, Y0+l, 3), (X0, X0+l, Y0, Y1+9, 4), (X1-l, X1, Y0, Y1+9, 5), (X0, X1, Y1-l+4, Y1+60, 6)): v = b-a == l; P(a, b, c, e, .3+k*.01, DALLE, 'maconne', 0, h=17 if v else l, l=70 if v else 29, graine=k+8)
        q = [(X0+l, X1-l, Y0+l), (X0+l, X1-l, Y1-l)]
        for a, b, c in q: P(a-1, b+1, c-1, c+5, .4, FONCE, dt=-3); P(a, b, c, c+4, .5, FONCE, 'bois', -1, graine=5); P(a, b, c+3, c+4, .52, FONCE, dt=1)
        for a in (X0+l, X1-l-4): P(a-1, a+5, Y0+l, Y1-l+4, .45, FONCE, dt=-3); P(a, a+4, Y0+l, Y1-l+4, .55, FONCE, 'bois', -1, axe='y', graine=6); P(a, a+1, Y0+l+4, Y1-l, .57, FONCE, dt=0)
    def descente(s, l=46):
        """à l'étage, à la place de la porte : la trémie et les marches qui redescendent ; on y arrive par `meubles.escalier`, qui monte vers le fond : d'un étage à l'autre, on marche toujours dans le même sens"""
        a, b = s.porte; y = s.H-l; s.L.append(pave(a, b, y, s.H+90, .2, .4, M.NOIR, 'uni', g=1, pied=0, dt=-9)); T = CHENE if s.stade < 3 else PIERRE
        def f(im, sol):
            d = ImageDraw.Draw(im)
            for k in range(6): v = y+1+k*8; c = [T[max(0, i-k)] for i in (4, 3, 2)]; d.rectangle((a+3, v, b-4, v+4), fill=c[1]); d.line((a+3, v, b-4, v), fill=c[0]); d.rectangle((a+3, v+5, b-4, v+7), fill=T[0] if k < 4 else N)
        s.peint(f); g = M.groupe()
        for x in (a-3, b): s.pose(s.H-6, [pave(x, x+3, y, s.H-6, 15, 18, CHENE, axe='y', g=g, dt=1)]+[pave(x, x+3, v, v+3, 0, 20 if k in (0, 3) else 15, FONCE, axe='z', g=g, dt=1) for k, v in enumerate((y, y+12, y+25, s.H-9))])
    def tapis(s):
        for c, y0, y1 in s.cotes():
            a = MUR+3 if c == 'G' else s.W-MUR-18; q = M.groupe(); s.L += [pave(a+i, a+15-i, y0-5+i, y1+5-i, .2*i, .6+.2*i, m, 'uni', g=q, pied=1, dt=d) for i, m, d in ((0, s.tissu, 0), (2, s.accent, -1), (4, s.tissu, 0))]
        if s.porte[0] >= s.porte[1]: return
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
        if NUIT: import nuit; im = nuit.dedans(im, s.feux, FOND)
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
    im = im.resize((im.width*K, im.height*K), 0); A.ecrit(im, T, K); im.convert('RGB').save(art_(nom))
def lance(nom, image, cycle, cadre=None, autres={}, soir={}):
    """la ligne de commande d'un bâtiment : rien -> le film de chaque stade (nom.gif, nom-2.gif, nom-3.gif) ; `cycle` -> la planche du geste ; `vue <png> <t> <stade>` ; `geste <png> <k> <t,...>` : le geste du poste k, image par image ; `autres` : les films des autres royaumes, {nom: (stade, royaume)}, faits avec les stades, ou seuls par `autres`"""
    global NUIT
    v = sys.argv[1:]; grand = lambda a, k: a.resize((a.width*k, a.height*k), 0)
    if 'nuit' in v:      # `nuit` : les films du soir ; `nuit vue <png> <t> <nom>`
        NUIT = True
        if 'vue' in v: grand(image(int(v[3]), *soir[v[4]]), 3).convert('RGB').save(v[2])
        else:
            for n, a in soir.items():
                if len(v) < 2 or n in v: grand(image(0, *a), 2).convert('RGB').save(art_(f'{n}.png')) if nom == 'maison' else O.gif(n+'.gif', [grand(image(t, *a), 2) for t in range(L_)], 50, 18)      # une maison endormie ne bouge pas : une image suffit
        return
    if 'vue' in v: grand(image(int(v[2]), int((v+[1])[3])), 3).convert('RGB').save(v[1])
    elif 'geste' in v:
        T = [int(q) for q in v[3].split(',')]; f, a, b = cadre(int(v[2])); w, h = 104, 92; W = Image.new('RGBA', (w*5, h*((len(T)+4)//5))); [W.alpha_composite(f(t).crop((a, b-4, a+w, b-4+h)), (j % 5*w, j//5*h)) for j, t in enumerate(T)]; grand(W, 3).convert('RGB').save(v[1])
    elif 'cycle' in v: cycle()
    else:
        F = {nom+('' if e == 1 else f'-{e}'): (e,) for e in (1, 2, 3)}; F = {n: a for n, a in F.items() if not v or v[0] == str(a[0])}
        if not v or 'autres' in v: F.update(autres)
        for n, a in F.items(): O.gif(n+'.gif', [grand(image(t, *a), 2) for t in range(L_)], 50, 18)
