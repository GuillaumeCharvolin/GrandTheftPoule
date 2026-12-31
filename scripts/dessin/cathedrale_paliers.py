"""La cathédrale des montagnes aux paliers 1 (le bois) et 2 (la pierre et le bois), à juger (31/12). Même place, même pont, mêmes portes, même jardin qu'au palier 3 validé (`cathedrale.py`, `ile_tresor.py`) : seul ce qui est bâti change.
Palier 1 : une église de bois debout, ses toits en gradins. Palier 2 : la brique bleue jusqu'à mi-hauteur, des étages de colombage, ni or ni herse. Tout est bâti d'un seul coup (un seul `rend`), dans le repère de l'île : deux corps qui se touchent n'ont qu'un trait."""
import sys; sys.dont_write_bytecode = True
import cathedrale as Q, porte_cote as PO, ile_tresor as IT
from cathedrale import *
from volumes import rondin
DC, XP, FONCE = IT.DC, IT.XP, MR.FONCE; YG = -140      # la cathédrale, le pont, le mur de sa porte
ZC = {1: 84, 2: 118}; MR.TUILE = TUILE
BOIS_ = {tuple(q[:3]): tuple(w[:3]) for q, w in zip(CREME, MR.gam('2a1a0e 4c321a 6f4c2a 946a3c b88a54'))}
def boise(a):
    a = np.array(a)
    for q, w in BOIS_.items(): a[(a[..., :3] == q).all(-1), :3] = w
    return a
def rondins(x, y, r, h):
    """une tour de rondins : son plancher est plus bas que ses pointes"""
    L = MR.tour_rondins(x, y, r, h, tete=False); L[0] = tour(x, y, 0, h-13, ((0, r-3), (h-13, r-3)), MR.SOL, 'uni', g=groupe(), k_=.62); return L
def toit_rouge(w, D, h, p, y, stade, e=8, x=DC): return pignon(x-w, x+w, D, h, 'roi_m', y, p=p, e=e, dx=4, mur=False, stade=stade)
def triangle(w, D, hb_, p, y, m, t, x=DC, **k): s = hb_+p*w; return taille([(p, 0, 1, s+p*x), (-p, 0, 1, s-p*x), (0, 1, 0, y), (0, -1, 0, D-y), (0, 0, -1, -hb_)], m, t, groupe(), dt=1, **k)
def rose_bois(R):
    """la rosace du palier 1 : le même verre, son anneau de chêne"""
    return boise(Q.rosace(R, 3))
def baie_ouverte(w, h, c=8):
    """le passage du palier 1 : deux poteaux, une poutre, l'ombre (sous elle on voit le sol, comme sous l'arche)"""
    a = TR.baie(w, h, 'porte', c).copy(); H, W_ = a.shape[:2]; a[c:, c:W_-c, :3] = (14, 12, 20); return a
def porte_poule(x, z, bois):
    m = PO.bois if bois else PO.pierre; V, P = -57, -104
    return PO.cadre(x, V, z+4, h=25, e=11, m=m)+PO.marche(x, V, z, s=22, m=m)+PO.auvent(x, V, z+33, 21, 24, .4)+PO.cadre(x, P, z+16, 6, 10, 10, m, 2, 4, 3)+PO.echelle(x+6, P, z, 4)      # un peu plus sortie qu'au palier 3 : le toit du clocher déborde
def rambarde_(u, a, b, z): v, Q.ZC = Q.ZC, z; L = Q.rambarde(u, a, b); Q.ZC = v; return L
def jardin_(L, x0, x1, y0, z, m): a, b, c, d = x0, x1, y0, -16; L += TR.cour_haute(a, b, c, d, z, m); return a, b, c, d
def corps(palier):
    I = Image.new('RGBA', (IT.W, IT.H)); f = palier2 if palier == 2 else palier1; L, P = f()
    im, ox, oy = RP.rends(L, 1240, 700, bas=60, peint=P); im = ombre_nue(im); I.alpha_composite(im, (IT.OX-ox, IT.OY-oy)); I = IT.voute(I)
    if palier == 2: I = IT.chemin(I, IT.OX+XP-60, IT.OX+XP+60, IT.OY+YG-IT.PR+9-84, IT.OY+YG-84-13)
    if palier == 2: a = np.array(I); m = (a[:, IT.OX-140, :3].max(-1) < 8) & (a[:, IT.OX-139, :3].max(-1) < 8) & (np.abs(np.arange(len(a))-IT.OY+52) < 56); a[m, IT.OX-140] = 0; I = Image.fromarray(a)      # un seul trait au bord du clocher
    return I, IT.OX, IT.OY
def pancartes(im, ox, oy, *q): [CM.accroche(im, round(ox+x), round(oy+y), n) for x, y, n in q]
def palier2():
    z = ZC[2]; L = []; w, D, h, p = 78, 172, 172, 1.1
    # la nef : la brique, son pignon, la rosace
    L += [mur(DC-w-4, DC+w+4, -D, 0, 0, h), pave(DC-w, DC+w, 0, 3, 0, 14, CREME, 'maconne', h=8, l=25, g=groupe(), dt=0), triangle(w, D, h, p, 0, SOMBRE, 'maconne', h=7, l=19)]+toit_rouge(w, D, h, p, 0, 2)+pose_tampon(RP.arche(70, 82, 'vantaux', None, 'montagnes', ep=13, k=1.1), DC, 0, 0, 5)+pose_tampon(rosace(41, 4), DC, 114, 0, 4)
    F = []
    for s in (-1, 1):      # les deux clochers : de brique jusqu'à la nef, puis un étage de colombage et sa flèche
        x = DC+s*126; a, b = x-46, x+46; hb = 166; L += [mur(a, b, -88, 6, 0, hb), pave(a-3, b+3, -88, 10, 0, 14, CREME, 'maconne', h=8, l=25, g=groupe(), dt=0)]+chaine(a, b, 6, 14, hb-12)+pose_tampon(verriere(21, 58, 5), x, 78, 6)+[q for u in (-16, 16) for q in pose_tampon(RP.fente(), x+u, 34, 6)]
        L += MR.etage_bois(a-2, b+2, 7, 92, hb, 46, 24, fen=(1, 2), libre=(a+4, b-4)); T_, ar = MR.fleche(a-2, b+2, -86, 13, hb+48, 1.85, 4); L += T_; F.append(ar)
    # la chambre forte, son jardin
    x0, x1, y0 = DC+172, DC+424, -206; m = (x0+x1-30)/2; L += TR.bloc(x0, x1+14, y0, 0, z, pied=16, merlons=((x0+4, x1-34),))
    for u in (-52, 52): L += pose_tampon(RP.arche(72, 66, 'coffres', 'basse', 'montagnes', rails=(69, 34, 7)), m+u, 18, 1, 4)
    L += [pave(x0, x1, y0, y0+9, z, z+14, SOMBRE, 'maconne', h=7, l=19, g=groupe(), dt=1)]+RP.crenele(x0, x1-26, y0+9, z+14, CREME)+rambarde_(x1-8.5, y0+20, -26, z)
    L += TR.tour_(x1-4, y0+10, 14, z+50, pied=z+8, cordons=(), couronne=7, larg=9, dore=False)+TR.tour_(x1-4, -6, 28, z+58, pied=18, cordons=(z-4,), couronne=9, larg=12, dore=False)
    J = jardin_(L, x0+12, x1-26, y0+18, z, CREME); L += porte_poule(x0+1, z+3, False)
    # l'armurerie : une tour carrée, son étage de bois, sa flèche
    u, v, y = XP-284, XP-132, -26; xa = (u+v)/2; za = 124; L += TR.bloc(u, v, y-112, y, za, pied=14, merlons=())+pose_tampon(RP.arche(68, 66, 'vantaux', None, 'montagnes'), xa, 0, y, 5)+[q for s in (-1, 1) for q in RP.contrefort(xa+s*67.5, y, za-22, SOMBRE, CREME)]
    L += MR.etage_bois(u-3, v+3, y+1, 114, za, 50, 26, fen=(0, 2, 3, 5), libre=(u+4, v-4)); T_, ar = MR.fleche(u-3, v+3, y-113, y+7, za+52, 1.55); L += T_; F.append(ar)
    # la porte du pont : la même arche, deux tours carrées et crénelées
    L += [pave(XP-134, XP+138, YG-IT.PR, YG, 0, 84, SOMBRE, 'maconne', h=7, l=19, g=groupe(), dt=1), pave(XP-134, XP+138, YG-IT.PR, YG+3, 0, 12, CREME, 'maconne', h=12, l=25, g=groupe(), dt=1), pave(XP-62, XP+62, YG-5, YG, 84, 89, CREME, 'maconne', h=5, l=23, g=groupe(), dt=1)]+RP.crenele(XP-60, XP+60, YG-IT.PR+9, 84, CREME)+RP.crenele(XP-60, XP+60, YG, 84, CREME)+pose_tampon(RP.arche(100, 64, 'ombre', None, 'montagnes', ep=10, k=.5), XP, 0, YG, 5)
    for s in (-1, 1): a, b = sorted((XP+s*61, XP+s*(134 if s < 0 else 137))); L += TR.bloc(a, b, YG-IT.PR, YG+6, 122, pied=12, merlons=((a, b),))+RP.crenele(a, b, YG-IT.PR+9, 122, CREME)
    def peint(im, ox, oy):
        for ar in F: ar(im, ox, oy)
        TR.jardin(im, round(ox+(J[0]+J[1])/2), oy, J[0]-(J[0]+J[1])/2, J[1]-(J[0]+J[1])/2, J[2], J[3], z+3, True, banc=46, palier=2)
        pancartes(im, ox, oy, (m, -80, 'coffre'), (xa, y-81, 'epee')); e = FO.img(FO.etendard('montagnes', 52))
        for s in (-1, 1): im.alpha_composite(e, (round(ox+XP+s*91-e.width/2), round(oy+YG+6-104)))
        TR.sur_rond(im, ox, oy, x1-4, -6, 29, 50, FO.img(FO.etendard('montagnes', 50)))
    return L, [peint]
def palier1():
    z = ZC[1]; L = []; w, D, h, p = 78, 172, 118, 1.2; F = []
    # la nef de bois debout : ses planches, son pignon, son porche ; au-dessus du faîte, un second corps, puis la flèche
    L += MR.pans(DC-w-3, DC+w+3, -D, 0, 0, h)+[triangle(w, D, h, p, 0, CHENE, 'bois', axe=(0, 0, 1), lame=7)]+toit_rouge(w, D, h, p, 0, 1)
    s_ = h+p*w; a = 44; h2 = s_+22; yb, Db = -52, 84; L += MR.pans(DC-a, DC+a, yb-Db, yb, h, h2)+[triangle(a, Db, h2, p, yb, CHENE, 'bois', axe=(0, 0, 1), lame=7)]+toit_rouge(a, Db, h2, p, yb, 1)+pose_tampon(MR.fenetre_bois(17, 21), DC, h2+2, yb, 3)
    zt = h2+p*a-6; L += MR.pans(DC-17, DC+17, yb-60, yb-28, zt-20, zt+30); T_, ar = MR.fleche(DC-17, DC+17, yb-60, yb-28, zt+32, 2.3, 7); L += T_; F.append(ar)
    L += pose_tampon(rose_bois(30), DC, 104, 0, 4)+MR.pans(DC-44, DC+44, 0, 12, 0, 76)+[triangle(44, 12, 76, .62, 12, CHENE, 'bois', axe=(0, 0, 1), lame=7)]+toit_rouge(44, 12, 76, .62, 12, 1, e=5)+pose_tampon(TR.baie(56, 62), DC, 0, 13, 5)
    for s in (-1, 1):      # deux clochers de planches
        x = DC+s*126; a, b = x-46, x+46; hb = 138; L += MR.pans(a, b, -88, 6, 0, hb)+[pave(a, b, 6, 8, 66, 71, FONCE, 'bois', g=groupe(), dt=1)]+pose_tampon(boise(verriere(21, 44, 5)), x, 82, 6, 3)+[q for u in (-20, 20) for q in pose_tampon(MR.fenetre_bois(), x+u, 30, 6, 3)]
        T_, ar = MR.fleche(a, b, -88, 8, hb+4, 1.95, 4); L += T_; F.append(ar)
    # la chambre forte : des troncs, des barreaux de bois ; les pieux font le tour du jardin
    x0, x1, y0 = DC+172, DC+424, -206; m = (x0+x1-24)/2; L += [pave(x0, x1-14, y0+6, -6, 0, z, FONCE, 'uni', g=groupe(), dt=0)]+MR.palis(x0, x1-38, 0, 0, z+12, liens=(.1, .87))+MR.palis(x0, x1-26, y0, z-4, z+20, liens=())+[MR.tronc(x1-14, y0+24+k*9.5, z-16, z+20+(k % 3 == 1)*2, 6, dt=k % 2) for k in range(17)]
    for q in (-1, 1): L += pose_tampon(TR.baie(66, 54, 'coffres'), m+q*57, 10, 8, 5)
    L += rondins(x1-14, y0+6, 19, z+46)+rondins(x1-14, -8, 24, z+48)
    J = jardin_(L, x0+12, x1-26, y0+18, z, MR.BLOND); L += porte_poule(x0+1, z+3, True)
    # l'armurerie : le poste de guet
    u, v, y = XP-262, XP-134, -34; xa = (u+v)/2; za = 104; L += MR.pans(u, v, y-104, y, 0, za)+pose_tampon(TR.baie(56, 58), xa, 0, y+2, 4)+[pave(u-7, v+7, y-110, y+11, za, za+6, CHENE, 'bois', long=60, g=groupe(), dt=1)]+MR.palis(u-6, v+6, y+7, za+6, za+28, 5, liens=(.5,))+MR.palis(u-6, v+6, y-108, za+6, za+28, 5, liens=())+[MR.tronc(x, y+7-k*9.5, za+6, za+28+(k % 2)*2, 5, dt=k % 2) for x in (u-5, v+5) for k in range(1, 12)]
    a, b = u+12, v-12; L += MR.pans(a, b, y-94, y-12, za+6, za+62)+[t for q in (-34, 0, 34) for t in pose_tampon(MR.fenetre_bois(), xa+q, za+33, y-12, 2.4)]; T_, ar = MR.fleche(a, b, y-94, y-12, za+62, 1.75, 9); L += T_; F.append(ar)
    # la porte du pont : un mur de troncs, son chemin de ronde de planches, deux tours de rondins
    L += [pave(XP-134, XP+138, YG-IT.PR, YG-6, 0, 78, FONCE, 'uni', g=groupe(), dt=0), pave(XP-134, XP+138, YG-IT.PR+4, YG-6, 78, 80, MR.SOL, 'bois', lame=8, long=52, g=groupe(), dt=0)]+MR.palis(XP-134, XP+138, YG, 0, 92, liens=(.12, .84), trous=[(XP-60, XP+60)])+MR.palis(XP-134, XP+138, YG-IT.PR, 76, 96, liens=())
    L += MR.palis(XP-64, XP+64, YG, 76, 98, 5, liens=(.5,))+pose_tampon(baie_ouverte(100, 66), XP, 0, YG+4, 5)+[q for s in (-1, 1) for q in rondins(XP+s*90, YG-14, 25, 124)]
    def peint(im, ox, oy):
        for ar in F: ar(im, ox, oy)
        TR.jardin(im, round(ox+(J[0]+J[1])/2), oy, J[0]-(J[0]+J[1])/2, J[1]-(J[0]+J[1])/2, J[2], J[3], z+3, True, banc=46, palier=1)
        pancartes(im, ox, oy, (m, -32, 'coffre'), (xa, y-68, 'epee')); e = FO.img(FO.etendard('montagnes', 48))
        for s in (-1, 1): TR.sur_rond(im, ox, oy, XP+s*90, YG-14, 30, 48, e)
        TR.sur_rond(im, ox, oy, x1-14, -8, 29, 40, e)
    return L, [peint]
if __name__ == '__main__':      # python3 cathedrale_paliers.py : les deux corps, rangés à côté de celui du palier 3 (art/kit)
    from PIL import PngImagePlugin as PP
    for k in (int(v) for v in (sys.argv[1:] or (1, 2))): im, x, y = corps(k); b = im.getbbox(); t = PP.PngInfo(); t.add_text('pied', f'{x-b[0]},{y-b[1]}'); im.crop(b).save(IT.FICHIERS['corps'].replace('.png', f'-{k}.png'), pnginfo=t, optimize=True)
