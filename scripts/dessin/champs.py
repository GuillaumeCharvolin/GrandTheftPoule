"""Les champs de l'île : des parcelles en lanières, séparées par des bandes d'herbe où l'on marche ; du blé mûr, du blé vert, du blé coupé et ses bottes.
Tout ce qui y pousse est validé (`moisson.py` : « le champ est vraiment très cool, moi je mettrais plus de blé avec lequel on ne peut pas interagir par terre et un peu moins de couleurs ») : la motte à contour noir se récolte, le blé maigre sans contour se traverse.
Les parcelles et leur état : `plan.PARCELLES`. python3 champs.py : le compte des mottes ; `vides` : que faire d'un champ vide"""
import sys; sys.dont_write_bytecode = True
import functools, math, os, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageFilter
import plan as PL, moisson as MO, sols as SO, salle as SA
from arbres import gam
U = 160; SOMBRE = [MO.PALE[0], gam('7c5a22')[0], gam('a4802e')[0], gam('c8a24a')[0]]; CLAIR = [MO.PALE[0], gam('b08836')[0], gam('d8b44c')[0], gam('f0d880')[0]]      # le blé : la nappe à l'ombre, la nappe au jour
TERRE = np.array(gam('5e3e28 71492e 835a38 a07a50'))[:, :3]; VERT = gam('1f4a1a 2f6a22 4a8a2e 6ea040'); VERT_S = gam('1a3e18 28581e 3c7628 528c34')
NUS = ('coupé', 'jeune', 'jachère')      # sans mottes à faucher
@functools.lru_cache(None)
def sites():
    """les mottes : (x, y, état, numéro), en rangs un peu de travers, loin des bords ; les mêmes quelle que soit la vue"""
    L = []
    for n, (etat, p) in enumerate(PL.PARCELLES):
        r = random.Random(n*77+5); xs, ys = zip(*p); a, b, c, d = min(xs), min(ys), max(xs), max(ys); q = [(x, y) for x, y in p]
        if etat in NUS: continue
        nx = max(1, round((c-a-.3)/.86))
        for j, Y_ in enumerate(rangs(p)):
            for i in range(nx+1):
                x, y = a+.45+(i+(j % 2)*.5)*(c-a-.9)/max(1, nx-.0)+r.uniform(-.09, .09), Y_+r.uniform(-.05, .05)
                if all(PL._dans((x+u, y+v), q) for u, v in ((-.3, 0), (.3, 0), (0, -.3), (0, .16))) and r.random() > .06 and (etat != 'moisson' or bool(debout(p, np.array([[x]]), np.array([[y+.12]]))[0, 0])): L.append((round(x, 2), round(y, 2), etat, len(L)))
    return L
def debout(p, X, Y):
    """la moisson en cours : le blé encore debout (vrai) ; on a commencé par le coin en bas à droite"""
    xs, ys = zip(*p); a, b, c, d = min(xs), min(ys), max(xs), max(ys); u, v = (X-a)/(c-a), (Y-b)/(d-b); t = np.clip((u-.34)/.2, 0, 1); return v < .86-.42*t*t*(3-2*t)+(PL.bruit(X*1., Y*0.+3, .35, 74)-.5)*.12
def rangs(p):
    """les sillons d'une parcelle : on y marche, les mottes y poussent"""
    ys = [y for _, y in p]; b, d = min(ys), max(ys); n = max(1, round((d-b-.5)/.72)); return [b+.55+(j*(d-b-.8)/max(1, n-1) if n > 1 else (d-b-.8)/2) for j in range(n)]
def maigre(im, x, y, r, T):
    """deux à quatre brins, trop peu pour la faux (`moisson.clair`)"""
    px = im.load()
    for k in range(r.randint(2, 4)):
        X, Y, h, d = x+k*3+r.randint(-1, 1), y+r.randint(-1, 2), r.randint(7, 11), r.choice((-1, 0, 1))
        for z in range(h): px[X+(d if z > h*.6 else 0), Y-z] = T[0 if z < 2 else 1]
        for i, j, c in ((0, 0, 2), (0, -1, 2), (0, -2, 3), (0, -3, 3), (1, 0, 1), (1, -1, 3), (1, -2, 2), (-1, -1, 1)): px[X+d+i, Y-h+j] = T[c]
def pied_coupe(im, x, y, r):
    """le chaume : des bouts de tiges coupés net, en rangs"""
    px = im.load(); h = r.randint(3, 5); px[x-1, y+1] = px[x, y+1] = px[x+1, y+1] = MO.hx('4e3220')
    for z in range(h+1): px[x, y-z] = MO.PALE[3 if z == h else 2 if z else 1]
    if r.random() < .5: px[x+2, y] = px[x+2, y-1] = MO.PALE[0]; px[x+2, y-2] = MO.PALE[2]
def sol(s):
    """la terre et le blé qu'on traverse, peints dans le sol"""
    C = s.C; s.champ_ = np.zeros((s.h, s.w), bool); t = s.tuile; n = t(SO.bru(77, 21)); c_ = t(SO.cel(153, 15, .42))+t(SO.cel(154, 7, .42))*.5; M = sites()
    for k_, (etat, p) in enumerate(PL.PARCELLES):
        xs, ys = zip(*p); (x0, y0), (x1, y1) = s.P(min(xs)-.4, min(ys)-.4), s.P(max(xs)+.4, max(ys)+.4); x0, y0, x1, y1 = max(0, int(x0)), max(0, int(y0)), min(s.w, int(x1)), min(s.h, int(y1))
        if x1-x0 < 24 or y1-y0 < 24: continue
        f = np.s_[y0:y1, x0:x1]; m = C.net(p, lis=False)[f]; e = (.5-np.array(Image.fromarray((m*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(20)))/255)*52+n[f]*7      # e < 0 : dedans, en pixels
        if etat in AUTRES: s.champ_[f] |= e < 6; s.S[f][e < 0] = SO.CODE['champ']; s.im[f] = AUTRES[etat](s, s.im[f].copy(), e, n[f], s.gx+x0, s.gy+y0); continue
        q = np.select([e > 0, e > -3, c_[f] > .85, c_[f] < -1.05], [-1, 0, 2, 0], 1); g = q >= 0; s.im[f][g, :3] = TERRE[q[g]]; s.champ_[f] |= e < 6; s.S[f][g] = SO.CODE['champ']
        im = Image.fromarray(s.im[f]).copy(); w, h = im.size; ici = [((X*U-s.gx-x0), (Y*U-s.gy-y0)) for X, Y, _, _ in M if min(xs) <= X <= max(xs) and min(ys) <= Y <= max(ys)]
        pris = np.zeros((h, w), bool)
        for X, Y in ici: a, b = int(X), int(Y); pris[max(0, b-10):max(0, b+9), max(0, a-19):max(0, a+20)] = True
        GX, GY = s.gx+x0, s.gy+y0; L_ = [] if etat in NUS else rangs(p); Yw = (np.arange(h)[:, None]+GY)/U; Xw = (np.arange(w)[None, :]+GX)/U; onde = (PL.bruit(Xw, Xw*0+k_, .8, 71)-.5)*.13      # les sillons ondulent un peu
        creux = np.zeros((h, w)); [creux.__setitem__(np.s_[:], np.maximum(creux, 1-np.abs(Yw-y_-.03-onde)/.085)) for y_ in L_]; tient = debout(p, Xw+Yw*0, Yw+Xw*0) if etat == 'moisson' else None; nappe = PL.bruit(Xw+Yw*0, Yw+Xw*0, 1.1, 72)*.62+PL.bruit(Xw+Yw*0, Yw+Xw*0, .42, 73)*.38      # la lumière passe sur le blé par grandes nappes
        for j in range(GY//5, (GY+h)//5+1):      # du fond vers nous, sur une grille calée sur l'île
            for i in range(GX//8, (GX+w)//8+1):
                r = random.Random(i*7919+j*104729+k_); x, y = i*8+r.randint(-3, 3)+(j % 2)*4-GX, j*5+r.randint(-2, 2)-GY
                if not (14 < x < w-16 and 18 < y < h-6): continue
                v = e[y, x]
                if v > -1:
                    if v < 5 and r.random() < .5: MO.touffe(im, x, y, i*31+j, gam('2a621f 327426 3c822c 4c983a'))
                    elif v < 13 and r.random() < .035: MO.fleur(im, x, y, 'coquelicot', i+j)      # une seule fleur, au bord
                    continue
                fauche = tient is not None and not tient[y, x]
                if not fauche and creux[y, x] > .12+n[f][y, x]*.2 or pris[y, x] or pris[y, min(w-1, x+8)]: r.random() < .22 and MO.paille(im, x, y, i*7+j); continue
                u = r.random()
                if etat == 'coupé' or fauche:
                    if j % 2 == 0 and u < .92: pied_coupe(im, x, y, r)
                    elif u < .13: MO.paille(im, x, y, i*7+j)
                elif u < .88+n[f][y, x]*.1:
                    v = nappe[y, x]+r.uniform(-.05, .05); T = (VERT_S if v < .47 else VERT) if etat == 'vert' else SOMBRE if v < .42 else CLAIR if v > .57 else MO.PALE
                    maigre(im, x, y, r, T if u > .025 else MO.PALE if etat == 'vert' else VERT[:3]+[MO.PALE[3]])
                elif u > .96: MO.touffe(im, x, y, i*13+j)
        s.im[f] = np.array(im)
    if s.champ_.any(): C.roc = C.roc & ~PL.elargi(s.champ_, 34)[s.nat]
def jachere(s, im, e, n, gx, gy):
    """la terre se repose : le trèfle l'a reprise par nappes, l'herbe haute monte en graine, les coquelicots se tiennent ensemble ; on y passe"""
    h, w = e.shape; X, Y = (np.arange(w)[None, :]+gx)/U+np.zeros((h, 1)), (np.arange(h)[:, None]+gy)/U+np.zeros((1, w)); m = PL.bruit(X, Y, .8, 81)*.7+PL.bruit(X, Y, .22, 82)*.3+n*.03; c = PL.bruit(X, Y, .6, 87); pre = np.array(SO.matiere('prairie'))[..., :3]; y_, x_ = np.mgrid[:h, :w]; g = e+PL.bruit(X, Y, .12, 88)*16-8 < -2; im[g, :3] = pre[(y_+gy) % pre.shape[0], (x_+gx) % pre.shape[1]][g]
    o = Image.fromarray(im).copy(); px = o.load(); part = lambda v, a, b: min(1., max(0., (v-a)/(b-a)))      # une nappe s'éclaircit vers son bord, jamais de contour net
    for j in range(gy//6, (gy+h)//6+1):
        for i in range(gx//8, (gx+w)//8+1):
            r = random.Random(i*7919+j*104729+5); x, y = i*8+(j % 2)*4+r.randint(-2, 2)-gx, j*6+r.randint(-2, 2)-gy
            if not (14 < x < w-16 and 18 < y < h-8) or not g[y, x]: continue
            u, v = r.random(), r.random(); T_, C_, H_ = part(m[y, x], .47, .62), part(c[y, x], .56, .74), part(.52-m[y, x], 0, .14)
            if u < T_*.6:      # le trèfle : une boule sur ses feuilles, ou ses feuilles seules
                [px.__setitem__((x+a, y+b), VERT[k]) for a, b, k in ((-1, 1, 0), (0, 1, 0), (1, 1, 0), (2, 1, 0), (-2, 0, 1), (-1, 0, 2), (1, 0, 1), (2, 0, 2), (3, 0, 1), (0, 0, 1))]
                if v < .62: T = TREFLE[v < .13]; [px.__setitem__((x+a, y+b), T[k]) for a, b, k in ((0, -1, 0), (1, -1, 0), (-1, -2, 1), (0, -2, 2), (1, -2, 2), (0, -3, 3), (1, -3, 3))]
                else: px[x, y-1] = px[x+2, y-1] = VERT[3]
            elif u < C_*.36: MO.fleur(o, x, y, 'coquelicot' if v < .9 else 'bleuet', i+j)
            elif v < .25+H_*.6:
                MO.touffe(o, x, y, i*13+j, VERT if v < .5 else VERT_S)
                if v < H_*.3: H = r.randint(9, 13); d = r.choice((-1, 1)); [px.__setitem__((x+(d if z > H*.6 else 0), y-z), VERT[2]) for z in range(H-3)]; [px.__setitem__((x+d+a, y-H+b), MO.PALE[k]) for a, b, k in ((0, 0, 3), (0, 1, 2), (d, 1, 3), (0, 2, 2), (0, 3, 1))]      # montée en graine
    return np.array(o)
TREFLE = [gam('7a3a5e a85a86 d48cb0 f0bcd4'), gam('8e8e70 b4b496 dcdcc0 f6f6e4')]
def jeune(s, im, e, n, gx, gy):
    """le blé qui sort après la récolte : des pousses en rangs, un peu de travers, la terre fraîche entre elles ; c'est le même blé qui sera vert, puis mûr"""
    h, w = e.shape; X, Y = np.arange(w)[None, :]+gx+np.zeros((h, 1)), np.arange(h)[:, None]+gy+np.zeros((1, w)); t_ = s.tuile; c_ = (t_(SO.cel(153, 15, .42))+t_(SO.cel(154, 7, .42))*.5)[gy-s.gy:gy-s.gy+h, gx-s.gx:gx-s.gx+w]; g = e < 0; im[g, :3] = TERRE[np.select([e > -3, c_ > .85, c_ < -1.05], [0, 2, 0], 1)[g]]; nap = PL.bruit(X/U, Y/U, .9, 84); o = Image.fromarray(im).copy(); px = o.load(); pas = 16
    ligne = lambda x, l: l*pas+math.sin(x/61+l*.13)*3.2+math.sin(x/23+1)*1.1
    for l in range(gy//pas-1, (gy+h)//pas+2):
        for x0 in range(gx//7*7, gx+w, 7):
            r = random.Random(x0*31+l*977); x = x0+r.randint(-1, 1)-gx; y = round(ligne(x0, l)-gy)+r.randint(-1, 1)
            if not (12 < x < w-14 and 18 < y < h-6) or e[y, x] > -9 or r.random() < .06: continue
            v = nap[y, x]+r.uniform(-.08, .08); T = VERT_S if v < .45 else VERT; H = r.randint(7, 11); [px.__setitem__((x+a, y+1), tuple(int(q) for q in TERRE[0])) for a in range(-3, 5)]; [px.__setitem__((x+a, y+2), tuple(int(q) for q in TERRE[0])) for a in range(-1, 4)]
            for a, d, z in ((-1, -1, H-3), (1, 1, H-2), (0, r.choice((-1, 0, 1)), H), (2, 1, H-5)):
                for t in range(z): px[x+a+(d if t > z*.45 else 0)+(d if t >= z-1 else 0), y-t] = T[0 if t < 1 else 1 if t < 3 else 3 if t >= z-2 and a != -1 else 2]
    for j in range(gy//9, (gy+h)//9):
        for i in range(gx//9, (gx+w)//9):
            r = random.Random(i*7919+j*104729+9); x, y = i*9+r.randint(-4, 4)-gx, j*9+r.randint(-4, 4)-gy
            if 12 < x < w-14 and 16 < y < h-6 and -1 < e[y, x] < 5 and r.random() < .7: MO.touffe(o, x, y, i*31+j, gam('2a621f 327426 3c822c 4c983a'))
    return np.array(o)
AUTRES = {'jachère': jachere, 'jeune': jeune}
def pousse(s, ok, at):
    """les mottes à couper, les bottes debout dans le blé coupé, l'épouvantail"""
    if s.champ_.any(): ok &= ~PL.elargi(s.champ_, 22)
    for X, Y, etat, g in sites():
        x, y = map(round, s.P(X, Y))
        if -60 < x < s.w+60 and -10 < y < s.h+70: s.mets(y, lambda I, x=x, y=y, e=etat, g=g: (MO.ombre(I, x+4, y, 21, 7), MO.rang(I, [(x, y, MO.motte('jeune' if e == 'vert' else 'mûr', 0., g % 3))])))
    for k_, (etat, p) in enumerate(PL.PARCELLES):
        xs, ys = zip(*p); r = random.Random(k_*13+1); a, b, c, d = min(xs), min(ys), max(xs), max(ys)
        if etat == 'moisson':      # les bottes déjà liées, dans la partie fauchée, le long du blé debout
            for u, v, t in ((.6, .68, (2, 1)), (.83, .62, (1,)), (.78, .88, (3, 2, 1)), (.45, .94, (1,))):
                x, y = map(round, s.P(a+u*(c-a), b+v*(d-b))); -60 < x < s.w+60 and -10 < y < s.h+70 and s.mets(y, lambda I, x=x, y=y, t=t: (MO.ombre(I, x+3, y-2, t[0]*8+4, 6), SA.tas(I, x, y, [SA.botte(q) for q in (1, 4, 8)], t)))
        if etat == 'coupé':
            for j in range(max(1, int((d-b)/.8))):
                for i in range(max(1, int((c-a)/1.15))):
                    x, y = s.P(a+.6+i*1.1+(j % 2)*.35+r.uniform(-.1, .1), b+.65+j*.78+r.uniform(-.1, .1)); x, y, t = round(x), round(y), (3, 2, 1) if (i+j) % 3 == 0 else (2, 1) if (i+j) % 3 == 1 else (1,)
                    if PL._dans(((x+s.gx)/U, (y+s.gy)/U), p) and -60 < x < s.w+60 and -10 < y < s.h+70: s.mets(y, lambda I, x=x, y=y, t=t, j=j: (MO.ombre(I, x+3, y-2, t[0]*8+4, 6), SA.tas(I, x, y, [SA.botte(q) for q in (j, j+3, j+7)], t)))
    for X, Y in PL.EPOUVANTAILS:
        x, y = map(round, s.P(X, Y))
        if -40 < x < s.w+40 and -10 < y < s.h+60: s.mets(y, lambda I, x=x, y=y: MO.epouvantail(I, x, y))
def essai(etat):
    """la même parcelle du village, dans cet état"""
    import monde as M
    PL.PARCELLES[-1] = (etat, PL.PARCELLES[-1][1]); return M.lieu(83.7, 55.28, 86.15, 57.45, []).rend().convert('RGB')
IDEES = [('coupé', "aujourd'hui : le champ vide"), ('moisson', 'A. la moisson en cours'), ('jeune', 'B. le blé qui sort'), ('jachère', 'C. la jachère : la terre se repose')]
def planche():
    """que faire des champs vides (R, 28/12 : « je les trouve un peu moches, tu me proposes des solutions ? ») → art/kit/champs-vides.png"""
    from multiprocessing import Pool
    from base import ART, ecrit
    with Pool(4) as p: L = p.map(essai, [e for e, _ in IDEES])
    w, h = L[0].size; o = Image.new('RGBA', (w*2+10, (h+26)*2+6), (24, 26, 34, 255))
    for k, i in enumerate(L): x, y = k % 2*(w+10), k//2*(h+32); o.paste(i, (x, y+26)); ecrit(o, x+6, y+5, IDEES[k][1], 14)
    o.convert('RGB').save(os.path.join(ART, 'kit', 'champs-vides.png')); print(o.size)
if __name__ == '__main__' and 'vides' in sys.argv: planche()
elif __name__ == '__main__': L = sites(); print(len(L), 'mottes,', sum(q[2] == 'mûr' for q in L), 'mûres')
