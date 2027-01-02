"""Le cachot des montagnes, QUATRE EXEMPLES des tours reliées par des ponts (R, 2/1/2027 : « une entrée en dessous, la prison est un genre de muraille, plusieurs tours sur des roches ou qui vont jusqu'au sol, reliées par des ponts »). À choisir.
Repris : la tour du château (`chateau.ronde`, son étage de bois, son cône), le pont sur ses arches et sa galerie couverte (`maisons_du_roi.pont_`, `galerie_`), les créneaux et les contreforts de la muraille (`rempart`), la porte à herse et la clé du cachot des plaines, la grille de ses cellules, les rochers de la montagne, l'étendard.
python3 cachot_tours.py 1|2|3|4 <png> (la pièce seule, son pied dans le texte `pied`)"""
import sys; sys.dont_write_bytecode = True
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cachot_montagnes import *
K_, HE = .5, 74; CE = cellule()
def prison(n, pied=0, R=56, toit_=100, angles=(-40, 0, 40), couronne=False, porte=None):
    """une tour-prison : pied (sans cellule, jusqu'au sol ou à la roche), n étages de cellules, chacun sous son cordon de pierre, puis l'étage de bois et son cône, ou une couronne de créneaux"""
    k = K_; t = lambda z0, z1, e, m, **q: tour(0, 0, z0, z1, ((z0, R+e), (z1, R+e)), m, 'briques', r=R+e, g=groupe(), dt=1, k_=k, **q)
    L = [t(0, 11, 5, CREME, h=11)]+([t(11, pied, 0, SOMBRE), t(pied-8, pied, 4, CREME, h=8)] if pied > 20 else [])
    for i in range(n): z = pied+i*HE; L += [t(max(z, 11), z+HE-8, 0, SOMBRE), t(z+HE-8, z+HE, 4, CREME, h=8)]
    z = pied+n*HE
    if couronne:
        L += [t(z, z+16, 9, CREME, h=8)]+[pave(u-6.5, u+6.5, v-3, v+3, z+16, z+27, CREME, 'merlon', g=groupe(), dt=1) for u, v in (((R+6)*math.cos(math.radians(a)), k*(R+6)*math.sin(math.radians(a))) for a in range(10, 370, 20))]; z += 16; r2 = R-16
    else: r2 = R-7
    L += [tour(0, 0, z, z+30, ((z, r2), (z+30, r2)), CH.CREPI, 'uni', g=groupe(), dt=0, k_=k)]+CH.cone_royal(0, 0, r2, z+30, toit_, k, mat=False)
    def f(im, ox, oy):
        CH.colombage(im, ox, oy, 0, 0, r2, z+2, z+30, postes=(-60, -20, 20, 60)); RP.sur_rond(im, ox, oy, 0, 0, r2, 0, z+7, MR.fenetre_bois(13, 17), k)
        for i in range(n):
            for a_ in angles: RP.sur_rond(im, ox, oy, 0, 0, R, a_, pied+i*HE+13, CE, k)
        if couronne:      # les créneaux de devant repassent devant l'étage de bois
            g, gx, gy = rend([q for q in L if q.get('t') == 'merlon' and q['y1'] > 0], 260, 620, 60); g = ombre_nue(g); im.alpha_composite(g, (max(0, ox-gx), max(0, oy-gy))) if g.size == im.size or ox >= gx and oy >= gy else None
        if porte is not None: RP.sur_rond(im, ox, oy, 0, 0, R, 0, porte, RP.arche(24, 38, 'vantaux', None, 'montagnes', ep=6), k)      # la porte du chemin de ronde qui arrive
        elif pied > 90: CH.sur_rond(im, ox, oy, 0, 0, R+1, pied-24-46, FO.etendard('montagnes', 46), k)
    return rend(L, 260, 620, 60, peint=[f])
def viaduc(x0, x1, z, n=1, D=34, toit_=False, cren=True):
    """un pont de pierre sur ses arches, crénelé comme la muraille, ou couvert comme la galerie du château"""
    w = (x1-x0)/2; L = MR.pont_(-w, w, 0, D, z, n=n)
    if toit_: L += MR.galerie_(-w, w, 0, D, z, vu=(-w+4, w-4))
    elif cren: L += RP.crenele(-w, w, -D+5, z, CREME)+RP.crenele(-w, w, 2, z, CREME)
    return rend(L, 2*round(w)+60, round(z)+160, 50)
def rempart_(x0, x1, h=104, D=34, cells=()):
    """un pan de muraille : la brique, le pied clair, les créneaux, les contreforts"""
    w = (x1-x0)/2; L = [mur(-w, w, -D, 0, 0, h), pave(-w, w, -D, 3, 0, 14, CREME, 'maconne', h=14, l=25, g=groupe(), dt=0), pave(-w, w, -D, 0, h-1, h, CREME, 'maconne', h=9, l=25, g=groupe(), dt=1)]+RP.crenele(-w, w, 0, h, CREME)
    for x in cells: L += pose_tampon(CE, x-(x0+x1)/2, 18, 0, 2)
    return rend(L, 2*round(w)+60, h+120, 50)
def portail_(w=74, h=128, D=44):
    """l'entrée : le corps de garde, sa grande porte, sa herse, la clé"""
    L = [mur(-w, w, -D, 0, 0, h), pave(-w-1.6, w+1.6, -D, 3, 0, 14, CREME, 'maconne', h=14, l=25, g=groupe(), dt=0)]+chaine(-w, w, 0, 14, h)+[pave(-w, w, -D, 0, h-1, h, CREME, 'maconne', h=9, l=25, g=groupe(), dt=1)]+RP.crenele(-w, w, -D+5, h, CREME)+RP.crenele(-w, w, 0, h, CREME)
    L += pose_tampon(RP.arche(72, 70, 'vantaux', 'haute', 'montagnes'), 0, 0, 0, 4)+[q for s in (-1, 1) for q in pose_tampon(RP.fente('montagnes'), s*55, 74, 0, 2)]
    return rend(L, 240, 300, peint=[lambda im, ox, oy: CM.accroche(im, ox, oy-84, 'cle')])
def rocher(s, x, y, l, h, g):
    """un piton : le bloc, et deux épaules devant, d'une autre hauteur"""
    s.roc(x, y, l, h+14, g, .0, 3); s.roc(x-round(l*.34), y+24, 74, round(h*.46)//10*10, g % 5); s.roc(x+round(l*.36), y+18, 64, round(h*.32)//10*10, (g+2) % 5)
def v1():
    """trois rochers en escalier : chaque pont part de l'étage d'une tour et arrive au pied de la suivante"""
    s = Scene(900, 1000, 450, 940); P = ((-262, -50, 176, 150, 51), (-6, -60, 184, 150+HE, 62), (252, -50, 176, 150+2*HE, 73))
    for n, (x, y, l, h, g) in enumerate(P): rocher(s, x, y, l, h, g); s.b(prison(2), x, y-14, y+4, h)
    for i in range(2): x0, x1 = P[i][0]+30, P[i+1][0]-20; s.b(viaduc(x0, x1, 150+(i+1)*HE), 0, 0, None) if 0 else s.b(viaduc(x0, x1, 150+(i+1)*HE), (x0+x1)/2, -72, -71-i)
    s.b(portail_(), -6, 8, 8); return s
def v2():
    """la muraille : quatre tours qui vont jusqu'au sol, un rempart plein en bas, des galeries couvertes en haut"""
    s = Scene(1060, 800, 530, 740); X = (-312, -116, 116, 312); H_ = (120, 120, 120, 120); N_ = (1, 2, 2, 1)
    s.b(rempart_(-312, -116, 118, cells=(-214,)), -214, -20, -20); s.b(rempart_(116, 312, 118, cells=(214,)), 214, -20, -20); s.b(rempart_(-116, 116, 118), 0, -20, -20)
    for i, (x, n) in enumerate(zip(X, N_)): s.b(prison(n, 120, couronne=n == 2), x, 0, 0)
    for a, b_, z, q in ((-312, -116, 194, 1), (116, 312, 194, 1), (-116, 116, 120+HE, 0)):
        w = (b_-a)/2; L = MR.pont_(-w, w, 0, 30, z, n=1)+(MR.galerie_(-w, w, 0, 30, z, vu=(-w+54, w-54)) if 1 else []); s.b(rend(L, 2*round(w)+60, 400, 50), (a+b_)/2, -48, -48)
    s.b(portail_(74, 128), 0, 12, 12)
    return s
def v3():
    """la montée : une tour au sol, une sur un rocher, la dernière tout en haut ; les ponts font un aller-retour dans la montagne"""
    s = Scene(900, 1100, 450, 1040); za, zb = 120, 330
    rocher(s, -40, -200, 210, zb, 66); rocher(s, 250, -70, 190, za, 52)
    for x, l, h, g in ((-150, 120, 220, 2), (90, 110, 200, 4), (-90, 90, 120, 1)): s.roc(x, -170, l, h, g)
    s.b(prison(3, 0), -270, -70, -66); s.b(prison(3), 250, -84, -60, za); s.b(prison(2, couronne=True), -40, -214, -190, zb)
    s.b(viaduc(-240, 226, za+HE-20, n=4), -7, -86, -86)
    s.b(viaduc(-10, 226, zb+HE-10-60, n=2), 108, -150, -150)
    s.b(portail_(), -110, 8, 8); s.b(rempart_(-250, -36, 84), -143, -40, -40); return s
def v4():
    """la couronne : cinq tours autour d'une cour, reliées tout autour par un chemin de ronde ; au fond, la plus haute sur son rocher"""
    s = Scene(900, 1100, 450, 1040); w, f = 250, -330; d = Image.fromarray(np.asarray(RP.dalles(*np.meshgrid(np.arange(2.*w)+900, np.arange(330.)+900), *[np.array(q, float) for q in BR.MURS['montagnes'][1]][1:])).clip(0, 255).astype(np.uint8)).convert('RGBA'); a = np.array(d); a[..., :3] = a[..., :3]*.68; s.met(-9999, Image.fromarray(a), -w, f)
    z = 96
    rocher(s, 0, f+10, 200, 190, 62); s.b(prison(2, couronne=True), 0, f-4, f+30, 190)
    for sg in (-1, 1):
        s.b(viaduc(-w if sg < 0 else 60, -60 if sg < 0 else w, 190+HE-20, n=1, toit_=True), sg*(w+60)/2, f-10, f-10); s.b(prison(2, 150, porte=z-4), sg*w, f, f+4)
        L = [pave(-17, 17, f+20, 0, 0, z, SOMBRE, 'maconne', g=groupe(), dt=1, h=7, l=19), pave(-18, 18, f+20, 1, z-7, z, CREME, 'maconne', h=7, l=25, g=groupe(), dt=1)]+[pave(x-4, x+4, y-9, y+9, z, z+10, CREME, 'merlon', g=groupe(), dt=1) for y in range(f+50, -30, 32) for x in (-14, 14)]; s.b(rend(L, 90, -f+190, 40), sg*w, -8, -30)
        s.b(rempart_(-w if sg < 0 else 60, -60 if sg < 0 else w, z), sg*(w+60)/2, -4, -4); s.b(prison(2, 24), sg*w, 6, 6)
    s.b(portail_(), 0, 16, 16); return s
if __name__ == '__main__':
    from PIL import PngImagePlugin as PP
    s = globals()['v'+sys.argv[1]](); im = s.rend(Image.new('RGBA', (s.w, s.h))); B = im.getbbox(); t = PP.PngInfo(); t.add_text('pied', f'{s.ox-B[0]},{s.oy-B[1]}'); im.crop(B).save(sys.argv[2], pnginfo=t)
