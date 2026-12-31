"""La cathédrale des montagnes aux paliers 1 (le bois) et 2 (la pierre et le bois), à juger (31/12). Même place, même pont, mêmes portes, même jardin qu'au palier 3 validé (`cathedrale.py`, `ile_tresor.py`) : seul ce qui est bâti change.
Palier 1 : une église de bois sur des pieds de pierre brute, ses toits en gradins. Palier 2 : la brique bleue jusqu'à mi-hauteur, des étages de colombage, ni or ni herse. Tout est bâti d'un seul coup (un seul `rend`), dans le repère de l'île : deux corps qui se touchent n'ont qu'un trait."""
import sys; sys.dont_write_bytecode = True
import cathedrale as Q, porte_cote as PO, ile_tresor as IT
from cathedrale import *
from volumes import rondin
DC, XP, FONCE = IT.DC, IT.XP, MR.FONCE; YG = IT.YG      # la cathédrale, le pont, le mur de sa porte
ZC = {1: 84, 2: 118}; HT = {1: 134, 2: 144}      # les tours de la porte du pont : assez hautes pour une porte de garde sur le chemin de ronde (R, 31/12)
MR.TUILE = TUILE
def toit_rouge(w, D, h, p, y, stade, e=8, x=DC): return pignon(x-w, x+w, D, h, 'roi_m', y, p=p, e=e, dx=4, mur=False, stade=stade)
def triangle(w, D, hb_, p, y, m, t, x=DC, **k): s = hb_+p*w; return taille([(p, 0, 1, s+p*x), (-p, 0, 1, s-p*x), (0, 1, 0, y), (0, -1, 0, D-y), (0, 0, -1, -hb_)], m, t, groupe(), dt=1, **k)
def porte_poule(x, z, bois):
    m = PO.bois if bois else PO.pierre; V, P = -57, -104
    return PO.cadre(x, V, z+4, h=25, e=11, m=m)+PO.marche(x, V, z, s=22, m=m)+PO.auvent(x, V, z+33, 21, 24, .4)+PO.cadre(x, P, z+16, 6, 10, 10, m, 2, 4, 3)+PO.echelle(x+6, P, z, 4)      # un peu plus sortie qu'au palier 3 : le toit du clocher déborde
def rambarde_(u, a, b, z): v, Q.ZC = Q.ZC, z; L = Q.rambarde(u, a, b); Q.ZC = v; return L
def jardin_(L, x0, x1, y0, z, m): a, b, c, d = x0, x1, y0, -16; L += TR.cour_haute(a, b, c, d, z, m); return a, b, c, d
def corps(palier):
    I = Image.new('RGBA', (IT.W, IT.H)); f = palier2 if palier == 2 else palier1; L, P = f()
    im, ox, oy = RP.rends(L, 1240, 700, bas=60, peint=P); im = dalle_(ombre_nue(im)); I.alpha_composite(im, (IT.OX-ox, IT.OY-oy)); I = IT.voute(I)
    if palier == 2: I = IT.chemin(I, IT.OX+XP-60, IT.OX+XP+60, IT.OY+YG-IT.PR+9-84, IT.OY+YG-84-13)
    n = np.array(I); fond = IT.OY+YG-(97 if palier == 2 else 96)      # de chaque côté du chemin de ronde, la porte de la tour, la même qu'au palier 3 ; son pied passe derrière le parapet de devant
    for s in (-1, 1):
        q = Q.arc_cote(-s); h_, l_ = q.shape[:2]; X0 = IT.OX+XP+s*61-(l_ if s > 0 else 0); y0 = fond-h_; z = q[..., 3] > 0; n[y0:fond, X0:X0+l_][z] = q[z]
    I = Image.fromarray(n)
    if palier == 2: a = np.array(I); m = (a[:, IT.OX-140, :3].max(-1) < 8) & (a[:, IT.OX-139, :3].max(-1) < 8) & (np.abs(np.arange(len(a))-IT.OY+28) < 32); a[m, IT.OX-140] = 0; I = Image.fromarray(a)      # un seul trait au bord du clocher
    return I, IT.OX, IT.OY
def pancartes(im, ox, oy, *q): [CM.accroche(im, round(ox+x), round(oy+y), n) for x, y, n in q]
def palier2():
    z = ZC[2]; L = []; w, D, h, p = 78, 172, 172, 1.1
    # la nef : la brique, son pignon, la rosace
    L += [mur(DC-w-4, DC+w+4, -D, 0, 0, h), pave(DC-w, DC+w, 0, 3, 0, 14, CREME, 'maconne', h=8, l=25, g=groupe(), dt=0), triangle(w, D, h, p, 0, SOMBRE, 'maconne', h=7, l=19)]+toit_rouge(w, D, h, p, 0, 2)+pose_tampon(RP.arche(70, 82, 'vantaux', None, 'montagnes', ep=13, k=1.1), DC, 0, 0, 5)+pose_tampon(rosace(41, 4), DC, 114, 0, 4)
    F = []
    for s in (-1, 1):      # les deux clochers : de brique jusqu'à la nef, puis un étage de colombage et sa flèche
        x = DC+s*126; a, b = x-46, x+46; hb = 200; L += [mur(a, b, -136, 6, 0, hb), pave(a-3, b+3, -2, 10, 0, 14, CREME, 'maconne', h=8, l=25, g=groupe(), dt=0)]+chaine(a, b, 6, 14, hb-12)+pose_tampon(verriere(21, 88, 5), x, 80, 6)+[q for u in (-16, 16) for q in pose_tampon(RP.fente(), x+u, 34, 6)]
        L += MR.etage_bois(a-2, b+2, 7, 143, hb, 46, 24, fen=(1, 2), libre=(a+4, b-4)); T_, ar = coiffe(a-2, b+2, -136, 9, hb+46, CREME, 2.1); L += T_; F.append(ar)
    # la chambre forte, son jardin
    x0, x1, y0 = DC+172, DC+424, -206; m = (x0+x1-30)/2; L += TR.bloc(x0, x1+14, y0, 0, z, pied=16, merlons=((x0+4, x1-34),))
    for u in (-52, 52): L += pose_tampon(RP.arche(72, 66, 'coffres', 'basse', 'montagnes', rails=(69, 34, 7)), m+u, 18, 1, 4)
    L += [pave(x0, x1, y0, y0+9, z, z+14, SOMBRE, 'maconne', h=7, l=19, g=groupe(), dt=1)]+RP.crenele(x0, x1-26, y0+9, z+14, CREME)+rambarde_(x1-8.5, y0+20, -26, z)
    L += ronde(TR, x1-4, y0+10, 17, z+50, z+8, 6, 9)+ronde(TR, x1-4, -6, 28, z+58, 18, 8, 11)
    J = jardin_(L, x0+12, x1-26, y0+18, z, CREME); L += porte_poule(x0+1, z+3, False)
    # l'armurerie : une tour carrée, son étage de bois, sa flèche
    u, v, y = XP-284, XP-126, -26; xa = (u+v)/2; za = 124; L += TR.bloc(u, v, y-112, y, za, pied=14, merlons=(), dep=0)+pose_tampon(RP.arche(68, 66, 'vantaux', None, 'montagnes'), xa, 0, y, 5)+[q for s in (-1, 1) for q in RP.contrefort(xa+s*62, y, za-22, SOMBRE, CREME)]
    L += MR.etage_bois(u-3, v+3, y+1, 114, za, 50, 26, fen=(0, 2, 3, 5), libre=(u+4, v-4)); T_, ar = coiffe(u-3, v+3, y-113, y+4, za+50, CREME, 1.4); L += T_; F.append(ar)
    # la porte du pont : la même arche, deux tours carrées et crénelées
    L += [pave(XP-134, XP+138, YG-IT.PR, YG, 0, 84, SOMBRE, 'maconne', h=7, l=19, g=groupe(), dt=1), pave(XP-134, XP+138, YG-IT.PR, YG+3, 0, 12, CREME, 'maconne', h=12, l=25, g=groupe(), dt=1), pave(XP-62, XP+62, YG-5, YG, 84, 89, CREME, 'maconne', h=5, l=23, g=groupe(), dt=1)]+RP.crenele(XP-60, XP+60, YG-IT.PR+9, 84, CREME)+RP.crenele(XP-60, XP+60, YG, 84, CREME)+pose_tampon(RP.arche(100, 64, 'ombre', None, 'montagnes', ep=10, k=.5), XP, 0, YG, 5)
    for s in (-1, 1): a, b = sorted((XP+s*61, XP+s*123)); L += TR.bloc(a, b, YG-IT.PR, YG+6, HT[2], pied=12, merlons=((a, b),))+RP.crenele(a, b, YG-IT.PR+9, HT[2], CREME)
    def peint(im, ox, oy):
        for ar in F: ar(im, ox, oy)
        TR.jardin(im, round(ox+(J[0]+J[1])/2), oy, J[0]-(J[0]+J[1])/2, J[1]-(J[0]+J[1])/2, J[2], J[3], z+3, True, banc=46, palier=2)
        pancartes(im, ox, oy, (m, -80, 'coffre'), (xa, y-81, 'epee')); e = FO.img(FO.etendard('montagnes', 52))
        for s in (-1, 1): im.alpha_composite(e, (round(ox+XP+s*91-e.width/2), round(oy+YG+6-HT[2]+18)))
        TR.sur_rond(im, ox, oy, x1-4, -6, 29, 50, FO.img(FO.etendard('montagnes', 50)))
    return L, [peint]
# ─── palier 1 : le bois d'abord, posé sur la pierre brute du royaume (R, 31/12 : « pas entièrement en pierre, première composante en bois, mais de la pierre pourrait aider à ce que ça passe mieux ») : pieds, angles, portails et tours de pierre, tout le haut en planches ───
BRUTE = MR.gam('3c3a40 5a5860 7e7c84 a4a2a6 cac8c8'); PIERRE_ = dict(h=8, l=17)
TR1 = module('tresor', 'montagnes', S_=BRUTE, C_=CREME, RP=Q.RPm(), CREPI=CHENE)
def brut(a, b, y0, y1, z0, z1): return pave(a, b, y0, y1, z0, z1, BRUTE, 'maconne', g=groupe(), dt=1, **PIERRE_)
def corps_brut(a, b, D, y, h, pied=12): return [brut(a, b, y-D, y, 0, h), pave(a-2, b+2, y-4, y+3, 0, pied, CREME, 'maconne', h=pied, l=25, g=groupe(), dt=0)]+chaine(a, b, y, pied, h-3)
def rebord(a, b, y0, y1, z, h=9): return pave(a, b, y0, y1, z, z+h, CREME, 'maconne', h=h, l=23, g=groupe(), dt=1)
ROSE = MR.gam('500050 780078 a000a0 c800c8 f000f0')      # repère : devient les dalles des tours (`dalle_`)
def dalle_(im):
    """le sol des tours rondes : des dalles de pierre en rangs décalés (R, 31/12 : « moche la couleur unie, et la couleur terre pas fan »)"""
    a = np.array(im); r, g, b = [a[..., k].astype(int) for k in range(3)]; m = (a[..., 3] == 255) & (r > 60) & (abs(r-b) < 8) & (g < r//3); Y, X = np.mgrid[:a.shape[0], :a.shape[1]]; j = Y//8; u = X+j*7; i = u//15; T = np.array([(150, 158, 174), (166, 174, 190), (136, 144, 160)])
    c = T[(i*5+j*3) % 7 % 3].astype(float); c[(Y % 8 == 1) & (u % 15 > 1) & (u % 15 < 9)] = (196, 204, 218); c[(Y % 8 == 0) | (u % 15 == 0)] = (92, 100, 116); a[m, :3] = c[m]; return Image.fromarray(a)
def ronde(T, x, y, r, h, pied, n, larg):
    """une tour ronde ouverte : le fût du trésor, des dalles, des créneaux bas et espacés (R, 31/12)"""
    L = T.tour_(x, y, r, h, pied=pied, cordons=(), couronne=n, larg=larg, dore=False); A, M = L[:-n], L[-n:]
    return A+[tour(x, y, h, h+.6, ((h, r+2.5), (h+.6, r+2.5)), ROSE, 'uni', g=groupe(), k_=.62, dt=0)]+[dict(q, z1=h+7) for q in M]
def coiffe(a, b, y0, y1, z, m, p, i=12, lant=16, t='maconne'):
    """le haut d'un clocher : une terrasse au nu du mur, puis une lanterne de bois et sa flèche, en retrait. Rien ne déborde au-dessus du jardin (R, 31/12 : « en termes de 3D la jonction n'a aucun sens »)"""
    T_, ar = MR.fleche(a+i, b-i, y0+i, y1-i, z+7+lant, p, 4); return [pave(a, b, y0, y1, z, z+7, m, t, g=groupe(), dt=1, **(dict(h=7, l=23) if t == 'maconne' else dict(long=60)))]+MR.pans(a+i, b-i, y0+i, y1-i, z+7, z+7+lant)+T_, ar
def bois_(w, D, h, p, y, **k): return triangle(w, D, h, p, y, CHENE, 'bois', axe=(0, 0, 1), lame=7, **k)
def mixte(a, b, y0, y, zp, h): return corps_brut(a, b, y-y0, y, zp)+MR.pans(a-2, b+2, y0, y+2, zp, h)
def palier1():
    z = ZC[1]; L = []; w, D, h, p = 78, 172, 118, 1.2; F = []
    # la nef : un pied de pierre, des planches, son pignon ; au-dessus du faîte, un second corps, puis la flèche ; le porche a des piles de pierre
    L += [brut(DC-w-4, DC+w+4, -D, 0, 0, 58), pave(DC-w, DC+w, 0, 3, 0, 12, CREME, 'maconne', h=12, l=25, g=groupe(), dt=0)]+MR.pans(DC-w-3, DC+w+3, -D, 0, 58, h)+[bois_(w, D, h, p, 0)]+toit_rouge(w, D, h, p, 0, 1)
    s_ = h+p*w; a = 44; h2 = s_+22; yb, Db = -52, 84; L += MR.pans(DC-a, DC+a, yb-Db, yb, h, h2)+[bois_(a, Db, h2, p, yb)]+toit_rouge(a, Db, h2, p, yb, 1)+pose_tampon(MR.fenetre_bois(17, 21), DC, h2+2, yb, 3)
    zt = h2+p*a-6; L += MR.pans(DC-17, DC+17, yb-60, yb-28, zt-20, zt+30); T_, ar = MR.fleche(DC-17, DC+17, yb-60, yb-28, zt+32, 2.3, 7); L += T_; F.append(ar)
    L += pose_tampon(rosace(30, 3), DC, 119, 0, 4)+[brut(DC-46, DC+46, 0, 12, 0, 78), bois_(46, 12, 78, .62, 12)]+chaine(DC-46, DC+46, 12, 0, 74)+toit_rouge(46, 12, 78, .62, 12, 1, e=5)+pose_tampon(RP.arche(54, 62, 'vantaux', None, 'montagnes', ep=9, k=1.05), DC, 0, 12, 5)
    for s in (-1, 1):      # deux clochers : la pierre jusqu'aux meurtrières, puis les planches
        x = DC+s*126; a, b = x-46, x+46; hb = 214; L += mixte(a, b, -136, 6, 62, hb)+[pave(a, b, 8, 10, 146, 151, FONCE, 'bois', g=groupe(), dt=1)]+pose_tampon(verriere(21, 56, 5), x, 78, 8, 3)+[q for u in (-18, 18) for q in pose_tampon(MR.fenetre_bois(17, 21), x+u, 170, 8, 3)]+[q for u in (-16, 16) for q in pose_tampon(RP.fente(), x+u, 28, 6, 3)]
        T_, ar = coiffe(a-2, b+2, -136, 9, hb, CREME, 1.95); L += T_; F.append(ar)
    # la chambre forte : des piles de pierre autour des barreaux, une poutre, les pieux font le tour du jardin entre deux tours de pierre
    x0, x1, y0 = DC+172, DC+424, -206; m = (x0+x1-30)/2; L += TR1.bloc(x0, x1+3, y0, 0, z-12, pied=12, merlons=())+[pave(x0, x1-4, y0+6, -4, z-12, z, FONCE, 'uni', g=groupe(), dt=0)]+MR.palis(x0, x1-30, 1, z-14, z+12, liens=(.3,))+MR.palis(x0, x1-22, y0, z-4, z+20, liens=())+[MR.tronc(x1-5, y0+26+k*9.5, z-16, z+18+(k % 3 == 1)*2, 6, dt=k % 2) for k in range(17)]      # à gauche, pas de pieux : la cathédrale ferme déjà ce côté (R, 31/12)
    for q in (-1, 1): L += pose_tampon(TR.baie(66, 54, 'coffres'), m+q*54, 12, 1, 4)
    L += ronde(TR1, x1-4, y0+10, 17, z+40, z+8, 6, 9)+ronde(TR1, x1-4, -6, 26, z+46, 14, 8, 11)
    J = jardin_(L, x0+12, x1-26, y0+18, z, MR.BLOND); L += porte_poule(x0+1, z+3, False)
    # l'armurerie : la même construction que les clochers, en plus large ; la tour de la porte bute contre son mur
    u, v, y = XP-270, XP-124, -30; xa = (u+v)/2; za = 160; L += mixte(u, v, y-108, y, 68, za)+[pave(u, v, y+2, y+4, 112, 117, FONCE, 'bois', g=groupe(), dt=1)]+pose_tampon(RP.arche(56, 56, 'vantaux', None, 'montagnes', ep=9), xa, 0, y, 4)+[t for q in (-44, 0, 44) for t in pose_tampon(MR.fenetre_bois(17, 21), xa+q, 128, y+2, 2.4)]
    T_, ar = coiffe(u-2, v+2, y-108, y+3, za, CREME, 1.35); L += T_; F.append(ar)
    # la porte du pont : l'arche et le bas des tours en pierre ; en haut, des planches et des pieux
    L += [brut(XP-134, XP+138, YG-IT.PR, YG, 0, 78), pave(XP-134, XP+138, YG-IT.PR+4, YG-6, 78, 80, MR.SOL, 'bois', lame=8, long=52, g=groupe(), dt=0)]+MR.palis(XP-62, XP+62, YG, 74, 94, 5, liens=(.5,))+MR.palis(XP-62, XP+62, YG-IT.PR, 76, 94, 5, liens=())+pose_tampon(RP.arche(100, 60, 'ombre', None, 'montagnes', ep=10, k=.45), XP, 0, YG, 5)
    for s in (-1, 1):
        a, b = sorted((XP+s*61, XP+s*123)); L += mixte(a, b, YG-IT.PR, YG+6, 58, HT[1])+[pave(a+1, b-1, YG-IT.PR+4, YG+4, HT[1], HT[1]+2, MR.SOL, 'bois', lame=8, long=40, g=groupe(), dt=0)]+MR.palis(a-1, b+1, YG+8, HT[1]-4, HT[1]+16, 5, liens=(.5,))+MR.palis(a-1, b+1, YG-IT.PR, HT[1]-2, HT[1]+16, 5, liens=())+[MR.tronc(x, YG+8-k*9.5, HT[1], HT[1]+16+(k % 2)*2, 5, dt=k % 2) for x in (a+4, b-4) for k in range(1, int((IT.PR+4)/9.5))]
    def peint(im, ox, oy):
        for ar in F: ar(im, ox, oy)
        TR.jardin(im, round(ox+(J[0]+J[1])/2), oy, J[0]-(J[0]+J[1])/2, J[1]-(J[0]+J[1])/2, J[2], J[3], z+3, True, banc=46, palier=1)
        pancartes(im, ox, oy, (m, -34, 'coffre'), (xa, y-76, 'epee')); e = FO.img(FO.etendard('montagnes', 46))
        for s in (-1, 1): im.alpha_composite(e, (round(ox+XP+s*91-e.width/2), round(oy+YG+8-HT[1]+6)))
        TR.sur_rond(im, ox, oy, x1-4, -6, 27, 42, e)
    return L, [peint]
if __name__ == '__main__':      # python3 cathedrale_paliers.py : les deux corps, rangés à côté de celui du palier 3 (art/kit)
    from PIL import PngImagePlugin as PP
    for k in (int(v) for v in (sys.argv[1:] or (1, 2))): im, x, y = corps(k); b = im.getbbox(); t = PP.PngInfo(); t.add_text('pied', f'{x-b[0]},{y-b[1]}'); im.crop(b).save(IT.FICHIERS['corps'].replace('.png', f'-{k}.png'), pnginfo=t, optimize=True)
