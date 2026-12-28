"""Les antres des monstres : un amas de rochers, une gueule noire au ras du sol, des dents de pierre, des os devant, des yeux au fond.
L'antre énervé, à l'est du port, est plus grand et rougeoie. python3 antre.py <png>"""
import sys; sys.dont_write_bytecode = True
import functools, os, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw
import rochers as R_
W, H, CX, SOL = 380, 300, 190, 254
B = R_.bloc; NOIR = (8, 8, 16); OS = [(58, 46, 40), (150, 134, 108), (206, 192, 160), (244, 236, 212)]
def cale(m, dy, dx): return np.roll(m, (dy, dx), (0, 1))
def os_(a, x, y, dessin):
    T = {'#': OS[0], '1': OS[1], '2': OS[2], '3': OS[3]}
    for j, l in enumerate(dessin):
        for i, c in enumerate(l):
            if c in T and 0 <= y+j < H and 0 <= x+i < W: a[y+j, x+i] = (*T[c], 255)
CRANE = ('..#####..', '.#22333#.', '#2223333#', '#2##3##3#', '#1##2##2#', '.#12#22#.', '..#1212#.', '..#####..')
FEMUR = ('.##......##.', '#23#....#33#', '#122######2#.', '.#222222223#.', '#11########1#', '#2#......#2#.', '.#........#..')
COTES = ('.#..#..#..#...', '#3##3##3##3#..', '#2##2##2##2#..', '#2##2##2##2##.', '.#1##1##1##12#', '..#22222222#..', '...########...')
def antre(g=0, grand=False):
    r = random.Random(g*7+3); k = 1.55 if grand else 1.; l, h = 27*k, 36*k; bl = [B(-44*k, -20*k, 62*k, 34*k, 70*k, 301+g, .12, .86, irr=.8), B(42*k, -18*k, 58*k, 32*k, 58*k, 311+g, .12, .86, irr=.8), B(2*k, -34*k, 80*k, 30*k, 84*k, 321+g, .14, .86, irr=.8)]
    if grand: bl += [B(-92*k, -8, 44*k, 26*k, 34*k, 331+g, .1, .88, irr=.8), B(88*k, -8, 42*k, 26*k, 28*k, 341+g, .1, .88, irr=.8)]
    im = R_.rocher(bl, 300+g, mousse=.05, taille=(W, H, CX, SOL), calme=True); a = np.array(im); roc = a[..., 3] == 255; ROC = np.array([list(c)[:3] for c in R_.ROC]).astype(int); Y, X = np.mgrid[:H, :W]
    x0 = CX-2; bas = int(np.median([np.nonzero(roc[:, x])[0].max() for x in range(int(x0-l*.7), int(x0+l*.7)+1)])); vide = (np.abs(X-x0) < l*1.05) & (Y > bas); a[vide] = 0; roc &= ~vide; n = 14; P = [(x0-l, bas+1)]      # la gueule : un arc cassé, de travers
    for i in range(n+1): t = i/n*np.pi; P.append((x0-np.cos(t)*l*(1+r.uniform(-.06, .06)), bas-h*np.sin(t)**.72*(1+r.uniform(-.07, .07))-2))
    P.append((x0+l, bas+1)); m = Image.new('L', (W, H)); ImageDraw.Draw(m).polygon(P, fill=255); F = (np.array(m) > 0) & roc
    a[F] = (*NOIR, 255); p = np.array(m.copy()); q = F & ~(cale(F, 0, 6) & cale(F, 3, 3)); a[q, :3] = ROC[0]*.95; q = F & ~(cale(F, 0, 3) & cale(F, 2, 1)); a[q, :3] = ROC[1]*.95; sol_ = F & (Y > bas-5*k); a[sol_ & ~q, :3] = (24, 18, 22)      # la paroi de gauche prend le jour ; au fond, rien
    if grand:      # il rougeoie : la braise vient du fond
        import matiere as MT
        n_ = MT.bruit(H, W, 77, 9, 13)-.5; d = np.hypot((X-x0)/l, (Y-bas)/h)+n_*.34; a[F & (d < .98), :3] = (36, 8, 16); a[F & (d < .72), :3] = (74, 14, 18); a[F & (d < .48), :3] = (124, 28, 18); a[F & (d < .26), :3] = (188, 62, 24)
        R3 = np.array([(34, 10, 18), (84, 26, 30), (136, 46, 40), (186, 78, 54), (222, 122, 78)]); g1 = a[..., :3].astype(int).sum(-1); t_ = np.clip(np.searchsorted(ROC.sum(-1)[1:]-24, g1), 0, 4); lar = 3+2*(np.sin(X*.19)+np.sin(Y*.23+1) > .3)      # l'arête de la gueule prend le rouge, rien d'autre
        for k_ in range(1, 6): z = roc & ~F & (cale(F, -k_, 0) | cale(F, 0, k_) | cale(F, 0, -k_) | cale(F, -k_, k_) | cale(F, -k_, -k_)) & (k_ <= lar); a[z, :3] = R3[t_][z]
    # les dents : des pointes de pierre, en haut, et deux en bas ; la même roche que le reste (quatre tons, des anneaux, une fente), et la braise les rougit du côté du trou (R, 28/12)
    def dent(D, xt, demi, y0, y1, g_):
        """D : ses pixels ; xt : son axe ; demi : sa demi-largeur au pied ; y0, y1 : de son pied à sa pointe"""
        q = np.clip((Y-y0)/(y1-y0), 0, 1); u = (X-xt)/np.maximum(1.5, demi*(1-q)+1); t_ = np.where(u < -.45, 1, np.where(u > .62, 4, np.where(u > .08, 3, 2))); an = np.sin((Y+np.round(u*1.6))*.82+g_)+np.sin(Y*.37+g_*2); t_ = np.where(an > 1.15, t_-1, np.where((an < -1.2) & (u > -.2), t_+1, t_)); t_ = np.where((np.abs(X-xt-1.5*np.sin(Y*.4+g_)) < .6) & (q < .55) & (demi > 5), 1, t_); t_ = np.clip(t_, 1, 4); a[D, :3] = ROC[t_][D]; a[D, 3] = 255
        if grand:
            vers = np.sign(x0-xt)*u; m_ = D & ((vers > .3+.18*np.sin(Y*.5+g_)) | (q < .16+.05*np.sin(X*.9+g_))); a[m_, :3] = np.array([(34, 10, 18), (84, 26, 30), (136, 46, 40), (186, 78, 54), (222, 122, 78)])[t_][m_]
    for u, long, w in ((-.62, .34, 5), (-.18, .46, 6), (.28, .4, 6), (.66, .3, 5)):
        xt = x0+u*l; yt = int(np.nonzero(F[:, int(xt)])[0].min()); c = Image.new('L', (W, H)); ImageDraw.Draw(c).polygon([(xt-w*k*.8, yt-3), (xt+w*k*.8, yt-3), (xt+r.uniform(-2, 2), yt+h*long)], fill=255); D = np.array(c) > 0; D &= cale(F, -4, 0) | F; o = (cale(D, 0, 1) | cale(D, 0, -1) | cale(D, 1, 0)) & ~D & F; a[o, :3] = NOIR; dent(D, xt, w*k*.8, yt-3, yt+h*long, u*9+g)
    for u, long in ((-.8, .3), (.82, .26)):
        xt = x0+u*l; c = Image.new('L', (W, H)); ImageDraw.Draw(c).polygon([(xt-6*k, bas+3), (xt+6*k, bas+3), (xt-u*3, bas-h*long)], fill=255); D = np.array(c) > 0; o = (cale(D, 0, 1) | cale(D, 0, -1) | cale(D, -1, 0) | cale(D, 1, 0)) & ~D; a[o] = (*NOIR, 255); dent(D, xt, 6*k, bas+3, bas-h*long, u*7+g)
    b = F & ~(cale(F, 0, 1) & cale(F, 0, -1) & cale(F, 1, 0)); b &= roc | F; a[b & (a[..., :3].sum(-1) < 330), :3] = NOIR
    for ex, ey in (((-9, .4), (10, .52), (1, .68)) if grand else ((r.choice((-6, 5)), .42),)):      # les yeux
        x, y = int(x0+ex*k), int(bas-h*ey)
        for i in (-3, 3):
            for dx, dy, c in ((0, 0, (255, 74, 40)), (1, 0, (255, 176, 96)), (0, 1, (170, 22, 22)), (1, 1, (220, 40, 30))): a[y+dy+(0 if i > 0 else 0), x+i+dx, :3] = c
    # les os, devant : personne ne les a enterrés
    L = [(CRANE, -l-14, 7), (FEMUR, l*.2, 11), (COTES, l+4, 9)] if not grand else [(CRANE, -l-22, 8), (FEMUR, -l*.55, 16), (COTES, l*.35, 12), (CRANE, l+12, 15), (FEMUR, l+30, 5)]
    for d_, dx, dy in L[g % 2 if not grand else 0:]: os_(a, int(x0+dx), int(bas+dy-4), d_)
    # la terre piétinée devant l'entrée
    s = np.zeros((H, W, 4), np.uint8); e = ((X-x0)/(l*1.75))**2+((Y-bas-7)/(15*k))**2+np.sin(X*.31+g)*.09+np.sin(X*.83)*.05+np.sin(Y*.9+X*.2)*.05; s[e < 1] = (92, 70, 50, 255); s[(e < 1) & (np.sin(X*.7+Y*2.1)+np.sin(X*.23-Y) > 1.25)] = (70, 52, 38, 255); s[(e < 1) & (np.sin(X*.43-Y*1.7)+np.sin(X*.19+Y*.6) > 1.45)] = (120, 94, 66, 255); s[(e >= 1) & (e < 1.12) & (np.sin(X*1.3)+np.sin(X*.37+1) > .2)] = (62, 58, 34, 255)
    if grand: g_ = (e < .5) & (Y > bas-2); s[g_, :3] = np.clip(s[g_, :3]*np.array((1.3, .72, .7)), 0, 255).astype(np.uint8)
    t = a[..., 3] > 0; s[t] = a[t]; return Image.fromarray(s), CX, SOL
@functools.lru_cache(None)
def piece(g=0, grand=False): return antre(g, grand)
if __name__ == '__main__':
    o = Image.new('RGB', (W*3, H), (44, 104, 34)); [o.paste(piece(*q)[0], (W*i, 0), piece(*q)[0]) for i, q in enumerate(((0, False), (1, False), (0, True)))]; o.resize((o.width*2, o.height*2), 0).crop((160, 0, 2280, 600)).save(sys.argv[1])
