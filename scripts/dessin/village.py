"""Tous les bâtiments à terre, vus du dehors (la boîte à outils : `facades.py`). `BATIMENTS[nom](stade, pays, var)` donne l'image, son ombre, et le point du pied de la façade.
Les navires du port : `flotte.py`. python3 village.py <png> <nom:stade:pays[:var]> … ; sans rien : les planches."""
import sys; sys.dont_write_bytecode = True
import functools, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import art_
from facades import *
from volumes import NOIR, hasard
import rochers as R_
from PIL import ImageDraw
from meubles import BRAISE

def maison(stade=1, pays='plaines', var=0):
    """var : 0, la porte à gauche ; 1, à droite ; 2, le pignon vers la rue ; 3 et 4, tout en long, on entre par le bout droit ou gauche ; 5 et 6, le pignon vers la rue, l'entrée sur le côté. Chaque royaume a son petit quelque chose : des fleurs, un tas de bûches, un filet"""
    w, h, D, T = 34+8*stade, 42, 42, PAYS[pays]['tissu']; s = 1 if var in (1, 3, 5) else -1; to = stade == 3 and pays in ('plaines', 'hors'); large = 0; F = lambda x, z=16, **k: fenetre(x, z, stade=stade, T=T, pays=pays, torchis=to, **k); pe = []; dx = 0
    if var in (3, 4):
        w += 6; dx = -s*14; d = s*w; n = min(2, stade); f = [dx+(i-n/2)*(2*w-(26 if stade == 1 else 42))/n for i in range(n+1)]; L = murs(dx-w, dx+w, h, D, pays, stade)+toit(dx-w, dx+w, D, h, pays, stade=stade)+cheminee(dx-s*(w-15), -27, h, h+49, pays, stade)+entree(dx+s*w, s, pays, stade); L += sum((F(x, volets=stade > 1 and i in (0, n)) for i, x in enumerate(f)), [])
    elif var in (2, 5, 6):
        w -= 6; dx = -s*14 if var > 2 else 0; X = [0]; L = murs(dx-w, dx+w, h, D+6+10*(var > 2), pays, stade, sauf=[(0, 9)]*(var == 2))+pignon(dx-w, dx+w, D+6+10*(var > 2), h, pays, stade=stade)+fenetre(dx, h+4, h=11, stade=stade, pays=pays, torchis=pays != 'montagnes', forme='ronde')+cheminee(dx-s*(w-13)*(-1 if var == 2 else 1), -34, h, h+44, pays, stade)
        if var == 2: L += porte(0, stade=stade); f = [s*(w/2+6)] if stade == 1 else [-w/2-7, w/2+7]
        else: L += entree(dx+s*w, s, pays, stade, y0=-44, y1=-12); f = [dx] if stade == 1 else [dx-w/2-1, dx+w/2+1]
        large = var > 2 and stade == 1; L += sum((F(x, volets=False, forme='large' if large else 'etroite' if stade == 1 else 'simple') for x in f), [])
    else:
        d = s*(w-19); f = [-s*(w-24)] if stade == 1 else [-s*(w-33)] if stade == 2 else [-s*2, -s*(w-18)]; L = murs(-w, w, h, D, pays, stade, sauf=[(d, 9)])+toit(-w, w, D, h, pays, stade=stade)+porte(d, stade=stade)+cheminee(-s*(w-13), -27, h, h+49, pays, stade); large = stade == 2; L += sum((F(x, volets=stade == 2, forme='large' if large else 'simple') for x in f), [])
    if pays in ('plaines', 'hors'): lf = 31 if large else 21; L += sum((jardiniere(x, 16, w=lf) for x in f), []); pe += [lambda im, ox, oy, x=x: fleurs(im, round(ox+x), oy-3, lf) for x in f]
    if pays == 'montagnes': x = dx-s*(w+(15.6 if stade == 1 else 13.4))      # les bûches s'appuient au mur, jamais dedans : le haut de la pile contre lui, la pente vers le dehors, à gauche comme à droite (R, 28/12)
    if pays == 'montagnes': L += [buche(x-s*((a-1)*8+4*(r % 2)), 4+7*r, 4, -6, 6, CHENE, g=groupe(), graine=a+r) for r in range(3) for a in range(3-r)]
    L += lanterne_(s*(w-19)+14*(-s) if var < 2 else 14, 26, stade) if stade == 3 and var < 3 else []
    return rends(L, 2*w+60+50*(var > 2)+24*(pays == 'montagnes'), 230, peint=pe)
def lanterne_(x, z, stade=1): return M.lanterne(x, 2, z)
def entree(x, s, pays, stade=1, y0=-36, y1=-6, l=30):
    """une porte dans le mur de côté (s : 1 à droite, -1 à gauche) : de face on ne la voit pas, alors on voit son porche, ses deux marches, sa lanterne ; le chemin y arrive"""
    PORTES.append(('cote', s, x, round((y0+y1)/2))); P = couvert(pays); a, b = sorted((x, x+s*l)); m = CHENE if stade < 3 else FONCE; z = 37; q = groupe(); p = 11/l; K = lambda u: s*p*u      # le toit descend en s'éloignant du mur
    m0, d0 = (PIERRE, 1) if stade > 1 else (CHENE, -1); mat = groupe(); T, A_ = P['tissu'], P['accent']; k0 = dict(h=12, l=15, calme=1, graine=3) if stade > 1 else dict(lame=6, axe='x'); u = lambda i, j: sorted((x+s*i, x+s*j)); ym = (y0+y1)/2+1
    L = [pave(a, b, y0, y1, 0, 3, m0, 'maconne' if stade > 1 else 'bois', g=groupe(), dt=d0, **k0), pave(*sorted((x+s*l, x+s*(l+7))), y0+4, y1-4, 0, 1.6, PIERRE, 'uni', g=groupe(), dt=1)]
    L += [pave(*u(0, 19-i), ym-7+i, ym+7-i, 3.4, 3.8+i*.1, m_, 'uni', g=mat, dt=0) for i, m_ in ((0, T), (2, A_), (3.4, T))]+[pave(*u(19, 21), ym-7+j, ym-6+j, 3.3, 3.6, TOILE, 'uni', g=mat, dt=0) for j in range(1, 14, 3)]      # le tapis de l'entrée dépasse de la porte, ses franges dehors
    L += [pave(a, b, y0, y0+7, 3.2, 3.3, FONCE if stade == 1 else NOIR, 'uni', g=groupe(), dt=1 if stade == 1 else 2)]      # l'ombre du toit, au fond
    L += [poteau(x+s*(l-4)+2*(s < 0), y, 3, z-1, m) for y in (y0+4, y1-1)]+[pave(a, b, y1-3, y1-1, z-1, z+2, FONCE, g=groupe(), dt=1)]+[pave(*sorted((x, x+s*3)), y, y+3, 3, z+3, FONCE if stade == 1 else PIERRE, axe='z', g=q, dt=1) for y in (y0+2, y1-4)]
    haut = z+10+K(x); L.append(taille([(s*p, 0, 1, haut+3), (-s*p, 0, -1, -haut), (0, 1, 0, y1+2), (0, -1, 0, -y0+3), (-s, 0, 0, -s*x), (s, 0, 0, s*x+l+4)], P['toit'], P['t'], groupe(), xc=x, dt=-1, graine=3, v0=(l+4)*1.25))
    if stade == 3: L.append(pave(*sorted((x+s*(l+2), x+s*(l+5))), y0-3, y1+4, z-1, z+2, FER, 'fer', axe='y', g=groupe(), dt=0))
    return L+M.lanterne(x+s*(l-12), y1-1, 28)
@usage('metier')
def outilleur(stade=1, pays='plaines', var=0):
    """la forge s'ouvre sur la rue, sous un auvent : l'enclume est dehors ; une grosse cheminée de brique"""
    w, h, D = 52+12*stade, 44, 46; T = PAYS[pays]['tissu']; a = w-50; L = murs(-w, w, h, D, pays, stade, sauf=[(-w+24, 9), (w-26, 20)])+toit(-w, w, D, h, pays, stade=stade)+porte(-w+24, stade=stade)+cheminee(w-24, -20, h, h+66, 'plaines', stade, w=24)
    L += [pave(a+4, w-6, 0, .8, 2, 34, NOIR, 'uni', g=groupe(), dt=-1)]+porche(a, w+2, 0, 13, 33, pays, h=9, stade=stade); q = groupe(); x = w-24      # l'enclume sur son billot
    L += [tour(x, 15, 0, 9, ((0, 7), (9, 6.4)), CHENE, 'cernes' if 0 else 'douves', g=groupe()), pave(x-5, x+5, 12, 18, 9, 12, FER, 'uni', g=q, dt=0), pave(x-9, x+8, 12, 18, 12, 17, FER, 'fer', g=q, dt=1), pave(x-13, x-9, 13.5, 16.5, 13, 16.4, FER, 'uni', g=q, dt=1)]
    if stade > 1: L += fenetre(-w+(86 if stade == 2 else 98), 16, stade=stade, pays=pays, torchis=stade == 3 and pays in ('plaines', 'hors'), forme='simple' if stade == 2 else 'large')
    return rends(L, 2*w+50, 190, peint=[affiche(-w+55, 11, 'marteau')])
@usage('recolte')
def moulin(stade=1, pays='plaines', var=0):
    """le pignon vers la rue, haut comme une grange ; la roue contre le mur, dans son bief"""
    w, h, D = 34+8*stade, 48, 50; dx = -22; L = [q for q in murs(dx-w, dx+w, h, D, pays, stade, sauf=[(dx, 11)])+pignon(dx-w, dx+w, D, h, pays, stade=stade)]+porte(dx, w=22, stade=stade, double=True)+fenetre(dx, h+6, h=12, stade=stade, pays=pays, torchis=True, forme='ronde')
    a = dx+w; L += [pave(a, a+8, -14, -8, 0, 40, FONCE, axe='z', g=groupe(), dt=1), pave(a+54, a+60, -14, -6, 0, 34, PIERRE, 'maconne', h=8, l=12, g=groupe(), dt=1), rondin(a, a+58, -10, 30, 2.4, FONCE, 'bois', g=groupe())]
    b = groupe(); L += [pave(a+2, a+66, 12, 17, 0, 5, PIERRE, 'maconne', h=6, l=13, g=b, dt=1), pave(a+2, a+66, -6, -2, 0, 3, PIERRE, 'maconne', h=6, l=13, g=b, dt=1), pave(a+2, a+66, -2, 12, 0, .2, EAU, 'uni', g=groupe())]
    def f(im, ox, oy): bief(im, ox+a+2, ox+a+66, oy-2, oy+7); roue(im, ox+a+31, oy-26, 25); bief(im, ox+a+6, ox+a+58, oy-1, oy+7, 5); d = im.load(); [d.__setitem__((ox+a+31+i, oy-2+(i*i)//90), EAU[4]) for i in range(-24, 25) if (i*7) % 5]; affiche(dx-w+13, 14, 'epi')(im, ox, oy)
    return rends(L, 2*w+190, 200, peint=[f])
@usage('metier')
def tissage(stade=1, pays='montagnes', var=0):
    """de grandes fenêtres pour voir son fil ; les étoffes teintes sèchent dehors. var 1 : on entre par la droite"""
    w, h, D = 66+12*stade, 46, 46; X = [-w+52+34*k for k in range(1+stade)] if not var else [-w+24+34*k for k in range(1+stade)]; L = murs(-w, w, h, D, pays, stade, sauf=[(-w+20, 9)]*(not var))+toit(-w, w, D, h, pays, stade=stade)+(entree(w, 1, pays, stade) if var else porte(-w+20, stade=stade))+sum((fenetre(x+4, 14, h=20, stade=stade, pays=pays, forme='large') for x in X), [])+cheminee((-1 if var else 1)*(w-14), -28, h, h+52, pays, stade)
    a, b = (w+10, w+66) if not var else (-w-66, -w-10); L += [poteau(a, 4, 0, 34, CHENE), poteau(b, 4, 0, 34, CHENE)]
    return rends(L, 2*w+170, 180, peint=[lambda im, ox, oy: linge(im, ox+a+1, ox+b-2, oy-28, (gam('8c1c14 b83020 d85038 f08060'), M.LAINE_[:4], gam('1c3c80 2c5cb0 5088d8 90b8f0'))), affiche(w-19, 11, 'bobine')])
def etage_(w, h1, h2, D, pays, stade, portes, d2=4):
    """deux étages : celui du haut avance un peu, sur ses solives"""
    s2 = min(stade, 2) if pays == 'montagnes' else 1 if stade < 3 else 3; L = murs(-w, w, h1, D, pays, max(2, stade) if stade > 1 else stade, sauf=portes)+murs(-w-1, w+1, h2, D, pays, s2, y=d2, z=h1+2, coin=stade > 1)
    return L+[pave(x, x+3.4, 0, d2+2.4, h1-3, h1+2, FONCE, 'uni', g=groupe(), dt=1) for x in np.arange(-w+2, w-3, 11)]
def en_torchis(stade, pays): return pays != 'montagnes' and (stade < 3 or pays in ('plaines', 'hors'))      # l'étage : du torchis ou des planches, sauf en montagne
@usage('metier')
def taverne(stade=1, pays='plaines', var=0):
    """deux étages, les chambres en haut ; l'enseigne à la chope, un banc et des tonneaux dehors"""
    w, D, T = 60+14*stade, 48, PAYS[pays]['tissu']; h1, h2 = 40, 36; H = h1+h2+2; n = 3 if stade == 1 else 3+stade; s = {1: 1, 2: -1}.get(var, 0); to = en_torchis(stade, pays); L = etage_(w, h1, h2, D, pays, stade, [(0, 12)]*(not s))+toit(-w-1, w+1, D, H, pays, y=4, stade=stade)      # var 1 et 2 : on entre par la droite ou la gauche
    L += entree(s*w, s, pays, stade, y0=-42, y1=-8, l=36)+fenetre(0, 14, h=15, stade=stade, pays=pays, torchis=to and stade == 3, forme='large') if s else porte(0, w=22, h=30, stade=stade, double=True)
    L += sum((fenetre(-w+17+(2*w-34)*k/(n-1), H-h2+9, y=4, h=15, stade=stade, T=T, pays=pays, torchis=to, volets=stade == 1) for k in range(n)), [])+sum((fenetre(x, 14, h=15, stade=stade, pays=pays, torchis=to and stade == 3, forme=f_) for x, f_ in (((-w+22, 'large'), (w-13, 'etroite')) if stade == 1 else ((-w+22, 'large'), (w-20, 'large')) if stade == 2 else ((-w+22, 'large'), (-w+58, 'large'), (w-22, 'large'))) if not s or x*s < w-24), [])
    L += cheminee(-w+26, -26, H, H+54, pays, stade)+cheminee(w-20, -26, H, H+50, pays, stade)*(stade > 1)+(M.tonneau((-s or 1)*(w+12+(s > 0)*0), 10)+M.tonneau((-s or 1)*(w+27), 6))+M.banc(-w+8+(s < 0)*50, -w+40+(s < 0)*50, 14)+(lanterne_(-18, 26) if not s else []); return rends(L, 2*w+100, 220, peint=[affiche(s*(w-18) if s else 32, 14, 'chope')])
@usage('metier')
def auberge(stade=2, pays='hors', var=0):
    """le Poney Fringant, au carrefour : un corps à deux étages, un pignon au milieu, la barre où l'on attache les bêtes"""
    w, D, T = 92, 52, PAYS[pays]['tissu']; h1, h2 = 40, 36; H = h1+h2+2; L = etage_(w, h1, h2, D, pays, stade, [(0, 26)])+toit(-w-1, w+1, D, H, pays, y=4, stade=stade); L += murs(-26, 26, H-6, 30, pays, stade, y=12, sauf=[(0, 13)])+pignon(-26, 26, 26, H-6, pays, y=12, stade=stade)+[dict(q, y0=q['y0']+12, y1=q['y1']+12) for q in porte(0, w=22, h=32, stade=stade, double=True)]
    L += sum((fenetre(s*60, H-h2+9, y=4, h=15, stade=stade, T=T, pays=pays, torchis=en_torchis(stade, pays), forme='large') for s in (-1, 1)), [])+sum((fenetre(s*x, 14, h=15, stade=stade, pays=pays, torchis=stade == 3) for s in (-1, 1) for x in (46, 76)), [])+cheminee(-60, -26, H, H+54, pays, stade)+cheminee(60, -26, H, H+54, pays, stade)
    L += [poteau(a, 22, 0, 13, CHENE) for a in (46, 88)]+[rondin(43, 91, 20, 12, 1.8, CHENE, 'bois', g=groupe())]+M.banc(-88, -44, 16)+M.tonneau(-104, 8); return rends(L, 300, 240, peint=[affiche(0, h1+13, 'poney', 12)])
@usage('roi')
def caserne(stade=1, pays='plaines', var=0):
    """un corps de garde et sa tour ; la bannière ; les soupiraux à barreaux du cachot"""
    P = PAYS[pays]; w, h, D = 62+14*stade, 46, 50; T, A_ = P['tissu'], P['accent']; a = -w; L = murs(-w+44, w, h, D, pays, stade, sauf=[(-w+68, 9)])+toit(-w+44, w, D, h, pays, stade=stade)+tour_(-w, -w+46, -38, 9, 84+6*stade, stade=stade); L += porte(-w+68, stade=max(2, stade) if stade > 1 else 1)
    L += banniere(-w+23, 78+6*stade, 10, T, A_, w=20, h=40)+meurtriere(-w+23, 9, 18)+sum((soupirail(x, 9 if stade > 1 else 12) for x in ((w-34, w-14) if stade == 1 else (w-60, w-38, w-16))), [])+sum((fenetre(x, 24, h=12, stade=stade, pays=pays, forme='etroite') for x in ((w-34, w-14) if stade == 1 else (w-60, w-38, w-16))), [])+lanterne_(-w+84, 26); return rends(L, 2*w+50, 210)
def soupirail(x, z=9): g = groupe(); return [pave(x-7, x+7, 1, 2.6, z-7, z+3, PIERRE, 'uni', g=g, dt=2), pave(x-5, x+5, 1, 3, z-5, z+1.4, NOIR, 'uni', g=g, dt=-2)]+[pave(x+i-.6, x+i+.6, 1, 3.6, z-5, z+1.4, FER, 'uni', g=g, dt=1) for i in (-3, 0, 3)]
def halle(stade=2, pays='hors', var=0):
    """la halle de la guilde : on y entre par les côtés ; trois arcades, une bannière par royaume, la balance au fronton"""
    w, D, h = 86, 56, 50; L = murs(-w, w, h, D, pays, stade)+toit(-w, w, D, h, pays, stade=stade)+murs(-30, 30, h+6, 30, pays, stade, y=10)+pignon(-30, 30, 30, h+6, pays, y=10, stade=stade)
    for x, y, (T, A_) in ((-58, 0, (VIOLET, CYAN)), (0, 10, (ROUGE, BLEU)), (58, 0, (VERT, OR))): L += banniere(x, 44 if y == 0 else 46, y+1, T, A_, w=20, h=34)
    L += sum((fenetre(s*x, 14, h=22, stade=stade, pays=pays, forme='etroite') for s in (-1, 1) for x in (39, 77)), [])+entree(-w, -1, pays, stade)+entree(w, 1, pays, stade); return rends(L, 300, 190, peint=[lambda im, ox, oy: CM.embleme_(im, ox, oy+10-h-10, 'balance')])
@usage('recolte')
def grange(stade=1, pays='plaines', var=0):
    w, D, h = 48, 60, 46; L = murs(-w, w, h, D, pays, stade, sauf=[(0, 17)])+pignon(-w, w, D, h, pays, stade=stade)+porte(0, w=34, h=38, stade=stade, double=True)+[pave(-8, 8, 0, 1.4, h+8, h+24, NOIR, 'uni', g=(g := groupe()), dt=-1), pave(-10, 10, 0, 3, h+5, h+8, FONCE, g=g, dt=1)]; return rends(L, 190, 200, peint=[lambda im, ox, oy: paille(im, ox, oy-h-8, 8)])
def paille(im, x, y, l):
    """le foin tassé derrière la lucarne : un dessus bombé, des brins couchés, quelques-uns qui pendent (jamais des pointes : on dirait un feu)"""
    d = im.load(); r = random.Random(4)
    for i in range(-l+1, l-1):
        for j in range(-r.choice((0, 0, 1, 3)), 8-abs(i)//3): d[x+i, y-j] = M.BLE[0 if (i*3+j*5) % 11 == 0 or j < 0 and i % 2 else 1 if (i+j*4) % 5 == 0 else 3 if j > 5-abs(i)//3 else 2]
@usage('roi')
def guet(stade=2, pays='plaines', var=0):
    """une tour de guet : la plate-forme, son toit, l'échelle"""
    P = PAYS[pays]; H = 92; L = tour_(-19, 19, -36, 0, H, stade=stade, creneaux=False)+[pave(-26, 26, -43, 7, H, H+4, CHENE, lame=5, g=groupe(), dt=1)]+[poteau(x, y, H+4, H+45, FONCE) for x in (-23, 23) for y in (6, -38)]+[pave(-26, 26, y, y+2, H+13, H+16, CHENE, g=groupe(), dt=1) for y in (4, -42)]+toit(-24, 24, 46, H+45, pays, y=5, stade=1, dx=5)
    L += [pave(a, a+2, .5, 2.5, 0, H, CHENE, axe='z', g=(e := groupe()), dt=1) for a in (4, 13)]+[pave(5, 14, 1, 2.4, z, z+1.6, CHENE, g=groupe(), dt=1) for z in range(5, H, 7)]+meurtriere(-9, 0, 30)+meurtriere(-9, 0, 62); return rends(L, 120, 244)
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
@usage('roi')
def chateau(stade=3, pays='plaines', var=0):
    """la cour du roi : l'enceinte et son châtelet devant, le logis et le donjon derrière"""
    P = PAYS[pays]; T, A_ = P['tissu'], P['accent']; L = []
    L += [pave(-84, 84, -120, -74, 0, 118, TAILLE, 'maconne', h=11, l=23, calme=1, g=groupe(), dt=1, graine=9)]; c = -69+118+4
    L += [taille([(0, 1, 1, c), (0, -1, 1, c+194), (1, 0, 0, 90), (-1, 0, 0, 90), (0, 1, 0, -69), (0, -1, 0, 125), (0, 0, -1, -117)], VERNIS, 'bardeaux', groupe(), dt=-1, graine=6), pave(-91, 91, -99, -95, 143, 149, OR, 'uni', g=groupe(), dt=0)]
    for x in (-66, -39, 39, 66): L += fenetre(x, 84, y=-74, h=19, stade=3, pays='montagnes', forme='arc')
    L += tour_(-24, 24, -130, -66, 158, stade=3, socle=False)+fleche(0, -98, 20, 164, 34, VERNIS)+banniere(0, 150, -65, T, A_, w=22, h=46)
    for x in (-58, 58): L += cheminee(x, -92, 118, 164, pays, 3)
    L += tour_(-138, 138, -26, -4, 50, stade=3); L = [q for q in L]
    for s in (-1, 1): x = s*140; L += tour_(x-22, x+22, -44, 6, 92, stade=3)+fleche(x, -19, 23, 100, 40, VERNIS)+meurtriere(x, 6, 50)+meurtriere(x, 6, 20)
    L += tour_(-38, 38, -34, 6, 72, stade=3)+herse(0, 6, 30, 42)+banniere(-28, 64, 7, T, A_, w=14, h=40)+banniere(28, 64, 7, T, A_, w=14, h=40)+[pave(-20, 20, 6, 22, 0, 1.6, CHENE, 'bois', axe='x', lame=5, g=groupe(), dt=0)]
    for s in (-1, 1): L += meurtriere(s*62, -4, 22)+meurtriere(s*96, -4, 22)
    return rends(L, 360, 350, bas=40, peint=[lambda im, ox, oy: [fanion(im, ox+x+1, oy+y, A_) for x, y in ((0, -98-164-34-14), (-140, -19-100-40-14), (140, -19-100-40-14))]])
def paroi(im, X, neige=0):
    """des pans de roche, ceux de la carrière (`rochers.py`), posés du fond vers l'avant ; X : (x, y du pied, large, profond, haut, graine)"""
    for x, y, l, p, h, g in sorted(X, key=lambda q: q[1]): W_, H_ = l+60, h+p+50; i = R_.rocher([R_.bloc(0, -p*.62, l, p, h, g, .09, .87, irr=.75)], g, neige=neige, taille=(W_, H_, W_//2, H_-18)); x0, y0 = x-W_//2, y-H_+18; im.alpha_composite(i, (max(0, x0), max(0, y0)), (max(0, -x0), max(0, -y0), min(W_, im.width-x0), min(H_, im.height-y0)))
    o = Image.new('L', im.size); d = ImageDraw.Draw(o)      # leur ombre au sol, un seul aplat, là où il n'y a rien
    for x, y, l, p, h, g in X: d.polygon([(x-l//2-2, y-12), (x+l//2, y-12), (x+l//2+4, y-3), (x+l//2-2, y+3), (x-l//2-3, y+3), (x-l//2-10, y-4)], fill=255)
    m = (np.array(o) > 0) & (np.array(im)[..., 3] == 0); im.paste((0, 0, 0, 88), (0, 0), Image.fromarray(m.astype(np.uint8)*255))
def derriere(X, neige=0):
    """la même paroi, mais sous ce qui est déjà dessiné"""
    def f(im, ox, oy): b = Image.new('RGBA', im.size); paroi(b, [(x+ox, y+oy, *q) for x, y, *q in X], neige); b.alpha_composite(im); im.paste(b, (0, 0))
    return f
def devant(X, neige=0): return lambda im, ox, oy: paroi(im, [(x+ox, y+oy, *q) for x, y, *q in X], neige)
def donjon(stade=3, pays='montagnes', var=0):
    """la salle du trône, creusée dans la montagne : on ne voit que sa porte, taillée dans la falaise"""
    P = PAYS[pays]; T, A_ = P['tissu'], P['accent']
    L = [pave(-66, 66, -20, 0, 0, 104, TAILLE, 'maconne', h=13, l=27, calme=1, g=groupe(), dt=1, graine=4), pave(-72, 72, -20, 5, 100, 112, TAILLE, 'maconne', h=14, l=31, calme=1, g=groupe(), dt=1, graine=5)]; g = groupe()
    L += [taille([(.42, 0, 1, 142), (-.42, 0, 1, 142), (0, 1, 0, 4), (0, -1, 0, 18), (0, 0, -1, -112)], TAILLE, 'maconne', g, h=11, l=21, calme=1, dt=1), taille([(.42, 0, 1, 146), (-.42, 0, 1, 146), (.0, 1, 0, 6), (0, -1, 0, 18), (0, 0, -1, -112), (-.42, 0, -1, -140) if 0 else (0, 0, 1, 146)], TAILLE, 'uni', groupe(), dt=1)][:1]
    for x in (-50, 50): L += [dict(q) for q in M.colonne(x, 12, r=9, h=100)]
    L += herse(0, 0, 40, 60)+banniere(-31, 90, 2, T, A_, w=15, h=52)+banniere(31, 90, 2, T, A_, w=15, h=52); L += [pave(-60+6*k, 60-6*k, 0, 26-6*k, 2*k, 2*k+2, PIERRE, 'maconne', h=12, l=27, g=groupe(), dt=1, graine=k+3) for k in range(3)] and [pave(-34+4*k, 34-4*k, 0, 22-5*k, 2*k, 2*k+2, PIERRE, 'maconne', h=12, l=27, g=groupe(), dt=1, graine=k+3) for k in range(3)]
    for x in (-84, 84): L += M.brasero(x, 14)
    F = [(-124, -34, 78, 40, 150, 401), (-66, -40, 80, 40, 186, 402), (0, -44, 86, 40, 204, 403), (68, -40, 80, 40, 180, 404), (126, -34, 78, 40, 156, 405), (-150, -8, 62, 36, 92, 406), (-100, -4, 60, 34, 112, 407), (102, -4, 60, 34, 118, 408), (152, -8, 60, 36, 88, 409)]
    return rends(L, 420, 330, bas=50, peint=[derriere(F), lambda im, ox, oy: [M.braises(im, ox+x-7, ox+x+6, oy+14-31, oy+14-25) for x in (-84, 84)], lambda im, ox, oy: colle(im, ox, oy+4-118, ICONES['epee']), devant([(-134, 18, 42, 24, 34, 410), (136, 20, 46, 24, 40, 412)])])
# ─── la rue ───
def etal(stade=1, pays='plaines', var=0):
    """un étal de marché : son comptoir, sa toile rayée tendue sur quatre perches"""
    T, A_ = PAYS[pays]['tissu'], M.LAINE_; L = [poteau(x, y, 0, z, CHENE) for x in (-27, 27) for y, z in ((8, 34), (-16, 42))]+[pave(-28, 28, -8, 6, 12, 15, CHENE, lame=5, g=(g := groupe()), dt=1), pave(-26, 26, -6, 4, 0, 12, ACAJOU, axe='z', lame=7, g=g, dt=0)]; g = groupe()
    for k in range(6): a = -33+11*k; L.append(taille([(0, .34, 1, .34*10+35.6), (0, -.34, -1, -.34*10-33), (1, 0, 0, a+11), (-1, 0, 0, -a), (0, 1, 0, 11), (0, -1, 0, 19)], T if k % 2 == 0 else A_, 'uni', g, dt=0)); L.append(pave(a, a+11, 10, 11.4, 29 if k % 2 else 28, 35, T if k % 2 == 0 else A_, 'uni', g=g, dt=0))
    return rends(L, 110, 110)
def dormante(im, x, y, rx, ry):
    """l'eau qui dort au fond d'un puits : l'ombre de la margelle à droite, un reflet du ciel à gauche, deux rides ; rien de ce qui passe devant n'est touché"""
    px = im.load(); T = gam('0c2c44 164a68 236e8c 3f97b4 8cd4e2 f0fcff'); eau = {tuple(c[:3]) for c in EAU}
    for j in range(-ry, ry+1):
        for i in range(-rx, rx+1):
            if (i/rx)**2+(j/ry)**2 > 1.05 or not (0 <= x+i < im.width and 0 <= y+j < im.height) or tuple(px[x+i, y+j][:3]) not in eau: continue
            a = ((i+2.6)/rx)**2+((j-2)/ry)**2; t = 0 if a > 1.02 else 1 if a > .8 else 2
            if j == 3 and -7 < i < 2 or j == -2 and -3 < i < 5 and t: t = 3
            if ((i+5)/3.4)**2+((j-.4)/1.5)**2 < 1: t = 4
            if (i, j) in ((-6, 0), (-5, 0)): t = 5
            px[x+i, y+j] = T[t]
def puits(stade=2, pays='plaines', var=0):
    P = PAYS[pays]; k = .7; L = [tour(0, -11, 0, 13, ((0, 16), (13, 16)), PIERRE, 'briques', g=(g := groupe()), h=6, l=9, k_=k, dt=1, r=16), tour(0, -11, 13, 16, ((0, 17.4), (16, 17.4)), PIERRE, 'uni', g=g, k_=k, dt=1), tour(0, -11, 16, 16.2, ((0, 12.4), (16.2, 12.4)), EAU, 'uni', g=groupe(), k_=k, dt=-2)]
    L += [poteau(s*17, -8, 0, 42, CHENE) for s in (-1, 1)]+[rondin(-19, 19, -10, 32, 2.4, CHENE, 'bois', g=groupe()), pave(-.6, .6, -10.6, -9.4, 18, 31, M.CORDE, 'uni', g=groupe(), dt=1)]+toit(-19, 19, 14, 42, pays, y=-3, stade=1, e=4, dx=4)+[pave(19, 25, -11, -9, 30, 32, FER, 'uni', g=groupe(), dt=1), pave(23.6, 25.6, -11, -9, 24, 32, FER, 'uni', g=groupe(), dt=1)]; return rends(L, 100, 130, peint=(lambda im, ox, oy: dormante(im, ox, oy-27, 13, 10),))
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
    """l'entrée d'une caverne : un trou noir entre des pans de roche"""
    def trou(im, ox, oy): d = ImageDraw.Draw(im); d.polygon([(ox-24, oy), (ox-24, oy-46), (ox+24, oy-46), (ox+24, oy)], fill=hx('0c0c12')); d.polygon([(ox-24, oy), (ox-20, oy-6), (ox+20, oy-6), (ox+24, oy)], fill=hx('2a2a30'))
    g = 520+var*20; return rends([], 220, 210, bas=34, peint=[devant([(-58, -14, 62, 36, 88, g), (0, -18, 74, 34, 108, g+1), (58, -14, 60, 36, 82, g+2)]), trou, devant([(-41, 2, 42, 26, 56, g+3), (41, 2, 42, 26, 52, g+4)]), lambda im, ox, oy: R_linteau(im, ox, oy, g+5), devant([(-70, 10, 30, 20, 24, g+6)])])
def R_linteau(im, ox, oy, g): i = R_.rocher([R_.bloc(0, -13, 66, 24, 22, g, .1, .87, irr=.6)], g, taille=(100, 80, 50, 60)); im.alpha_composite(i, (ox-50, oy-60-43+4))
def poste(stade=1, pays='hors', var=0):
    """le poste de guet des bandits : quatre perches, un plancher de rondins, une échelle"""
    H = 52; L = [poteau(x, y, 0, H, CHENE, 4) for x in (-15, 15) for y in (2, -20)]+[rondin(-19, 19, y, H+2, 2.6, CHENE, 'bois', g=groupe(), dt=0) for y in range(-22, 5, 5)]+[poteau(x, y, H+4, H+16, FONCE, 3) for x in (-17, 17) for y in (4, -21)]+[rondin(-18, 18, y, H+14, 1.6, CHENE, 'bois', g=groupe(), dt=1) for y in (3, -22)]+[pave(a, a+2, 5, 7, 0, H+4, CHENE, axe='z', g=(e := groupe()), dt=1) for a in (-5, 4)]+[pave(-4, 5, 5.4, 6.8, z, z+1.6, CHENE, g=groupe(), dt=1) for z in range(5, H, 7)]; return rends(L, 90, 130)
@functools.lru_cache(None)
def lampe(pays='port'):
    """le haut du phare, dessiné à plat pour qu'il soit aussi fin que le reste (R, 28/12 : « refais la lampe du phare ») : la galerie de pierre sur ses corbeaux, sa rambarde de fer ; la lanterne à pans, montants et croisillons de fer, le feu derrière ses vitres, clair au cœur ;
    le toit de tuiles de la muraille, à pans lui aussi, et sa boule d'or. Rend l'image et le milieu du plancher"""
    import porte34 as Q, briques as BR
    W, H = 92, 136; cx, F = 46, 104; a = np.zeros((H, W, 4), int); Y, X = np.mgrid[:H, :W]; dx = X-cx; col = lambda L: np.array([list(c)[:3] for c in L]); P_, I_, T, V = col(gam('2c2c34 5c5a64 8c8a90 b4b0ac d8d2c8')), col(gam('12151c 2c3442 4c5a70 7488a4 b4c8dc')), col(Q.PAYS[pays][0]), col(gam('5c2410 a84c18 e88424 f8b84c ffe08c fff4c8'))
    def met(m, c): a[m, :3] = c[m] if isinstance(c, np.ndarray) and c.ndim == 3 else c; a[m, 3] = 255
    def trait(m): b = np.pad(m, 1); b = (b[:-2, 1:-1] | b[2:, 1:-1] | b[1:-1, :-2] | b[1:-1, 2:]) & ~m; met(b, 0)
    el = lambda rx, ry, y: (dx/rx)**2+((Y-y)/ry)**2 <= 1; arc = lambda rx, ry: ry*np.sqrt(np.maximum(0, 1-(dx/rx)**2)); jour = lambda k, m=1: np.clip(k+(dx > 9)*1-(dx < -10)*1-(dx < -23)*1, 0, 4)
    RX, RY = 34, 15
    # les corbeaux, sous la galerie, et leur ombre sur la tour
    z = (np.abs(dx) < 24) & (Y > F+arc(RX, RY)+6) & (Y <= F+arc(RX, RY)+15); a[z] = (10, 10, 18, 120)
    for k in range(-4, 5):
        th = k*20*math.pi/180; x, y = round(cx+29*math.sin(th)), round(F+13.4*math.cos(th))+6; w = 3 if abs(k) < 3 else 2
        for n in range(9): m = (Y == y+n) & (np.abs(X-x) <= w-(n > 5)); met(m, P_[max(0, (3 if k > 0 else 2)-(n > 3))])
        m = (Y >= y) & (Y < y+9) & (np.abs(X-x) <= w-((Y-y) > 5)); trait(m)
    # la galerie : une couronne de pierres, puis le plancher de dalles
    m = (np.abs(dx) <= RX) & (Y >= F) & (Y <= F+arc(RX, RY)+8) | el(RX, RY, F); met(m, 0); trait(m); u = np.degrees(np.arcsin(np.clip(dx/RX, -1, 1))); n = (np.abs(dx) < RX) & (Y > F+arc(RX-1, RY-.8)) & (Y <= F+arc(RX, RY)+8); v = Y-F-arc(RX, RY); met(n, P_[jour(np.where(v < 2.2, 4, np.where(v > 6, 1, 2+((u+100)//15 % 3 == 1))))]); met(n & (np.mod(u+97, 15) < 1.6), P_[0])
    s_ = el(RX-1, RY-.8, F); r_ = np.hypot(dx/RX, (Y-F)/RY); th = np.degrees(np.arctan2((Y-F)*RX/RY, dx)); met(s_, P_[np.where(r_ > .9, 3, 2)]); met(s_ & (np.abs(np.mod(th, 24)-12) < 1.4/np.maximum(r_, .3)), P_[1]); met(s_ & (dx < -10) & (dx > -30) & (np.abs(Y-F-1-(dx+10)*.12) < 7), P_[1])      # les dalles, et l'ombre de la lanterne, à gauche
    # la rambarde du fond
    def rambarde(sens, L):
        for g in L: x = round(cx+31.5*math.sin(math.radians(g))); y = round(F+sens*13.4*math.cos(math.radians(g))); m = (X >= x-1) & (X <= x+1) & (Y > y-14) & (Y <= y); met(m, I_[2]); met(m & (X == x+1), I_[4]); met(m & (X == x-1), I_[1]); b = (np.abs(X-x) <= 1) & (np.abs(Y-y+15) <= 1); met(b, I_[3]); met(b & (X == x+1) & (Y < y-15), I_[4]); trait(m | b)
        for h, k in ((13, 3), (7, 2)): y = np.round(F+sens*arc(31.5, 13.4)).astype(int)-h; m = (np.abs(dx) <= 31) & (Y == y); q = m & ~((a[..., :3] == I_[4]).all(-1)); met((np.abs(dx) <= 31) & (Y == y+1), I_[0]); met(q, I_[np.clip(k+(dx > 4)*1, 0, 4)])
    rambarde(-1, (-84, -56, -28, 0, 28, 56, 84))
    # la lanterne : trois pans se voient ; un muret, les vitres, un bandeau de fer
    L_, C_ = 19, 8; pl = lambda y: y+np.where(np.abs(dx) <= C_, 6, 6-np.round((np.abs(dx)-C_)*6/(L_-C_))); bas, haut_ = pl(F-1), pl(F-43); corps = (np.abs(dx) <= L_) & (Y <= bas) & (Y >= haut_-6); pan_ = np.where(dx < -C_, 0, np.where(dx > C_, 2, 1)); v = bas-Y
    met(corps, 0); trait(corps); mur = corps & (v < 9); met(mur, P_[np.clip(np.where(v > 6, 4, np.where(v == 6, 1, 2))+pan_-1, 0, 4)]); met(mur & (v < 6) & (np.mod(dx+30+(v > 2)*4, 9) == 0) | mur & (v == 3), P_[1])
    vi = corps & (v >= 9) & (v < 38); h_ = v-9; d_ = np.hypot(dx/12.5, (h_-12)/14.5); k = np.digitize(d_+.05*np.sin(X*1.7+Y*.6), (.36, .62, .92, 1.24)); met(vi, V[5-k]); met(vi & ((X-Y) % 23 < 2) & (k > 1), V[np.minimum(5, 6-k)])      # le feu : le cœur crème, puis l'or, l'orange, la braise au bord ; un reflet en travers de chaque vitre
    pn = vi & (h_ < 6) & (np.abs(dx) < 8-(6-h_)//3); met(pn, I_[1]); met(pn & (h_ >= 4), V[np.where((X*7+Y*3) % 5 < 2, 4, 2)]); met(pn & (h_ == 2), I_[2]); met(vi & (h_ < 6) & (np.abs(np.abs(dx)-(8-(6-h_)//3)) < .6), I_[0])      # le panier de fer et ses braises
    bx = np.abs(dx)
    for m_, c in (((v >= 9) & (v < 11), 1), ((v >= 36) & (v < 41), 2), ((v >= 25) & (v < 27), 1)): q = corps & m_; met(q, I_[np.clip(c+pan_-1+(v == 40), 0, 4)])
    for x in (-L_, -C_, C_, L_): q = corps & (v >= 9) & (X >= cx+x-1) & (X <= cx+x+1); met(q, I_[np.clip(np.where(X > cx+x, 4, np.where(X < cx+x, 1, 2))-(x < 0), 0, 4)]); e = corps & (v >= 11) & (v < 36) & ((X == cx+x-2) | (X == cx+x+2)); met(e, 0)
    met(vi & (dx == 0) & (h_ >= 6), I_[1])
    # le toit : trois pans de tuiles, comme aux tours
    R, K, A_, E = 27, 11, F-88, F-44; av = lambda x: np.where(np.abs(x) <= K, 7, 7-(np.abs(x)-K)*7/(R-K)); o = np.zeros((H, W), bool); t_ = np.zeros((H, W)); p_ = np.full((H, W), -1)
    for q, (x0, x1) in enumerate(((-R, -K), (-K, K), (K, R))):
        y0, y1 = E+float(av(np.array(x0*1.))), E+float(av(np.array(x1*1.))); s0 = (dx)*1.; h = np.maximum(1, Y-A_+0.); U = s0; f = h/np.maximum(1, (y0+(y1-y0)*.5)-A_)      # la part du chemin, de la pointe à l'égout
        for _ in range(3): xb = np.where(f > 0, s0/np.maximum(f, .02), 0); yb = y0+(y1-y0)*np.clip((xb-x0)/(x1-x0), 0, 1); f = h/(yb-A_)
        m = (f <= 1) & (Y > A_) & (xb >= x0-.01) & (xb <= x1+.01); f_ = f**.86; o |= m; t_[m] = f_[m]; p_[m] = q; rg = (f_*7).astype(int); br = f_*7-rg; tn = np.full((H, W), (1, 2, 3)[q]); j_ = br > .84; tu = (np.mod(xb+rg*4+40, 8) < 1.1) & (br > .2); hb = (br < .24) & (np.mod(xb+rg*11+80, 17) < 9); tn = np.where(j_ | tu, tn-1, np.where(hb, tn+1, tn)); met(m, T[np.clip(tn, 0, len(T)-1)])
    trait(o)
    for x in (-K, K):      # les arêtes
        for y in range(A_+2, E+7): q = round(cx+x*(y-A_)/(E+7-A_)); a[y, q, :3] = T[min(len(T)-1, 3+(x > 0))]; a[y, q, 3] = 255
    g = o & ~np.roll(o, -1, 0); met(g | np.roll(g, -1, 0) & o, T[0]); m = corps & ~o & (np.roll(o, 3, 0) | np.roll(o, 2, 0) | np.roll(o, 1, 0)); a[m, :3] = (a[m, :3]*.45).astype(int)      # l'égout, et son ombre sur la lanterne
    b = np.zeros((9, 7, 4), int); b[1:8, 1:6] = (240, 192, 72, 255); b[1:4, 3:5, :3] = (255, 240, 160); b[1:8, 1, :3] = (156, 92, 16); b[(0, 0, -1, -1), (0, -1, 0, -1)] = 0; BR.colle(a, BR.cerne(b), cx-3, A_-6)
    rambarde(1, (-84, -60, -36, -12, 12, 36, 60, 84)); return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), cx, F
def phare(stade=2, pays='port', var=0):
    """le phare : une grosse tour ronde qui s'amincit, deux bandes à la couleur du port, trois fenêtres qui montent avec l'escalier, la galerie et la lanterne (`lampe`). La porte est à la taille d'un habitant : c'est le phare qui est grand (R, 28/12 : « rends le phare plus gros »)"""
    H = 180; k = .62; y = -30; T_ = lambda z0, z1, p, m, t='uni', **q: tour(0, y, z0, z1, p, m, t, k_=k, **{'g': groupe(), 'dt': 1, **q}); g = groupe(); w = lambda z: 36-11*(z-12)/(H-12)      # la demi-largeur du fût, à chaque hauteur
    L = [T_(0, 12, ((0, 43), (12, 42)), PIERRE, 'briques', h=9, l=15, r=43), T_(12, H, ((12, 36), (H, 25)), PLANCHE, 'briques', g=g, h=8, l=14, r=32)]
    L += [T_(a, b, ((a, w(a)+.6), (b, w(b)+.6)), VIOLET, 'briques', g=g, h=8, l=14, r=32, dt=0) for a, b in ((74, 98), (132, 156))]
    L += [T_(z-1.3, z+1.3, ((z-1.3, w(z)+1.5), (z+1.3, w(z)+1.5)), gam('0c4a5c 1c8aa0 3cc4d4 80e8ec c8fcf8'), g=groupe(), dt=1) for q in ((74, 98), (132, 156)) for z in q]      # le liseré cyan du port, au bord des bandes (R, 28/12)
    def vitres(im, ox, oy):
        """les fenêtres : un cadre de pierre, le verre éclairé du dedans, plus clair au cœur, son croisillon, son appui ; puis la lampe"""
        d = im.load(); T, V = gam('2c2c34 5c5a64 8c8a90 b4b0ac d8d2c8'), gam('6a2c10 a84c18 e88424 f8b84c ffeeb0')
        for x, z in ((8, 58), (-8, 106), (5, 140)):
            X, Y_ = ox+x, round(oy+y+k*(w(z)**2-x*x)**.5-z); G = ('..kkkkkkkk..', '.k44444443k.', 'k4433333332k', 'k43kkkkkk32k', 'k3kabkkbak2k', 'k3kbckkcbk2k', 'k3kcdkkdck2k', 'k3kdekkedk2k', 'k3kkkkkkkk2k', 'k3kdekkedk2k', 'k3kcdkkdck2k', 'k3kccKKcck2k', 'k3kbckkcbk1k', 'k3kkkkkkkk1k', 'k3222222211k', 'k4444444443k', 'k2222222221k', 'kkkkkkkkkkkk')
            for j, l in enumerate(G):
                for i, q in enumerate(l):
                    if q != '.': d[X-6+i, Y_-18+j] = (0, 0, 0, 255) if q == 'k' else (58, 30, 14, 255) if q == 'K' else (tuple(T[int(q)][:3]) if q.isdigit() else tuple(V['abcde'.index(q)][:3]))+(255,)
        l, lx, ly = lampe(pays); im.alpha_composite(l, (ox-lx, oy+y-H-6-ly))
    return rends(L+[dict(q, y0=q['y0']-4, y1=q['y1']-4) for q in porte(0, stade=2)], 150, 346, peint=(vitres,))
def muraille(stade=2, pays='plaines', var=0):
    """un pan de muraille et sa porte, entre deux tours"""
    P = PAYS[pays]; L = tour_(-120, 120, -16, 0, 46, stade=stade)
    for x in (-34, 34): L += tour_(x-15, x+15, -26, 7, 68, stade=stade)+banniere(x, 60, 8, P['tissu'], P['accent'], w=13, h=32)
    return rends(L+herse(0, 0, 28, 36), 270, 160)
def tourelle(stade=2, pays='plaines', var=0):
    """une tour de la muraille, à ses portes ; var 1 : plus basse"""
    P = PAYS[pays]; h = 72-24*var; return rends(tour_(-20, 20, -34, 0, h, stade=stade)+banniere(0, h-6, 1, P['tissu'], P['accent'], w=15, h=28 if var else 34)+(meurtriere(0, 0, 8) if not var else []), 90, 150)
@functools.lru_cache(None)
def roc_(l, h, g): W_, H_ = l+60, h+90; return R_.rocher([R_.bloc(0, -min(l, 60)*.35, l, min(l, 60)*.62, h, 700+g*7+l+h, .12, .84, irr=.75)], 700+g*7+l+h, taille=(W_, H_, W_//2, H_-18)), W_//2, H_-18
def adosse(f):
    """aux montagnes, un bâtiment s'appuie à un rocher : un grand derrière un coin du toit, deux petits à son pied (dedans, la même roche monte derrière le mur : `Salle(roche=…)`)"""
    def g(stade=1, pays='plaines', var=0):
        im, ox, oy = f(stade, pays, var=var)
        if pays != 'montagnes': return im, ox, oy
        a = np.array(im)[..., 3] == 255; r0 = int(np.nonzero(a.sum(1) > 40)[0][0]); X = np.nonzero(a[oy-62:oy-44].sum(0) > 8)[0]; r1 = int(np.nonzero(a.any(1))[0][0]); haut = oy-r0; n = len(f.__name__)+stade*3+var*5
        c = [q[1] for q in im.portes if q[0] == 'cote']; d = float(np.mean(np.nonzero(a[r1:r1+14].any(0))[0]))-(X[0]+X[-1])/2; s = -c[0] if c else (-1 if d > 6 else 1 if d < -6 else 1 if n % 2 else -1); x = int(X[-1] if s > 0 else X[0])      # jamais du côté de la porte ; loin de ce qui dépasse (cheminée, tour)
        P = 40; fond = Image.new('RGBA', (im.width+2*P, im.height+P), (0, 0, 0, 0)); ox, oy = ox+P, oy+P
        [R_.ombre(fond, P+x+s*dx-4, oy+dy+1, l, h) for dx, dy, l, h in ((13, -20, 50, 16), (17, -8, 32, 11))]
        for dx, dy, l, h, k in ((-10, -34, 74, round(haut*.62), 1), (13, -20, 38, round(haut*.34), 2), (17, -8, 22, 14, 3)): i, cx, cy = roc_(l, h, n*4+k); fond.alpha_composite(i, (max(0, P+x+s*dx-cx), max(0, oy+dy-cy)), (max(0, -(P+x+s*dx-cx)), max(0, cy-oy-dy)))
        fond.alpha_composite(im, (P, P)); fond.portes = im.portes; return fond, ox, oy
    return g
maison_nue, maison, taverne, caserne, tissage = maison, adosse(maison), adosse(taverne), adosse(caserne), adosse(tissage)
BATIMENTS = dict(tourelle=tourelle, maison=maison, outilleur=outilleur, moulin=moulin, tissage=tissage, taverne=taverne, auberge=auberge, caserne=caserne, halle=halle, grange=grange, guet=guet, chateau=chateau, donjon=donjon, etal=etal, puits=puits, reverbere=reverbere, brasero=brasero, feu=feu, cabane=cabane, tente=tente, grotte=grotte, poste=poste, phare=phare, muraille=muraille)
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
PLANCHES = {f'facades-{p}': [f'maison:1:{p}', f'maison:2:{p}:1', f'maison:3:{p}', f'maison:1:{p}:2', f'maison:2:{p}:2', f'maison:3:{p}:2', *{'plaines': ['outilleur:1', 'outilleur:2', 'outilleur:3', 'moulin:1', 'moulin:2', 'moulin:3', 'taverne:1', 'taverne:2', 'taverne:3', 'caserne:1', 'caserne:2', 'caserne:3', 'grange:1', 'guet:2', 'etal:1', 'puits:2'], 'montagnes': [f'{n}:{k}:montagnes' for n in ('tissage', 'taverne', 'caserne') for k in (1, 2, 3)]+['guet:2:montagnes', 'etal:1:montagnes', 'puits:2:montagnes'], 'port': ['guet:2:port', 'phare:2', 'etal:1:port', 'puits:2:port']}[p]] for p in ('plaines', 'montagnes', 'port')}
PLANCHES['facades-lieux'] = ['chateau:3', 'donjon:3:montagnes', 'halle:2:hors', 'auberge:2:hors', 'muraille:2:plaines', 'muraille:3:montagnes']; PLANCHES['facades-camps'] = ['cabane:1', 'grotte:1:hors:0', 'grotte:1:hors:1', 'grotte:1:hors:2', 'tente:1', 'poste:1', 'feu:1:hors', 'brasero:1', 'reverbere:1', 'reverbere:3']
PLANCHES['facades-de-cote'] = ['maison:1:plaines:3', 'maison:2:montagnes:4', 'maison:3:port:3', 'maison:1:montagnes:5', 'maison:2:plaines:6', 'maison:3:port:5', 'taverne:1:plaines:1', 'taverne:2:port:2', 'taverne:3:montagnes:1', 'tissage:1:montagnes:1', 'tissage:3:montagnes:1', 'tourelle:2:plaines', 'tourelle:2:port:1', 'tourelle:3:montagnes']
if __name__ == '__main__':
    v = sys.argv[1:]
    for n, l in ({v[0]: v[1:]} if len(v) > 1 else {k: PLANCHES[k] for k in v or PLANCHES}).items(): a = planche(l); a.resize((a.width*2, a.height*2), 0).convert('RGB').save(n if '/' in n else art_(n+'.png'))
