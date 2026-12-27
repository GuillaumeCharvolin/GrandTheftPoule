"""Tous les bâtiments à terre, vus du dehors (la boîte à outils : `facades.py`). `BATIMENTS[nom](stade, pays, var)` donne l'image, son ombre, et le point du pied de la façade.
Les navires du port : `flotte.py`. python3 village.py <png> <nom:stade:pays[:var]> … ; sans rien : les planches."""
import sys; sys.dont_write_bytecode = True
import functools, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from facades import *
from volumes import NOIR, hasard
from meubles import BRAISE

def maison(stade=1, pays='plaines', var=0):
    """var : 0, la porte à gauche ; 1, à droite ; 2, le pignon vers la rue. Chaque royaume a son petit quelque chose : des fleurs, un tas de bûches, un filet"""
    w, h, D, T = 34+8*stade, 42, 42, PAYS[pays]['tissu']; s = 1 if var == 1 else -1; F = lambda x, z=16, **k: fenetre(x, z, stade=stade, T=T, **k); pe = []
    if var == 2:
        w -= 6; X = [0]; L = murs(-w, w, h, D+6, pays, stade, sauf=[(0, 9)])+pignon(-w, w, D+6, h, pays, stade=stade)+porte(0, stade=stade)+fenetre(0, h+4, w=11, h=11, stade=stade, volets=False)+cheminee(w-13, -34, h, h+44, pays, stade); f = [s*(w/2+6)] if stade == 1 else [-w/2-7, w/2+7]
        L += sum((F(x, volets=False) for x in f), [])
    else:
        d = s*(w-19); f = [-s*(w-24)] if stade == 1 else [-s*(w-33)] if stade == 2 else [-s*2, -s*(w-18)]; L = murs(-w, w, h, D, pays, stade, sauf=[(d, 9)])+toit(-w, w, D, h, pays, stade=stade)+porte(d, stade=stade)+cheminee(-s*(w-13), -27, h, h+49, pays, stade); L += sum((F(x, volets=stade > 1, w=(13, 24, 15)[stade-1]) for x in f), [])
    if pays == 'plaines': L += sum((jardiniere(x, 18) for x in f), []); pe += [lambda im, ox, oy, x=x: fleurs(im, round(ox+x), oy-5, 18, g=int(x)) for x in f]
    if pays == 'montagnes': x = -s*(w+6); L += [buche(x+(a-1)*8+4*(r % 2)*1, 4+7*r, 4, -6, 6, CHENE, g=groupe(), graine=a+r) for r in range(3) for a in range(3-r)]
    if pays == 'port' and var != 2: a = round(min(f)-15 if s > 0 else max(f)-2); pe.append(lambda im, ox, oy: None)
    L += lanterne_(s*(w-19)+14*(-s) if var != 2 else 14, 26, stade) if stade == 3 else []
    return rends(L, 2*w+60, 230, peint=pe)
def lanterne_(x, z, stade=1): return M.lanterne(x, 2, z)
def outilleur(stade=1, pays='plaines', var=0):
    """la forge s'ouvre sur la rue, sous un auvent : l'enclume est dehors ; une grosse cheminée de brique"""
    w, h, D = 52+12*stade, 44, 46; T = PAYS[pays]['tissu']; a = w-50; L = murs(-w, w, h, D, pays, stade, sauf=[(-w+24, 9), (w-26, 20)])+toit(-w, w, D, h, pays, stade=stade)+porte(-w+24, stade=stade)+cheminee(w-24, -20, h, h+66, 'plaines', stade, w=24)+enseigne(-w+51, 15)
    L += [pave(a+4, w-6, 0, .8, 2, 34, NOIR, 'uni', g=groupe(), dt=-1)]+porche(a, w+2, 0, 13, 33, pays, h=9, stade=stade); q = groupe(); x = w-24      # l'enclume sur son billot
    L += [tour(x, 15, 0, 9, ((0, 7), (9, 6.4)), CHENE, 'cernes' if 0 else 'douves', g=groupe()), pave(x-5, x+5, 12, 18, 9, 12, FER, 'uni', g=q, dt=0), pave(x-9, x+8, 12, 18, 12, 17, FER, 'fer', g=q, dt=1), pave(x-13, x-9, 13.5, 16.5, 13, 16.4, FER, 'uni', g=q, dt=1)]
    if stade > 1: L += fenetre(-w+76, 16, stade=stade, T=None, volets=False)
    return rends(L, 2*w+50, 190, peint=[lambda im, ox, oy: icone(im, ox-w+52, oy-14, 'marteau')])
def moulin(stade=1, pays='plaines', var=0):
    """le pignon vers la rue, haut comme une grange ; la roue contre le mur, dans son bief"""
    w, h, D = 34+8*stade, 48, 50; dx = -22; L = [q for q in murs(dx-w, dx+w, h, D, pays, stade, sauf=[(dx, 11)])+pignon(dx-w, dx+w, D, h, pays, stade=stade)]+porte(dx, w=22, stade=stade, double=True)+fenetre(dx, h+6, w=12, h=12, stade=stade, volets=False)+enseigne(dx-w+12, 14)
    a = dx+w; L += [pave(a, a+8, -14, -8, 0, 40, FONCE, axe='z', g=groupe(), dt=1), pave(a+54, a+60, -14, -6, 0, 34, PIERRE, 'maconne', h=8, l=12, g=groupe(), dt=1), rondin(a, a+58, -10, 30, 2.4, FONCE, 'bois', g=groupe())]
    b = groupe(); L += [pave(a+2, a+66, 12, 17, 0, 5, PIERRE, 'maconne', h=6, l=13, g=b, dt=1), pave(a+2, a+66, -6, -2, 0, 3, PIERRE, 'maconne', h=6, l=13, g=b, dt=1), pave(a+2, a+66, -2, 12, 0, .2, EAU, 'uni', g=groupe())]
    def f(im, ox, oy): bief(im, ox+a+2, ox+a+66, oy-2, oy+7); roue(im, ox+a+31, oy-26, 25); bief(im, ox+a+6, ox+a+58, oy-1, oy+7, 5); d = im.load(); [d.__setitem__((ox+a+31+i, oy-2+(i*i)//90), EAU[4]) for i in range(-24, 25) if (i*7) % 5]; icone(im, ox+dx-w+13, oy-13, 'epi')
    return rends(L, 2*w+190, 200, peint=[f])
def tissage(stade=1, pays='montagnes', var=0):
    """de grandes fenêtres pour voir son fil ; les étoffes teintes sèchent dehors"""
    w, h, D = 66+12*stade, 46, 46; X = [-w+52+34*k for k in range(1+stade)]; L = murs(-w, w, h, D, pays, stade, sauf=[(-w+20, 9)])+toit(-w, w, D, h, pays, stade=stade)+porte(-w+20, stade=stade)+sum((fenetre(x+4, 14, w=22, h=20, stade=stade, volets=False) for x in X), [])+cheminee(w-14, -28, h, h+52, pays, stade)
    a, b = w+10, w+66; L += [poteau(a, 4, 0, 34, CHENE), poteau(b, 4, 0, 34, CHENE)]+enseigne(w-15, 16)
    return rends(L, 2*w+170, 180, peint=[lambda im, ox, oy: linge(im, ox+a+1, ox+b-2, oy-28, (gam('8c1c14 b83020 d85038 f08060'), M.LAINE_[:4], gam('1c3c80 2c5cb0 5088d8 90b8f0'))), lambda im, ox, oy: icone(im, ox+w-15, oy-16, 'bobine')])
def etage_(w, h1, h2, D, pays, stade, portes, d2=4):
    """deux étages : celui du haut avance un peu, sur ses solives"""
    s2 = min(stade, 2) if pays == 'montagnes' else 1 if stade < 3 else 3; L = murs(-w, w, h1, D, pays, max(2, stade) if stade > 1 else stade, sauf=portes)+murs(-w-1, w+1, h2, D, pays, s2, y=d2, z=h1+2, coin=stade > 1)
    return L+[pave(x, x+3.4, 0, d2+2.4, h1-3, h1+2, FONCE, 'uni', g=groupe(), dt=1) for x in np.arange(-w+2, w-3, 11)]
def taverne(stade=1, pays='plaines', var=0):
    """deux étages, les chambres en haut ; l'enseigne à la chope, un banc et des tonneaux dehors"""
    w, D, T = 60+14*stade, 48, PAYS[pays]['tissu']; h1, h2 = 40, 36; H = h1+h2+2; n = 3+stade; L = etage_(w, h1, h2, D, pays, stade, [(0, 12)])+toit(-w-1, w+1, D, H, pays, y=4, stade=stade)+porte(0, w=22, h=30, stade=stade, double=True)+enseigne(24, 14)
    L += sum((fenetre(-w+17+(2*w-34)*k/(n-1), H-h2+9, y=4, w=13, h=15, stade=stade if pays != 'montagnes' else min(2, stade), T=T, volets=n < 5 or stade > 1 and 0) for k in range(n)), [])+sum((fenetre(x, 14, w=19, h=15, stade=stade, volets=False) for x in ((-w+22, w-20) if stade < 3 else (-w+20, -w+50, w-20))), [])
    L += cheminee(-w+26, -26, H, H+54, pays, stade)+cheminee(w-20, -26, H, H+50, pays, stade)*(stade > 1)+M.tonneau(w+12, 10)+M.tonneau(w+27, 6)+M.banc(-w+8, -w+40, 14)+lanterne_(-18, 26); return rends(L, 2*w+90, 220, peint=[lambda im, ox, oy: icone(im, ox+24, oy-13, 'chope')])
def auberge(stade=2, pays='hors', var=0):
    """le Poney Fringant, au carrefour : un corps à deux étages, un pignon au milieu, la barre où l'on attache les bêtes"""
    w, D, T = 92, 52, PAYS[pays]['tissu']; h1, h2 = 40, 36; H = h1+h2+2; L = etage_(w, h1, h2, D, pays, stade, [(0, 26)])+toit(-w-1, w+1, D, H, pays, y=4, stade=stade); L += murs(-26, 26, H-6, 30, pays, stade, y=12)+pignon(-26, 26, 26, H-6, pays, y=12, stade=stade)+[dict(q, y0=q['y0']+12, y1=q['y1']+12) for q in porte(0, w=22, h=32, stade=stade, double=True)]+fenetre(0, h1+8, y=12, w=17, h=17, stade=stade, T=T, volets=True)+fenetre(0, H+2, y=12, w=10, h=10, stade=stade, volets=False)
    L += sum((fenetre(s*x, H-h2+9, y=4, w=13, h=15, stade=stade, T=T) for s in (-1, 1) for x in (46, 76)), [])+sum((fenetre(s*x, 14, w=19, h=15, stade=stade, volets=False) for s in (-1, 1) for x in (46, 76)), [])+cheminee(-60, -26, H, H+54, pays, stade)+cheminee(60, -26, H, H+54, pays, stade); L += [dict(q, y0=q['y0']+12, y1=q['y1']+12) for q in enseigne(19, 34)]
    L += [poteau(a, 22, 0, 13, CHENE) for a in (46, 88)]+[rondin(43, 91, 20, 12, 1.8, CHENE, 'bois', g=groupe())]+M.banc(-88, -44, 16)+M.tonneau(-104, 8); return rends(L, 300, 240, peint=[lambda im, ox, oy: icone(im, ox+20, oy+12-33, 'poney')])
def caserne(stade=1, pays='plaines', var=0):
    """un corps de garde et sa tour ; la bannière ; les soupiraux à barreaux du cachot"""
    P = PAYS[pays]; w, h, D = 62+14*stade, 46, 50; T, A_ = P['tissu'], P['accent']; a = -w; L = murs(-w+44, w, h, D, pays, stade, sauf=[(-w+68, 9)])+toit(-w+44, w, D, h, pays, stade=stade)+tour_(-w, -w+46, -38, 9, 84+6*stade, stade=stade); L += porte(-w+68, stade=max(2, stade) if stade > 1 else 1)
    L += banniere(-w+23, 78+6*stade, 10, T, A_, w=20, h=40)+meurtriere(-w+23, 9, 18)+sum((soupirail(x, 9 if stade > 1 else 12) for x in ((w-34, w-14) if stade == 1 else (w-60, w-38, w-16))), [])+sum((fenetre(x, 24, w=13, h=12, stade=stade, volets=False) for x in ((w-24,) if stade == 1 else (w-49, w-22))), [])+lanterne_(-w+84, 26); return rends(L, 2*w+50, 210)
def soupirail(x, z=9): g = groupe(); return [pave(x-7, x+7, 1, 2.6, z-7, z+3, PIERRE, 'uni', g=g, dt=2), pave(x-5, x+5, 1, 3, z-5, z+1.4, NOIR, 'uni', g=g, dt=-2)]+[pave(x+i-.6, x+i+.6, 1, 3.6, z-5, z+1.4, FER, 'uni', g=g, dt=1) for i in (-3, 0, 3)]
def halle(stade=2, pays='hors', var=0):
    """la halle de la guilde : on y entre par les côtés ; trois arcades, une bannière par royaume, la balance au fronton"""
    w, D, h = 86, 56, 50; L = murs(-w, w, h, D, pays, stade)+toit(-w, w, D, h, pays, stade=stade)+murs(-30, 30, h+6, 30, pays, stade, y=10)+pignon(-30, 30, 30, h+6, pays, y=10, stade=stade)
    for x, y, (T, A_) in ((-60, 0, (VIOLET, CYAN)), (0, 10, (ROUGE, BLEU)), (60, 0, (VERT, OR))): L += banniere(x, 44 if y == 0 else 46, y+1, T, A_, w=20, h=34)
    L += sum((fenetre(s*x, 14, w=11, h=22, stade=stade, volets=False) for s in (-1, 1) for x in (40, 79)), [])+[pave(-w-9, -w, -30, -4, 0, 2, PIERRE, 'maconne', g=groupe(), dt=1), pave(w, w+9, -30, -4, 0, 2, PIERRE, 'maconne', g=groupe(), dt=1)]; return rends(L, 280, 190, peint=[lambda im, ox, oy: icone(im, ox, oy+10-h-14, 'balance')])
def grange(stade=1, pays='plaines', var=0):
    w, D, h = 48, 60, 46; L = murs(-w, w, h, D, pays, stade, sauf=[(0, 17)])+pignon(-w, w, D, h, pays, stade=stade)+porte(0, w=34, h=38, stade=stade, double=True)+[pave(-8, 8, 0, 1.4, h+8, h+24, NOIR, 'uni', g=(g := groupe()), dt=-1), pave(-10, 10, 0, 3, h+5, h+8, FONCE, g=g, dt=1)]; return rends(L, 190, 200, peint=[lambda im, ox, oy: paille(im, ox, oy-h-8, 8)])
def paille(im, x, y, l): d = im.load(); r = random.Random(4); [d.__setitem__((x+i, y-j), M.BLE[r.choice((1, 2, 2, 3))]) for i in range(-l+1, l-1) for j in range(r.randint(3, 7))]
def guet(stade=2, pays='plaines', var=0):
    """une tour de guet : la plate-forme, son toit, l'échelle"""
    P = PAYS[pays]; H = 92; L = tour_(-19, 19, -36, 0, H, stade=stade, creneaux=False)+[pave(-26, 26, -43, 7, H, H+4, CHENE, lame=5, g=groupe(), dt=1)]+[poteau(x, y, H+4, H+34, FONCE) for x in (-23, 23) for y in (6, -38)]+[pave(-26, 26, y, y+2, H+13, H+16, CHENE, g=groupe(), dt=1) for y in (4, -42)]+toit(-24, 24, 46, H+34, pays, y=5, stade=1, dx=5)
    L += [pave(a, a+2, .5, 2.5, 0, H, CHENE, axe='z', g=(e := groupe()), dt=1) for a in (4, 13)]+[pave(5, 14, 1, 2.4, z, z+1.6, CHENE, g=groupe(), dt=1) for z in range(5, H, 7)]+meurtriere(-9, 0, 30)+meurtriere(-9, 0, 62); return rends(L, 120, 230)
# ─── les sièges du pouvoir ───
def fleche(x, y, l, z, h, m, t='bardeaux', p=None):
    """un toit pointu à quatre pans, sa boule d'or et sa girouette ; (x, y) : le milieu"""
    p = h/l; g = groupe(); return [taille([(p, 0, 1, z+h+p*x), (-p, 0, 1, z+h-p*x), (0, p, 1, z+h+p*y), (0, -p, 1, z+h-p*y), (0, 0, -1, -z)], m, t, g, dt=-1, graine=int(abs(x)) % 5), tour(x, y, z+h-3, z+h+4, ((z+h-3, 1), (z+h, 2.6), (z+h+2, 2.6), (z+h+4, .8)), OR, 'uni', g=groupe(), k_=.8, dt=1), pave(x-.5, x+.5, y-.5, y+.5, z+h+3, z+h+14, FER, 'uni', g=(q := groupe()), dt=1)]
def fanion(im, x, y, T, l=15, s=1):
    d = ImageDraw.Draw(im); P = [(x, y), (x+s*l, y+4), (x, y+8)]; d.polygon(P, fill=T[2], outline=N); d.line((x+s*1, y+2, x+s*(l-6), y+3), fill=T[3])
VERNIS = gam('0c2c1c 144a2c 1f7040 3c9c5c 7cd08c')
def herse(x, y, w, h, stade=3):
    """la grande porte : une voûte de pierre, les pointes de la herse levée, les vantaux ferrés"""
    a, b = x-w/2, x+w/2; e, g, q = groupe(), groupe(), groupe(); L = [pave(c, c+7, y, y+3, k*9, k*9+9, TAILLE, 'uni', g=e, dt=1+(k+j) % 2) for j, c in enumerate((a-7, b)) for k in range(int(h//9)+1)]+[pave(a-8, b+8, y, y+3.6, h, h+9, TAILLE, 'maconne', h=10, l=11, g=e, dt=1), pave(a, b, y, y+.6, 0, h, NOIR, 'uni', g=g, dt=-1)]
    L += [pave(a, b, y, y+1.4, 0, h-9, ACAJOU, axe='z', lame=6, g=g, dt=0), pave(x-.6, x+.6, y, y+2, 0, h-9, NOIR, 'uni', g=g)]+[pave(a, b, y, y+2, c, c+2.6, FER, 'fer', g=g, dt=0) for c in (8, h-20)]+[pave(c, c+2, y, y+2.6, h-12+(k % 2), h, FER, 'uni', g=q, dt=1) for k, c in enumerate(np.arange(a+2, b-2, 5))]+[pave(a, b, y, y+2.4, h-5, h-3, FER, 'uni', g=q, dt=1)]
    return L+[tour(x+s*5, y+2.4, 17, 21, ((17, 2.2), (21, 2.2)), OR, 'uni', g=groupe(), k_=.5, dt=1) for s in (-1, 1)]
def chateau(stade=3, pays='plaines', var=0):
    """la cour du roi : l'enceinte et son châtelet devant, le logis et le donjon derrière"""
    P = PAYS[pays]; T, A_ = P['tissu'], P['accent']; L = []
    L += [pave(-84, 84, -120, -74, 0, 118, TAILLE, 'maconne', h=11, l=23, calme=1, g=groupe(), dt=1, graine=9)]; c = -69+118+4
    L += [taille([(0, 1, 1, c), (0, -1, 1, c+194), (1, 0, 0, 90), (-1, 0, 0, 90), (0, 1, 0, -69), (0, -1, 0, 125), (0, 0, -1, -117)], VERNIS, 'bardeaux', groupe(), dt=-1, graine=6), pave(-91, 91, -99, -95, 143, 149, OR, 'uni', g=groupe(), dt=0)]
    for x in (-64, -40, 40, 64): L += fenetre(x, 84, y=-74, w=13, h=19, stade=3, volets=False)
    L += tour_(-24, 24, -130, -66, 158, stade=3, socle=False)+fleche(0, -98, 20, 164, 34, VERNIS)+banniere(0, 150, -65, T, A_, w=22, h=46)
    for x in (-58, 58): L += cheminee(x, -92, 118, 164, pays, 3)
    L += tour_(-138, 138, -26, -4, 50, stade=3); L = [q for q in L]
    for s in (-1, 1): x = s*140; L += tour_(x-22, x+22, -44, 6, 92, stade=3)+fleche(x, -19, 23, 100, 40, VERNIS)+meurtriere(x, 6, 50)+meurtriere(x, 6, 20)
    L += tour_(-38, 38, -34, 6, 72, stade=3)+herse(0, 6, 30, 42)+banniere(-28, 64, 7, T, A_, w=14, h=40)+banniere(28, 64, 7, T, A_, w=14, h=40)+[pave(-20, 20, 6, 22, 0, 1.6, CHENE, 'bois', axe='x', lame=5, g=groupe(), dt=0)]
    for s in (-1, 1): L += meurtriere(s*62, -4, 22)+meurtriere(s*96, -4, 22)
    return rends(L, 360, 350, bas=40, peint=[lambda im, ox, oy: [fanion(im, ox+x+1, oy+y, A_) for x, y in ((0, -98-164-34-14), (-140, -19-100-40-14), (140, -19-100-40-14))]])
ROC = gam('2a2a30 46464e 66666e 8a8a90 b4b4b4')
def falaise(x0, x1, h, y=0, graine=5, ondule=10, D=40, trous=(), m=None, bouts=True, g=77):
    """une paroi de montagne : des pans de roche inclinés, chacun avec sa lumière ; trous : (a, b) où elle est droite et avancée ; bouts : elle s'arrondit et s'abaisse aux deux bouts"""
    r = hasard(graine); K = {x0, x1}; x, i = x0, 0
    while x < x1-12: K.add(round(x)); x += 11+r[i, 9]*19; i += 1
    for u, v in trous: K = {k for k in K if not u-13 < k < v+13 or k in (x0, x1)} | {u, v}
    K = sorted(K); P = []
    for i, k in enumerate(K):
        v, z = y+(r[i, 1]-.5)*ondule*1.6, h+(r[i, 2]-.5)*ondule*2.4
        if any(u <= k <= w for u, w in trous): v = y
        if bouts: e = min(k-x0, x1-k); v -= max(0, 1-e/26)**1.5*20; z -= max(0, 1-e/38)**1.6*h*.6
        P.append((k, v, z))
    L = []
    for (a, v0, z0), (b, v1, z1) in zip(P, P[1:]):
        pv, pz = (v1-v0)/(b-a), (z1-z0)/(b-a); fr = 0 if any(u <= a and b <= w for u, w in trous) else .07; nrm = lambda *q: tuple(np.array(q)/np.linalg.norm(q[:3]))      # la face, son arête abattue, le dessus
        L.append(taille([nrm(-pv, 1, fr, v0-pv*a), nrm(-pv-pz*.5, 1, .8, v0-pv*a+(z0-pz*a)*.8-5-0*pz), nrm(-pz, .12, 1, z0-pz*a+.12*v0), (1, 0, 0, b), (-1, 0, 0, -a), (0, -1, 0, D-y), (0, 0, -1, 0)], m or ROC, 'roche', g, l=24, h=19, dt=1, graine=3))
    return L
def donjon(stade=3, pays='montagnes', var=0):
    """la salle du trône, creusée dans la montagne : on ne voit que sa porte, taillée dans la falaise"""
    P = PAYS[pays]; T, A_ = P['tissu'], P['accent']; L = falaise(-150, 150, 138, y=-6, trous=[(-70, 70)], graine=7, D=30)
    L += [pave(-66, 66, -20, 0, 0, 104, TAILLE, 'maconne', h=13, l=27, calme=1, g=groupe(), dt=1, graine=4), pave(-72, 72, -20, 5, 100, 112, TAILLE, 'maconne', h=14, l=31, calme=1, g=groupe(), dt=1, graine=5)]; g = groupe()
    L += [taille([(.42, 0, 1, 142), (-.42, 0, 1, 142), (0, 1, 0, 4), (0, -1, 0, 18), (0, 0, -1, -112)], TAILLE, 'maconne', g, h=11, l=21, calme=1, dt=1), taille([(.42, 0, 1, 146), (-.42, 0, 1, 146), (.0, 1, 0, 6), (0, -1, 0, 18), (0, 0, -1, -112), (-.42, 0, -1, -140) if 0 else (0, 0, 1, 146)], TAILLE, 'uni', groupe(), dt=1)][:1]
    for x in (-50, 50): L += [dict(q) for q in M.colonne(x, 12, r=9, h=100)]
    L += herse(0, 0, 40, 60)+banniere(-31, 90, 2, T, A_, w=15, h=52)+banniere(31, 90, 2, T, A_, w=15, h=52); L += [pave(-60+6*k, 60-6*k, 0, 26-6*k, 2*k, 2*k+2, PIERRE, 'maconne', h=12, l=27, g=groupe(), dt=1, graine=k+3) for k in range(3)] and [pave(-34+4*k, 34-4*k, 0, 22-5*k, 2*k, 2*k+2, PIERRE, 'maconne', h=12, l=27, g=groupe(), dt=1, graine=k+3) for k in range(3)]
    for x in (-84, 84): L += M.brasero(x, 14)
    return rends(L, 330, 230, bas=40, peint=[lambda im, ox, oy: [M.braises(im, ox+x-7, ox+x+6, oy+14-31, oy+14-25) for x in (-84, 84)], lambda im, ox, oy: colle(im, ox, oy+4-118, ICONES['epee'])])
# ─── la rue ───
def etal(stade=1, pays='plaines', var=0):
    """un étal de marché : son comptoir, sa toile rayée tendue sur quatre perches"""
    T, A_ = PAYS[pays]['tissu'], M.LAINE_; L = [poteau(x, y, 0, z, CHENE) for x in (-27, 27) for y, z in ((8, 34), (-16, 42))]+[pave(-28, 28, -8, 6, 12, 15, CHENE, lame=5, g=(g := groupe()), dt=1), pave(-26, 26, -6, 4, 0, 12, ACAJOU, axe='z', lame=7, g=g, dt=0)]; g = groupe()
    for k in range(6): a = -33+11*k; L.append(taille([(0, .34, 1, .34*10+35.6), (0, -.34, -1, -.34*10-33), (1, 0, 0, a+11), (-1, 0, 0, -a), (0, 1, 0, 11), (0, -1, 0, 19)], T if k % 2 == 0 else A_, 'uni', g, dt=0)); L.append(pave(a, a+11, 10, 11.4, 29 if k % 2 else 28, 35, T if k % 2 == 0 else A_, 'uni', g=g, dt=0))
    return rends(L, 110, 110)
def puits(stade=2, pays='plaines', var=0):
    P = PAYS[pays]; k = .7; L = [tour(0, -11, 0, 13, ((0, 16), (13, 16)), PIERRE, 'briques', g=(g := groupe()), h=6, l=9, k_=k, dt=1, r=16), tour(0, -11, 13, 16, ((0, 17.4), (16, 17.4)), PIERRE, 'uni', g=g, k_=k, dt=1), tour(0, -11, 16, 16.2, ((0, 12.4), (16.2, 12.4)), EAU, 'uni', g=groupe(), k_=k, dt=-2)]
    L += [poteau(s*17, -8, 0, 42, CHENE) for s in (-1, 1)]+[rondin(-19, 19, -10, 32, 2.4, CHENE, 'bois', g=groupe()), pave(-.6, .6, -10.6, -9.4, 18, 31, M.CORDE, 'uni', g=groupe(), dt=1)]+toit(-19, 19, 14, 42, pays, y=-3, stade=1, e=4, dx=4)+[pave(19, 25, -11, -9, 30, 32, FER, 'uni', g=groupe(), dt=1), pave(23.6, 25.6, -11, -9, 24, 32, FER, 'uni', g=groupe(), dt=1)]; return rends(L, 100, 130)
def reverbere(stade=1, pays='plaines', var=0):
    L = [pave(-1.6, 1.6, -3, 0, 0, 44, FONCE if stade < 3 else FER, 'bois' if stade < 3 else 'uni', axe='z', g=(g := groupe()), dt=1), pave(-4, 4, -5, 2, 0, 5, PIERRE, 'uni', g=groupe(), dt=1), pave(0, 13, -2.4, -.8, 41, 43, FER, 'uni', g=g, dt=1)]+M.lanterne(11, -4, 29); return rends(L, 50, 80)
def brasero(stade=1, pays='plaines', var=0): return rends(M.brasero(0, 0), 50, 90, peint=[lambda im, ox, oy: M.braises(im, ox-7, ox+6, oy-31, oy-25)])
def feu(stade=1, pays='hors', var=0): return rends([], 60, 90, peint=[lambda im, ox, oy: M.feu(im, ox, oy)])
# ─── les camps ───
def cabane(stade=1, pays='hors', var=0):
    """la cabane de la forêt noire : des rondins, un toit de mousse et de branches"""
    w, h, D = 40, 36, 38; MOUSSE_ = gam('1c3018 2f4a22 4a6c30 6c9044 98b864'); L = [pave(-w, w, -D, -3, 0, h, FONCE, g=groupe())]+[rondin(-w-3, w+3, -3, 3.6+7*k, 3.9, CHENE, 'bois', g=groupe(), graine=k*3+1, lame=9, dt=-1) for k in range(5)]+[buche(a, 3.6+7*k, 3.4, -6, 1.4, CHENE, g=groupe()) for k in range(5) for a in (-w+3, w-3)]
    q = toit(-w, w, D, h, 'hors', dx=7, faite=False); q[0].update(m=MOUSSE_, t='chaume'); L += q+[rondin(-w-9, w+9, -D/2, h+D/2+7, 2.6, FONCE, 'bois', g=groupe(), dt=1)]+[dict(k, y0=k['y0']+1.4, y1=k['y1']+1.4) for k in porte(-14, h=29)]+[dict(k, y0=k['y0']+1.4, y1=k['y1']+1.4) for k in fenetre(17, 14, volets=False)]; return rends(L, 130, 130)
def tente(stade=1, pays='hors', var=0):
    """une tente de toile, ses deux perches croisées, l'entrée ouverte sur le noir"""
    T = gam('6a543a 947a56 baa078 d8c49c f0e2c0'); h, w = 44, 25; p = h/w; g = groupe(); L = [taille([(p, 0, 1, h), (-p, 0, 1, h), (0, 1, .14, 2), (0, -1, 0, 40), (0, 0, -1, 0)], T, 'uni', g, dt=lambda A, B: np.where((np.floor(B).astype(int)+1000) % 13 == 0, -1, 0)), taille([(p*1.7, 0, 1, h*.86), (-p*1.7, 0, 1, h*.86), (0, 1, .14, 2.6), (0, -1, 0, 0), (0, 0, -1, 0)], NOIR, 'uni', groupe(), dt=-1)]
    L += [penche((s*4, 1, h+3), (2.4, 2.4, 18), ry=s*32, m=CHENE, t='uni', g=groupe(), dt=1) for s in (-1, 1)]+[penche((s*8.6, 3, 15), (3, 2, 31), ry=-s*24, m=T, t='uni', g=groupe(), dt=1) for s in (-1, 1)]+[poteau(s*36, 4, 0, 6, CHENE, 3) for s in (-1, 1)]
    return rends(L, 110, 110, peint=[lambda im, ox, oy: [ImageDraw.Draw(im).line((ox+s*24, oy-6, ox+s*35, oy-2), fill=N) for s in (-1, 1)]])
def grotte(stade=1, pays='hors', var=0):
    """l'entrée d'une caverne : un trou noir au pied de la roche"""
    L = falaise(-62, 62, 66, y=0, graine=11+var, trous=[(-20, 20)], D=30); r = groupe(); L += [taille([(1.9, 0, 1, 50), (-1.9, 0, 1, 50), (0, 0, 1, 34), (0, 1, 0, .6), (0, -1, 0, 0), (0, 0, -1, 0), (1, 0, 0, 17), (-1, 0, 0, 17)], NOIR, 'uni', r, dt=-2)]; return rends(L, 150, 140)
def poste(stade=1, pays='hors', var=0):
    """le poste de guet des bandits : quatre perches, un plancher de rondins, une échelle"""
    H = 52; L = [poteau(x, y, 0, H, CHENE, 4) for x in (-15, 15) for y in (2, -20)]+[rondin(-19, 19, y, H+2, 2.6, CHENE, 'bois', g=groupe(), dt=0) for y in range(-22, 5, 5)]+[poteau(x, y, H+4, H+16, FONCE, 3) for x in (-17, 17) for y in (4, -21)]+[rondin(-18, 18, y, H+14, 1.6, CHENE, 'bois', g=groupe(), dt=1) for y in (3, -22)]+[pave(a, a+2, 5, 7, 0, H+4, CHENE, axe='z', g=(e := groupe()), dt=1) for a in (-5, 4)]+[pave(-4, 5, 5.4, 6.8, z, z+1.6, CHENE, g=groupe(), dt=1) for z in range(5, H, 7)]; return rends(L, 90, 130)
def phare(stade=2, pays='port', var=0):
    """le phare : une tour ronde qui s'amincit, une bande de couleur, la lanterne en haut"""
    H = 116; k = .62; L = [tour(0, -20, 0, 9, ((0, 27), (9, 26)), PIERRE, 'briques', g=groupe(), k_=k, h=9, l=15, dt=1, r=27), tour(0, -20, 9, H, ((9, 22), (H, 15)), PLANCHE, 'briques', g=(g := groupe()), k_=k, h=8, l=14, r=20, dt=1), tour(0, -20, 46, 66, ((46, 20.6), (66, 19.2)), VIOLET, 'briques', g=g, k_=k, h=8, l=14, r=20, dt=0), tour(0, -20, H, H+4, ((H, 20), (H+4, 20)), FONCE, 'uni', g=groupe(), k_=k, dt=1), tour(0, -20, H+4, H+20, ((H+4, 9), (H+20, 9)), BRAISE, 'uni', g=groupe(), k_=k, dt=2, sans_ombre=1)]
    L += [pave(x-.8, x+.8, -20+y-.8, -20+y+.8, H+4, H+20, FER, 'uni', g=groupe(), dt=1) for x, y in ((-10, 0), (10, 0), (-5, 5.5), (5, 5.5))]+[tour(0, -20, H+20, H+34, ((H+20, 15), (H+24, 12), (H+34, 1)), BARDEAUX, 'uni', g=groupe(), k_=k, dt=0)]+[dict(q, y0=q['y0']-3, y1=q['y1']-3) for q in porte(0, stade=2)]+[pave(x-1, x+1, -21, -19, H+4, H+11, FER, 'uni', g=groupe(), dt=1) for x in (-19, 19)]; return rends(L, 110, 220)
def muraille(stade=2, pays='plaines', var=0):
    """un pan de muraille et sa porte, entre deux tours"""
    P = PAYS[pays]; L = tour_(-120, 120, -16, 0, 46, stade=stade)
    for x in (-34, 34): L += tour_(x-15, x+15, -26, 7, 68, stade=stade)+banniere(x, 60, 8, P['tissu'], P['accent'], w=13, h=32)
    return rends(L+herse(0, 0, 28, 36), 270, 140)
BATIMENTS = dict(maison=maison, outilleur=outilleur, moulin=moulin, tissage=tissage, taverne=taverne, auberge=auberge, caserne=caserne, halle=halle, grange=grange, guet=guet, chateau=chateau, donjon=donjon, etal=etal, puits=puits, reverbere=reverbere, brasero=brasero, feu=feu, cabane=cabane, tente=tente, grotte=grotte, poste=poste, phare=phare, muraille=muraille)
def planche(noms, large=1100, marge=14, fond='herbe'):
    """les bâtiments posés côte à côte, le pied sur la même ligne"""
    I = []; 
    for n in noms: q = n.split(':'); im, ox, oy = BATIMENTS[q[0]](int(q[1]) if len(q) > 1 else 1, *(q[2:3] or []), **({'var': int(q[3])} if len(q) > 3 else {})); b = im.getbbox(); I.append((im.crop(b), oy-b[1]))
    R, x = [[]], marge
    for i in I:
        if x+i[0].width+marge > large: R.append([]); x = marge
        R[-1].append((x, i)); x += i[0].width+marge
    H = [max(p for _, (_, p) in r)+max(i.height-p for _, (i, p) in r)+marge for r in R]; out = A.herbe(large, sum(H)+marge); y = marge
    for r, h in zip(R, H): p0 = max(p for _, (_, p) in r); [out.alpha_composite(i, (x, y+p0-p)) for x, (i, p) in r]; y += h
    return out
if __name__ == '__main__':
    v = sys.argv[1:]; a = planche(v[1:]); a.resize((a.width*2, a.height*2), 0).convert('RGB').save(v[0])
