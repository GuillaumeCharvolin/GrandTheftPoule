"""Le cachot des montagnes, QUATRE EXEMPLES des tours reliées par des ponts (R, 2/1/2027 : « une entrée en dessous, la prison est un genre de muraille, plusieurs tours sur des roches ou qui vont jusqu'au sol, reliées par des ponts »). À choisir.
Repris : la tour du château (`chateau.ronde`, son étage de bois, son cône), le pont sur ses arches et sa galerie couverte (`maisons_du_roi.pont_`, `galerie_`), les créneaux et les contreforts de la muraille (`rempart`), la porte à herse et la clé du cachot des plaines, la grille de ses cellules, les rochers de la montagne, l'étendard.
python3 cachot_tours.py 1|2|3|4 <png> (la pièce seule, son pied dans le texte `pied`)"""
import sys; sys.dont_write_bytecode = True
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cachot_montagnes import *
import functools, copies as CO
from PIL import ImageDraw
K_, HE = .5, 74
def barreaux(w=24, h=42):
    """une cellule (R, 2/1 : « les barreaux, je suis pas fan ») : l'arc de pierre, quatre barreaux fins et une seule traverse, et derrière la paroi de brique et le sol, dans l'ombre"""
    a = np.array(RP.arche(w, h, 'ombre', None, 'montagnes', ep=6)).astype(int); H_, W_ = a.shape[:2]; Y, X = np.mgrid[:H_, :W_]; d = (np.abs(X-W_/2+.5) < w/2) & (Y > 5) & (a[..., :3].max(-1) < 70)
    i, ox, oy = rend([mur(-60, 60, -20, 0, 0, 110)], 160, 150); m = np.array(i).astype(int)[oy-20-H_:oy-20, ox-W_//2:ox-W_//2+W_, :3]; c = m*np.where(Y < 16, .3, np.where(Y < H_-8, .52, 1))[..., None]; s = Y >= H_-8; c[s] = np.where(Y[s] == H_-8, 30, np.where(Y[s] < H_-4, 62, 78))[:, None]*np.array([.9, .95, 1.1]); F = C3.rgb(FER)
    F = np.array(F)[:, :3]; x = X-(W_-w)//2
    for u in (2, 8, 14, 20):
        for k, q in ((-1, 0), (0, 2), (1, 3)): c[x == u+k] = F[q]
    y = H_//2+1; c[(Y >= y) & (Y < y+3)] = F[2]; c[Y == y] = F[3]; c[Y == y+2] = F[1]; c[Y == y+3] = c[Y == y+3]*.55; c[Y < 9] = c[Y < 9]*.7
    a[d, :3] = c[d].clip(5, 255); return a.astype(np.uint8)
CE = barreaux()
def prison(n, pied=0, R=56, toit_=100, angles=(-40, 0, 40), couronne=False, porte=None, entree=False, flotte=False, portes=()):
    """une tour-prison : pied (sans cellule, jusqu'au sol ou à la roche), n étages de cellules, chacun sous son cordon de pierre, puis l'étage de bois et son cône, ou une couronne de créneaux"""
    k = K_; t = lambda z0, z1, e, m, **q: tour(0, 0, z0, z1, ((z0, R+e), (z1, R+e)), m, 'briques', r=R+e, g=groupe(), dt=1, k_=k, **q)
    L = [t(0, 11, 5, CREME, h=11)]+([t(11, pied, 0, SOMBRE), t(pied-8, pied, 4, CREME, h=8)] if pied > 20 else [])
    for i in range(n): z = pied+i*HE; L += [t(max(z, 11), z+HE-8, 0, SOMBRE), t(z+HE-8, z+HE, 4, CREME, h=8)]
    z = pied+n*HE
    if couronne:
        L += [t(z, z+16, 9, CREME, h=8)]+[pave(u-6.5, u+6.5, v-3, v+3, z+16, z+27, CREME, 'merlon', g=groupe(), dt=1) for u, v in (((R+6)*math.cos(math.radians(a)), k*(R+6)*math.sin(math.radians(a))) for a in range(10, 370, 20))]; z += 16; r2 = R-16
    else: r2 = R-7
    et, zf = (42, 13) if couronne else (38, 9)      # l'étage du guetteur : sa fenêtre entre les créneaux et le bord du toit, sans toucher ni l'un ni l'autre
    L += [tour(0, 0, z, z+et, ((z, r2), (z+et, r2)), CH.CREPI, 'uni', g=groupe(), dt=0, k_=k)]+CH.cone_royal(0, 0, r2, z+et, toit_, k, mat=False)
    def f(im, ox, oy):
        CH.colombage(im, ox, oy, 0, 0, r2, z+2, z+et, postes=(-64, -27, 27, 64)); RP.sur_rond(im, ox, oy, 0, 0, r2, 0, z+zf, MR.fenetre_bois(13, 17), k)
        for i in range(n):
            for a_ in ((-54, 0, 54) if entree and i == 0 else [a_ for a_ in angles if not any(a_*s > 0 for s in portes)] if i == 1 else angles): RP.sur_rond(im, ox, oy, 0, 0, R, a_, pied+i*HE+(11 if entree and i+a_ == 0 else 13), RP.arche(26, 40, 'vantaux', None, 'montagnes', ep=6) if entree and i+a_ == 0 else CE, k)      # entree : la porte où arrive le passage
        if couronne:      # les créneaux de devant repassent devant l'étage de bois
            g, gx, gy = rend([q for q in L if q.get('t') == 'merlon' and q['y1'] > 0], 260, 620, 60); g = ombre_nue(g); im.alpha_composite(g, (max(0, ox-gx), max(0, oy-gy))) if g.size == im.size or ox >= gx and oy >= gy else None
        for s in portes: RP.sur_rond(im, ox, oy, 0, 0, R, s*58, pied+HE+20, RP.arche(24, 34, 'vantaux', None, 'montagnes', ep=5), k)      # la porte où arrive un pont de côté
        if flotte: CH.gonfanon(im, ox, oy-round(z+et+toit_)-1)
        if porte is not None: RP.sur_rond(im, ox, oy, 0, 0, R, 0, porte, RP.arche(24, 38, 'vantaux', None, 'montagnes', ep=6), k)      # la porte du chemin de ronde qui arrive
        elif pied > 90: CH.sur_rond(im, ox, oy, 0, 0, R+1, pied-24-46, FO.etendard('montagnes', 46), k)
    return rend(L, 260, 620, 60, peint=[f])
def viaduc(x0, x1, z, n=1, D=34, toit_=False, cren=True, trou=0, bas=0):
    """un pont de pierre sur ses arches, crénelé comme la muraille, ou couvert comme la galerie du château"""
    w = (x1-x0)/2; z -= bas; L = MR.pont_(-w, w, 0, D, z, n=n)      # bas : la hauteur de la roche où ses piles se posent
    if toit_: L += MR.galerie_(-w, w, 0, D, z, vu=(-w+4, w-4))
    elif cren: L += RP.crenele(-w, w, -D+5, z, CREME)+(RP.crenele(-w, w, 2, z, CREME) if not trou else RP.crenele(-w, -trou, 2, z, CREME)+RP.crenele(trou, w, 2, z, CREME))
    return rend(L, 2*round(w)+60, round(z)+160, 50)
def rempart_(x0, x1, h=104, D=34, cells=()):
    """un pan de muraille : la brique, le pied clair, les créneaux, les contreforts"""
    w = (x1-x0)/2; L = [mur(-w, w, -D, 0, 0, h), pave(-w, w, -D, 3, 0, 14, CREME, 'maconne', h=14, l=25, g=groupe(), dt=0), pave(-w, w, -D, 0, h-1, h, CREME, 'maconne', h=9, l=25, g=groupe(), dt=1)]+RP.crenele(-w, w, 0, h, CREME)
    for x in cells: L += pose_tampon(CE, x-(x0+x1)/2, 18, 0, 2)
    return rend(L, 2*round(w)+60, h+120, 50)
def portail_(w=74, h=128, D=44, trou=0, drap=False):
    """l'entrée : le corps de garde, sa grande porte, sa herse, la clé"""
    L = [mur(-w, w, -D, 0, 0, h), pave(-w-1.6, w+1.6, -D, 3, 0, 14, CREME, 'maconne', h=14, l=25, g=groupe(), dt=0)]+chaine(-w, w, 0, 14, h)+[pave(-w, w, -D, 0, h-1, h, CREME, 'maconne', h=9, l=25, g=groupe(), dt=1)]+(RP.crenele(-w, w, -D+5, h, CREME) if not trou else RP.crenele(-w, -trou, -D+5, h, CREME)+RP.crenele(trou, w, -D+5, h, CREME))+RP.crenele(-w, w, 0, h, CREME)
    L += pose_tampon(RP.arche(72, 70, 'vantaux', 'haute', 'montagnes'), 0, 0, 0, 4)+[q for s in (-1, 1) for q in pose_tampon(RP.fente('montagnes'), s*55, 74, 0, 2) if not drap]
    def f(im, ox, oy):
        CM.accroche(im, ox, oy-84, 'cle')
        if drap: e = FO.etendard('montagnes', 46); [im.alpha_composite(e, (round(ox+s*57-e.width/2), round(oy-118))) for s in (-1, 1)]
    return rend(L, 240, 300, peint=[f])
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
# ─── dans la montagne (R, 2/1 : « inscris-les dans la montagne au-dessus […] certains ponts seront de côté mais d'autres seront juste des passages d'une tour à l'autre de devant vers l'arrière, potentiellement en escalier ») ───
def plate(pied=0, n=1, R=56, ouv=None, dos=0):
    """une tour basse, en terrasse crénelée : le passage vers l'arrière part de son toit ; son sommet est à pied + n*HE + 16"""
    k = K_; t = lambda z0, z1, e, m, **q: tour(0, 0, z0, z1, ((z0, R+e), (z1, R+e)), m, 'briques', r=R+e, g=groupe(), dt=1, k_=k, **q); z = pied+n*HE
    L = [t(0, 11, 5, CREME, h=11)]+([t(11, pied, 0, SOMBRE), t(pied-8, pied, 4, CREME, h=8)] if pied > 20 else [])
    for i in range(n): a = pied+i*HE; L += [t(max(a, 11), a+HE-8, 0, SOMBRE), t(a+HE-8, a+HE, 4, CREME, h=8)]
    L += [t(z, z+16, 9, CREME, h=8)]+[pave(u-6.5, u+6.5, v-3, v+3, z+16, z+27, CREME, 'merlon', g=groupe(), dt=1) for u, v, a in (((R+6)*math.cos(math.radians(a)), k*(R+6)*math.sin(math.radians(a)), a) for a in range(10, 370, 20)) if (abs(u-dos) > 24 or v > 0) and not (ouv and u*ouv > 0 and abs(v+6) < 17)]      # ouv : le côté où arrive un pont, sans créneaux
    def f(im, ox, oy):
        for i in range(n):
            for a_ in (-40, 0, 40): RP.sur_rond(im, ox, oy, 0, 0, R, a_, pied+i*HE+13, CE, k)
    return rend(L, 200, 420, 60, peint=[f])
def passage(y0, z0, y1, z1, g=1):
    """un passage de l'avant vers l'arrière : l'escalier du rempart (`fort.montee`, validé), allongé bloc par bloc ; (y0, z0) : en bas, devant ; (y1, z1) : en haut, au fond. Son pied se glisse derrière ce qui est devant"""
    a = np.array(FO.montee(FO.style('montagnes'), 44).convert('RGBA')); w = a.shape[1]; long = round((y0-z0)-(y1-z1))+6; m = max(0, math.ceil((long-len(a))/14)); r = random.Random(g)
    b = np.concatenate([a[:30]]+[a[30:44] if k % 2 else a[44:58] for k in range(m)]+[a[30:]])
    for y in range(27, len(b)-32, 7): k = r.randrange(11); b[y:y+7, 15:w-16] = a[20+7*k:27+7*k, 15:w-16]      # ses marches, mélangées : jamais deux fois le même motif de suite
    return Image.fromarray(b), w//2, round(y0-(y1-z1))+6
def montagne(s, places, y0, y1, bord, g=1, arbres=()):
    """la montagne, rang par rang : aucun rocher ne cache une tour, un pont ou un passage. places : (x, demi-largeur, pied au sol, la ligne de l'écran à ne pas dépasser)"""
    r = random.Random(g)
    for y in range(y0, y1, 25):
        for x in range(-470+(y//25 % 2)*32, 471, 60):
            x_, y_ = x+r.randint(-16, 16), y+r.randint(-8, 8); l = r.choice((76, 92, 108, 124)); h = r.choice((110, 140, 170, 200))
            if not bord(x_, y_, l): continue
            for X, w, p, c in places:
                if y_ > p and abs(x_-X) < w+l*.5: h = min(h, y_-c)
            if h < 34: continue
            s.roc(x_, y_, min(l, max(50, round(h*.9)))//10*10, h//10*10, r.randint(0, 5), .5 if y_-h < -560 and y_ < -405 else 0)
    for x, y, k in arbres: i, cx, cy = arbre_(*k); s.met(y, i, x-cx, y-cy)
def socle(s, x, y, h, g, l=170): s.roc(x, y+6, l, h+14, g, .0, 3)
def v5():
    """la grimpée, quatre tours : la porte en bas, un escalier vers le grand pont ; à gauche une tour, à droite une terrasse d'où un escalier monte vers l'arrière ; au fond, la galerie et la plus haute tour"""
    s = Scene(1000, 1300, 500, 1240); zb, zh, yb, yh = 106, 262, -190, -400; X = 250; zt = zb+HE
    s.b(portail_(trou=38), 0, 0, 0); s.b(passage(-40, 128, yb+4, zt), 0, -40, -38)
    for x, g in ((-X, 51), (X, 73)): socle(s, x, yb-6, zb, g)
    s.b(prison(2), -X, yb, yb+10, zb); s.b(plate(), X, yb, yb+10, zb); s.b(viaduc(-X+40, X-40, zt, n=3, trou=40), 0, yb+6, yb+2)
    s.b(passage(yb-20, zt+16, yh+26, zh), X, yb-20, yb-4)
    for x, g in ((X, 52), (-40, 66)): socle(s, x, yh-6, zh, g, 180)
    s.b(prison(2, entree=True), X, yh, yh+10, zh); s.b(prison(3, couronne=True), -40, yh, yh+10, zh); s.b(viaduc(-110, 110, zh+HE, toit_=True), X/2-20, yh+6, yh+2)
    P = [(0, 84, -60, -40), *((x, 62, yb, yb-zb+42) for x in (-X, X)), (0, X-50, yb, yb-zt+84), *((x, 62, yh, yh-zh+42) for x in (X, -40)), (X/2-20, 90, yh, yh-zh-HE+96)]
    montagne(s, P, -640, -60, lambda x, y, l: abs(x) < (470 if y < -380 else 340 if y < -170 else 230), 3, ((-150, -330, ('pin', 1)), (-350, -430, ('pin blanc', 0)), (110, -320, ('noueux', 2)))); return s
def v6():
    """le carré, quatre tours : la muraille et ses deux terrasses devant, deux tours dans la roche derrière ; un escalier relie chaque terrasse à la tour de derrière, une galerie relie celles du haut"""
    s = Scene(1000, 1300, 500, 1240); X = 220; zh, yb, yh = 250, -40, -330; zt = 50+HE+16
    s.b(portail_(), 0, 12, 12); [s.b(plate(50), sg*X, yb, 0) for sg in (-1, 1)]; [s.b(rempart_(-X if sg < 0 else 60, -60 if sg < 0 else X, 104, cells=(sg*120,)), sg*(X+60)/2, -36, -36) for sg in (-1, 1)]
    [s.b(passage(yb-22, zt, yh+28, zh), sg*X, yb-22, yb-2) for sg in (-1, 1)]
    for x, g in ((-X, 51), (X, 73)): socle(s, x, yh-6, zh, g, 180); s.b(prison(3 if x < 0 else 2, couronne=x < 0, entree=True), x, yh, yh+10, zh)
    s.b(viaduc(-X+40, X-40, zh+HE, n=3, toit_=True), 0, yh+6, yh+2)
    P = [*((x, 62, yh, yh-zh+42) for x in (X, -X)), (0, X-50, yh, yh-zh-HE+100)]
    montagne(s, P, -600, -44, lambda x, y, l: abs(x) < (470 if y < -340 else 320), 5, ((-90, -190, ('pin', 1)), (80, -150, ('noueux', 2)), (-380, -400, ('pin blanc', 0)))); return s
# ─── la grimpée, en plus grand (R, 2/1 : « un truc un peu plus ambitieux, travailler mieux l'intégration avec le décor », « potentiellement plus de tours ») ───
def massif(s, places, y0, y1, bord, g=1, arbres=()):
    """la même montagne que le reste de l'île (`monde.masse_roche`) : ses pics, ses blocs enneigés, ses pins dans la pierre, ses éboulis au bord ; et rien ne cache une tour, un pont, l'eau ou un passage"""
    r = random.Random(g); pris = []
    def haut(x, y, l, h):
        for X, w, p, c in places:
            if y > p and abs(x-X) < w+l*.5: h = min(h, y-c)
        return h
    for y in range(y0, y1, 92):
        for x in range(-520+(y//92 % 2)*85, 521, 170):
            x_, y_ = x+r.randint(-40, 40), y+r.randint(-20, 20); l = r.choice((110, 130, 150)); h = haut(x_, y_, l, r.choice((180, 210, 240)))//10*10
            if bord(x_, y_, l) and h >= 120: s.roc(x_, y_, l, h, r.randint(0, 5), .5, 4); pris.append((x_, y_, l))
    for y in range(y0, y1, 30):
        for x in range(-520+(y//30 % 2)*34, 521, 66):
            x_, y_ = x+r.randint(-18, 18), y+r.randint(-9, 9); l = r.choice((58, 76, 92, 108))
            if not bord(x_, y_, l) or any(abs(x_-a) < w*.42 and -26 < y_-b < 8 for a, b, w in pris): continue
            h = haut(x_, y_, l, r.choice((60, 84, 112, 130)))
            if h >= 40: s.roc(x_, y_, min(l, max(50, round(h*.95)))//10*10, h//10*10, r.randint(0, 5), .5, 5)
            elif h >= 16: s.roc(x_, y_, r.choice((38, 50)), h//4*4, r.randint(0, 9), .16, 6)
    for y in range(max(y0, -240), y1+40, 22):      # les éboulis, tout autour : la roche ne s'arrête jamais net sur l'herbe
        for sg in (-1, 1):
            x = next((q for q in range(0, 560, 6) if not bord(sg*q, y, 0)), None)
            if x and not any(y > p and abs(sg*x-X) < w+30 and y-c < 30 for X, w, p, c in places): s.roc(sg*x+r.randint(-14, 10), y+r.randint(0, 12), r.choice((38, 50)), r.choice((16, 20, 24)), r.randint(0, 9), .2, 6)
    for x, y, z, k in arbres: i, cx, cy = arbre_(*k); s.met(y, i, x-cx, y-cy-z)
def prise(s, x, y, z, prof, g=1):
    """la roche mord sur le pied de la tour : elle sort de la pierre, elle n'est pas posée dessus"""
    for dx, l, h in ((-58, 50, 32), (56, 50, 24), (-30, 38, 16)): s.roc(x+(dx if g % 2 else -dx), y+32-abs(dx)*.2, l, h, (g+l+h) % 10, .2, 6, z); q = s.L.pop(); s.L.append((prof+1, *q[1:]))
def cascade(s, x, y, z0, z1, w):
    q = T.chute(w, round(z0-z1)); s.met(y, q, x-20-w//2, y-z0-4)
def v7():
    """la grimpée, six tours sur trois étages : à chaque étage deux tours et leur pont, et un escalier pris dans la roche vers l'étage d'après ; la cascade tombe derrière les ponts"""
    s = Scene(1160, 1420, 580, 1360); za, zb, zc, ya, yb, yc = 106, 262, 396, -190, -400, -570; X = 268; G = -312; M_ = -14; W = -164; zt = za+HE; zu = zb+HE
    s.b(portail_(trou=38), 0, 0, 0); s.b(passage(-40, 128, ya+4, zt), 0, -40, -38)
    for x, g in ((G, 51), (X, 73)): socle(s, x, ya-6, za, g, 150); prise(s, x, ya, za, ya+12, g)
    s.b(prison(2), G, ya, ya+10, za); s.b(plate(), X, ya, ya+10, za); s.b(viaduc(G+40, X-40, zt, n=3, trou=40, bas=za-28), (G+X)/2, ya+6, ya+2, za-28); [s.roc((G+X)/2+k*(X-G-80)/6, ya+20, l, 100, g, 0, 5) for k, l, g in ((-1, 50, 1), (1, 70, 3))]
    s.b(passage(ya-20, zt+16, yb+26, zb, 2), X, ya-20, ya-4)
    for x, g in ((X, 52), (M_, 66), (G, 59)): socle(s, x, yb-6, zb, g, 150); prise(s, x, yb, zb, yb+12, g+1)
    s.b(prison(2, entree=True), X, yb, yb+10, zb); s.b(prison(2, couronne=True), M_, yb, yb+10, zb); s.b(plate(), G, yb, yb+10, zb)
    s.b(viaduc(M_+40, X-40, zu, toit_=True, bas=zb-30), (X+M_)/2, yb+6, yb+2, zb-30); s.b(viaduc(G+40, M_-40, zu, bas=zb-30), (G+M_)/2, yb+6, yb+2, zb-30)
    s.b(passage(yb-20, zu+16, yc+26, zc, 3), G, yb-20, yb-4)
    socle(s, G, yc-6, zc, 62, 160); prise(s, G, yc, zc, yc+12, 2); s.b(prison(3, couronne=True, entree=True), G, yc, yc+10, zc)
    cascade(s, W, yc-30, 400, -5, 72); cascade(s, W, yb-40, 190, -322, 92)
    P = [(0, 84, -60, -40), *((x, 62, ya, ya-za+42) for x in (G, X)), ((G+X)/2, 215, ya, ya-zt+84), *((x, 62, yb, yb-zb+42) for x in (X, M_, G)), ((X+M_)/2, 90, yb, yb-zu+96), ((G+M_)/2, 90, yb, yb-zu+60), (G, 62, yc, yc-zc+42), (W, 34, yc-30, -40)]
    massif(s, P, -760, -62, lambda x, y, l: not (x < -372+l*.25 and y > -470) and (x/(455+l*.1))**2+((y+500)/430)**2 < 1 or y < -500 and abs(x) < 455, 3, ((110, -310, 30, ('pin', 1)), (-395, -420, 60, ('pin blanc', 0)), (150, -90, 0, ('noueux', 2)))); return s
# ─── les pièces du vrai dessin ───
def ombree(s, t, x, y, prof=None, z=0, dx=-9, dy=5):
    """la pièce, et son ombre sur ce qui est derrière elle : à gauche, le jour vient de droite"""
    i, ox, oy = t; a = np.zeros((i.height+dy, i.width, 4), np.uint8); m = np.array(i)[..., 3] > 0; b = np.zeros(a.shape[:2], bool)
    for k in range(1, -dx+1): q = np.roll(m, -k, 1); q[:, -k:] = 0; d = round(dy*k/-dx); b[d:d+m.shape[0]] |= q
    a[b, 3] = 88; s.met(y if prof is None else prof, Image.fromarray(a), x-ox, y-oy-z); s.b(t, x, y, prof, z)
@functools.lru_cache(None)
def bouche_(w=72, h=62):
    """la bouche d'où sort l'eau : sa voûte, et dedans la paroi de brique qui s'enfonce dans le noir, l'eau qui arrive"""
    a = np.array(T.bouche(w, h)).astype(int); H_, W_ = a.shape[:2]; Y, X = np.mgrid[:H_, :W_]; d = (a[..., 3] > 0) & (np.abs(X-W_/2+.5) < w/2+1) & ((a[..., :3].max(-1) < 60) | (Y >= H_-10)) & (Y > 8)
    i, ox, oy = rend([mur(-60, 60, -20, 0, 0, 110)], 160, 150); m = np.array(i).astype(int)[oy-20-H_:oy-20, ox-W_//2:ox-W_//2+W_, :3]; eau = np.asarray(SO.matiere('eau')).astype(int)[40:40+H_, 30:30+W_, :3]; fond = H_-24
    k_ = np.select([Y < fond-20, Y < fond-9], [.3, .4], .5)[..., None]; c = m*k_; l = Y >= fond; c[l] = (eau*np.where(Y < fond+4, .5, np.where(Y < fond+11, .72, .95))[..., None])[l]; c[Y == fond] = (84, 150, 178); a[d, :3] = c[d].clip(6, 255)
    return a.astype(np.uint8)
def quelqu_un(s, qui, x, y, z, prof, vue='S'):
    import monde as M; im = Image.new('RGBA', (120, 120)); M.pose_(im, 60, 90, M.Q(qui), vue); s.met(prof, im, x-60, y-z-90)
# ─── la même, reprise (R, 2/1 : « la cascade est pas dingue, tu pourrais faire passer une cascade au-dessus d'un pont ; les routes et les rochers posent problème ; travailler les détails, les jonctions ») ───
def seuil(s, x, y, z, prof): s.b(rend([pave(-36, 36, 22, 48, 0, 40, CREME, 'maconne', h=8, l=23, g=groupe(), dt=1)], 90, 160), x, y, prof, z-30)      # devant une porte, une dalle : l'escalier arrive dessus
def cale_(s, x, y, z, prof, g=1):
    """des pierres de chaque côté du pied de la tour, jamais devant une grille ni une porte"""
    for dx, l, h in ((-74, 38, 24), (72, 38, 20)): s.roc(x+(dx if g % 2 else -dx), y+20, l, h, (g+l+h) % 10, .2, 6, z); q = s.L.pop(); s.L.append((prof+1, *q[1:]))
def bord_eau(s, x, y, prof, l, h, g): s.roc(x, y, l, h, g, .25, 6); q = s.L.pop(); s.L.append((prof, *q[1:]))
def grande_cascade(s, x, src, pont, prof, bas, w=(66, 78, 92)):
    """la cascade : elle sort d'une bouche dans la roche, tombe sur le toit du pont couvert, le couvre d'eau, retombe devant lui, puis passe derrière le pont du bas"""
    t, X, Y = pont; a = np.array(t[0]).astype(int); c = a[:, t[1]+round(x-X)]; R = np.nonzero((c[:, 0] > 1.7*c[:, 2]) & (c[:, 0] > 90) & (c[:, 3] == 255))[0]; R = R[R < R[0]+70]; R = R[:np.argmax(np.append(np.diff(R), 99) > 6)+1]; a0, a1 = Y-t[2]+int(R[0]), Y-t[2]+int(R[-1])+5      # le toit, à l'écran
    o = Image.new('RGBA', (w[2], 40)); d = ImageDraw.Draw(o); q = random.Random(4)      # l'eau de la mare frémit au pied, comme sous les cascades de l'île
    for k in range(9): a_ = q.randint(4, w[2]-22); b_ = 4+k*3+q.randint(0, 2); d.line((a_, b_, a_+q.randint(7, 15), b_), fill=(88, 176, 192, 255) if k % 3 else (164, 224, 234, 255))
    s.met(prof+.35, o, x-w[2]//2, bas+8)
    s.perce(bouche_(w[0]+4, 62), x, prof-4-src-8, prof-4)
    for l, y0, y1, p in ((w[0], src, a0+5, prof), (w[1]-8, a0+3, a1, prof+.1), (w[2], a1-3, bas, prof+.2)): cascade(s, x, p, p-y0, p-y1, l)
def guerite(s, x, y, z, prof):
    """la petite maison au bout du pont couvert : sa porte donne sur la terrasse"""
    L = [mur(-21, 21, -38, 0, 0, 46), pave(-22, 22, -38, 2, 0, 8, CREME, 'maconne', h=8, l=21, g=groupe(), dt=0)]+pose_tampon(RP.arche(20, 32, 'vantaux', None, 'montagnes', ep=5), 0, 0, 0, 3)+CH.dorer(toit(-21, 21, 38, 46, 'roi_m', 0, p=.9, stade=3)); ombree(s, rend(L, 120, 170, 60), x, y, prof, z, -6, 3)
def v8():
    s = Scene(1160, 1420, 580, 1360); za, zb, zc, ya, yb, yc = 106, 262, 358, -190, -400, -570; X = 268; G = -290; M_ = -30; W = -166; G2 = -314; GF = G2-24; zt = za+HE+16; zu = zb+HE+16
    ombree(s, portail_(drap=True), 0, 0, 0); ombree(s, passage(-40, 128, ya+4, zt), 0, -40, -38)
    for x, g in ((G, 51), (X, 73)): socle(s, x, ya-6, za, g, 150)
    ombree(s, prison(2, portes=(1,)), G, ya, ya+10, za); ombree(s, plate(ouv=-1), X, ya, ya+10, za); m = (G+X)/2; ombree(s, viaduc_(G+40, X-40, zt, 3, -m, 46, za-4), m, ya+6, ya+2, za-4)
    for k, l, g in ((-1, 50, 1), (1, 70, 3)): s.roc(m+k*155/2, ya+22, l, 124, g, 0, 5)
    ombree(s, passage(ya-20, zt, yb+3, zb, 2), X, ya-20, ya-4)
    for x, g in ((X, 52), (M_, 66), (G2, 59)): socle(s, x, yb-6, zb, g, 150)
    ombree(s, prison(2, entree=True, portes=(-1,)), X, yb, yb+10, zb); ombree(s, prison(2, couronne=True, portes=(-1, 1)), M_, yb, yb+10, zb); ombree(s, plate(ouv=1, R=68, dos=-24), G2, yb, yb+10, zb); guerite(s, G2+39, yb+9, zu, yb+10.5)
    ombree(s, viaduc(M_+40, X-40, zu, n=2, bas=zb-4), (X+M_)/2, yb+6, yb+2, zb-4); s.roc((X+M_)/2, yb+16, 92, 272, 2, 0, 5)
    q = viaduc(G2+40, M_-40, zu, toit_=True, bas=zb-4); ombree(s, q, (G2+M_)/2, yb+6, yb+2, zb-4)
    s.roc(404, -256, 110, 220, 3, .5, 5); s.roc(388, -152, 90, 110, 1, 0, 5)
    s.roc(W, yc-54, 190, 480, 5, .5, 3)      # la falaise d'où sort l'eau
    grande_cascade(s, W, yc-30-410, (q, (G2+M_)/2, yb+6-zb+4), yb+3, -42)
    ombree(s, passage(yb-20, zu, yc+3, zc, 3), GF, yb-20, yb-4)
    socle(s, GF, yc-6, zc, 62, 150); ombree(s, prison(3, couronne=True, entree=True, flotte=True), GF, yc, yc+10, zc)
    for x, y, l, h, g in ((-370, -164, 38, 24, 2), (-344, -150, 50, 22, 5), (-300, -138, 38, 18, 8)): s.roc(x, y, l, h, g, .25, 6)      # au pied de la première tour, la roche finit en éboulis
    for x in (-62, 62): i, cx, cy = CO.feu(); s.met(24, i, x-cx, 24-cy)
    quelqu_un(s, 'clotilde_hallebarde', -96, ya-4, zt, ya+2.5); quelqu_un(s, 'garnier_creneau', X+8, ya+2, zt, ya+10.5); quelqu_un(s, 'herbert_meurtriere', (X+M_)/2+20, yb-4, zu, yb+2.5)
    P = [(0, 84, -60, -40), *((x, 62, ya, ya-za+50) for x in (G, X)), (m, 215, ya, ya-zt+84), *((x, 62, yb, yb-zb+42) for x in (X, M_)), (G2, 74, yb, yb-zb+42), ((X+M_)/2, 90, yb, yb-zu+66), (GF, 62, yc, yc-zc+42), (W, 44, yc-30, -30)]
    massif(s, P, -760, -62, lambda x, y, l: not (x < -355+l*.25 and y > -470) and (x/((425 if x > 0 else 440)+l*.1))**2+((y+500)/430)**2 < 1 or y < -500 and abs(x) < 440, 3, ((110, -310, 30, ('pin', 1)), (150, -90, 0, ('noueux', 2)))); return s
def viaduc_(x0, x1, z, n, c, trou, bas):
    """le pont du bas : l'ouverture de son parapet est en face de l'escalier, pas au milieu"""
    w = (x1-x0)/2; z -= bas; return rend(MR.pont_(-w, w, 0, 34, z, n=n)+RP.crenele(-w, w, -29, z, CREME)+RP.crenele(-w, c-trou, 2, z, CREME)+RP.crenele(c+trou, w, 2, z, CREME), 2*round(w)+60, round(z)+160, 50)
# ─── la tour et sa roche, reprises seules (R, 2/1, deuxième revue : « les cages sont moches », « les portes sur les côtés n'ont aucun sens », « travailler une roche exprès pour poser les trucs dessus ») ───
# Repris : la tour ronde du palais (cordons, filets d'or, étage de bois, toit), la grille de la chambre forte. Neuf : la roche à replat.
def dedans(W,H_,ay,arc,Y,X):
    """le dedans d'une cellule : la brique bleue du fond, le sol de pierre, dans l'ombre"""
    i,ox,oy=rend([mur(-60,60,-20,0,0,110)],160,150); m=np.array(i).astype(float)[oy-22-H_:oy-22,ox-W//2:ox-W//2+W,:3]; f=m*np.where(Y<22,.34,np.where(Y<30,.44,.54))[...,None]
    s=H_-11; f[Y>=s]=(np.where(Y<s+3,.5,np.where(Y<s+7,.66,.8))[...,None]*np.array((92,98,116.)))[Y>=s]; f[Y==s]=(20,22,34); return f
RP.FONDS['geole']=dedans
def geole(n,cel=None,R=50,toit_=92,et=36):
    """une tour-prison, dans la famille de celles du palais : une seule grande cellule par étage, de face"""
    cel=[(0,GRILLE,10)] if cel is None else cel; k=K_; HE=78; t=lambda z0,z1,e,m,**q: tour(0,0,z0,z1,((z0,R+e),(z1,R+e)),m,'briques',r=R+e,g=groupe(),dt=1,k_=k,**q); z=11+n*HE
    L=[t(0,11,4,CREME,h=11),t(11,z,0,SOMBRE)]
    for i in range(1,n): L+=[t(11+i*HE-7,11+i*HE,2,CREME,h=7),RP.lisere(0,0,11+i*HE+1,R+2.4,k)]
    L+=[t(z,z+7,2,CREME,h=7),RP.lisere(0,0,z-1,R+2.4,k),tour(0,0,z+7,z+7+et,((z+7,R+3),(z+7+et,R+3)),CH.CREPI,'uni',g=groupe(),dt=0,k_=k)]+CH.cone_royal(0,0,R+3,z+7+et,toit_,k,mat=False)
    def f(im,ox,oy):
        a=np.array(im); s_=lambda c: a[:,c,:3].astype(int).sum(-1); v=(s_(ox-3)>s_(ox)+60)&(s_(ox+3)>s_(ox)+60)|(s_(ox-3)>s_(ox-1)+60)&(s_(ox+3)>s_(ox-1)+60)
        for c in range(ox-2,ox+3): a[v,c]=a[v,ox-3]
        im.paste(Image.fromarray(a))      # la couture du filet d'or
        CH.colombage(im,ox,oy,0,0,R+3,z+7,z+7+et,k,postes=(-54,-22,22,54)); RP.sur_rond(im,ox,oy,0,0,R+3,0,z+16,MR.fenetre_bois(15,19),k)
        for i in range(n):
            for a,q,dz in cel: RP.sur_rond(im,ox,oy,0,0,R,a,11+i*HE+dz,q,k)
    return rend(L,260,620,60,peint=[f])
GRILLE=RP.arche(44,46,'geole','basse','montagnes',ep=7,rails=(40,20))
GRILLE[8:,8:-8,:3]=np.where((lambda q:(q[...,2]>q[...,0]+12)&(q.max(-1)>84))(GRILLE[8:,8:-8,:3].astype(int))[...,None],np.clip(GRILLE[8:,8:-8,:3]*1.28,0,235),GRILLE[8:,8:-8,:3]).astype(np.uint8)      # le fer un peu plus clair : la cellule est dans l'ombre
def replat(l=190,p=104,h=92,g=1,neige=0,dos=True):
    """une roche faite pour porter : un grand replat presque plat, plus large que la tour, et dans la même masse une épaule plus basse de chaque côté et la pente qui continue derrière"""
    W_,H_2=l+260,h+p+330; b=[]
    b.append(R_.bloc(0,-p*.5,l,p,h,900+g,.07,.86,irr=.55,haut=0))
    k=1 if g%2 else -1
    if dos: b+=[R_.bloc(-k*l*.22,-p-4,l*.46,44,h*1.8,940+g,.16,.84,irr=.7),R_.bloc(k*l*.2,-p-2,l*.5,40,h*1.5,950+g,.16,.84,irr=.7)]
    b+=[R_.bloc(k*l*.46,-p*.46,l*.44,p*.96,h*.68,910+g,.12,.86,irr=.7),R_.bloc(-k*l*.45,-p*.44,l*.46,p*.96,h*.5,920+g,.12,.86,irr=.7),R_.bloc(-k*l*.16,0,l*.36,p*.34,h*.3,930+g,.14,.86,irr=.7)]
    return R_.rocher(b,900+g,neige=neige,mousse=.06,taille=(W_,H_2,W_//2,H_2-60),calme=True),W_//2,H_2-60
# ─── six fenêtres de prison à choisir (R, 2/1, troisième refus des grilles : « les barreaux, toujours pas fan ») ───
FE=np.array(C3.rgb(FER))[:,:3].astype(float)
def chaud(W,H_,ay,arc,Y,X):
    r=np.hypot((X-W/2)/(W*.5),(Y-H_*.62)/(H_*.55)); P=np.array([(255,240,176),(255,206,104),(240,150,44),(190,96,28),(120,54,22)],float); return P[np.digitize(r,(.35,.6,.85,1.1))]
RP.FONDS['chaud']=chaud
def barres(a,x0,y0,x1,y1,xs,ys,ton=(0,1,2)):
    a=a.copy().astype(int)
    for y in ys: a[y:y+3,x0:x1,:3]=FE[1]; a[y,x0:x1,:3]=FE[2]; a[y+2,x0:x1,:3]=FE[0]
    for x in xs: a[y0:y1,x,:3]=FE[ton[0]]; a[y0:y1,x+1,:3]=FE[ton[1]]; a[y0:y1,x+2,:3]=FE[ton[2]]
    return a.astype(np.uint8)
def masque(a,b,d): a=a.copy(); a[d]=b[d]; return a
def creux_(w,h,ep,fond):
    a=RP.arche(w,h,fond,None,'montagnes',ep=ep); H_,W_=a.shape[:2]; Y,X=np.mgrid[:H_,:W_]; b=RP.arche(w,h,'ombre',None,'montagnes',ep=ep); c=RP.arche(w,h,'chaud',None,'montagnes',ep=ep); return a,(b[...,:3]!=c[...,:3]).any(-1)
def grille_(w,h,ep,fond,xs,ys): a,d=creux_(w,h,ep,fond); H_,W_=a.shape[:2]; return masque(a,barres(a,0,0,W_,H_,[ep+x for x in xs],ys),d)
def carre(w=22,h=20,ep=5,lit=False):
    """une petite fenêtre carrée dans un gros cadre de quatre pierres"""
    W_,H_=w+2*ep,h+2*ep; d,m,c,l=[np.array(q) for q in BR.MURS['montagnes'][1]]; a=np.zeros((H_,W_,4),int); a[...,3]=255; a[...,:3]=c; a[1,1:-1,:3]=l; a[1:-1,-2,:3]=l; a[-2,1:-1,:3]=m; a[1:-1,1,:3]=m
    for x in (ep+w//2-1,): a[1:ep,x,:3]=d; a[-ep:-1,x,:3]=d
    for y in (ep,H_-ep-1): a[y,1:ep,:3]=d; a[y,-ep:-1,:3]=d
    Y,X=np.mgrid[:H_,:W_]; f=(chaud if lit else RP.FONDS['geole'])(W_,H_,0,0,Y,X); q=np.s_[ep:-ep,ep:-ep]; a[q][...,:3]=f[q]; a=barres(a,ep,ep,W_-ep,H_-ep,[ep+w//2-1+k for k in (-7,0,7)],[H_//2-1]).astype(int)
    for s in (np.s_[ep-1,ep-1:-ep+1],np.s_[H_-ep,ep-1:-ep+1],np.s_[ep-1:-ep+1,ep-1],np.s_[ep-1:-ep+1,W_-ep]): a[s][...,:3]=0
    a[0]=a[-1]=(0,0,0,255); a[:,0]=a[:,-1]=(0,0,0,255); return a.astype(np.uint8)
def volet():
    """un volet de fer plein, ses clous, et un petit guichet"""
    a,d=creux_(30,42,6,'chaud'); H_,W_=a.shape[:2]; Y,X=np.mgrid[:H_,:W_]; f=np.zeros((H_,W_,3))+FE[1]; f[(X-6)%15==0]=FE[0]*.7; f[(X-6)%15==1]=FE[2]
    for y in (H_-9,H_-22,H_-38): m=(Y>=y)&(Y<y+4); f[m]=FE[2]; f[Y==y]=FE[3]; f[Y==y+4]=FE[0]*.7; f[m&((X-9)%6==0)&(Y==y+1)]=FE[3]+30
    g=(Y>=H_-34)&(Y<H_-25)&(abs(X-W_/2+.5)<8); f[g]=(0,0,0); g2=(Y>=H_-33)&(Y<H_-26)&(abs(X-W_/2+.5)<7); f[g2]=(236,150,44); f[g2&((X-W_//2)%5==0)]=FE[0]*.6
    b=a.copy(); b[...,:3]=f.clip(0,255); return masque(a,b,d)
fe=lambda: RP.fente('montagnes')
def meurtriere():
    a,d=creux_(8,38,5,'geole'); return a
O=[('1. Petites fenêtres\nallumées, sans barreaux',[(-34,fe(),24),(34,fe(),24),(0,fe(),38)]),
('2. Hautes fentes\nsombres',[(a,meurtriere(),14) for a in (-36,0,36)]),
('3. Cellule éclairée,\nbarreaux en ombre',[(0,grille_(34,42,6,'chaud',(7,16,25),(22,)),12)]),
('4. Petite fenêtre\ncarrée à barreaux',[(-30,carre(),22),(30,carre(),22)]),
('5. Lucarne basse\nau ras du sol',[(0,grille_(46,20,6,'geole',(7,15,23,31,39)[:5],()),8)]),
('6. Volet de fer\net guichet',[(0,volet(),11)])]
# ─── d'autres roches à replat (R, 2/1 : « le rocher est cool, mais ce serait bien d'en avoir d'autres ») ───
B_=R_.bloc
def dalle(x,y,l,p,h,g): return B_(x,y-p*.5,l,p,h,g,.07,.86,irr=.55,haut=0)      # un replat : presque plat, on y marche
def cote_(x,y,l,p,h,g): return B_(x,y-p*.5,l,p,h,g,.13,.86,irr=.7)      # une épaule, une pente
# chaque roche : ses blocs, puis ses replats (x, y du pied de la tour, hauteur)
ROCHES={
'haute':([cote_(-46,-104,90,44,250,1),cote_(40,-100,100,40,290,2),dalle(0,0,176,104,172,903),cote_(-80,2,74,90,116,4),cote_(84,0,72,96,78,5),cote_(-28,14,70,40,54,6),cote_(36,16,56,34,30,7)],((0,-50,172),)),
'large':([cote_(-110,-96,110,44,150,11),cote_(20,-100,120,42,190,12),cote_(120,-96,100,40,140,13),dalle(0,0,330,104,88,914),cote_(-158,0,70,92,56,15),cote_(162,0,76,90,40,16),cote_(-60,14,70,36,40,17),cote_(70,16,90,40,26,18)],((-84,-50,88),(88,-50,88))),
'deux':([cote_(-96,-104,110,44,240,21),cote_(0,-106,90,42,200,22),dalle(-52,-4,180,104,140,923),cote_(-138,0,64,90,84,24),dalle(86,10,150,92,62,925),cote_(160,6,50,70,34,26),cote_(-40,16,80,40,40,27)],((-52,-54,140),)),
'basse':([cote_(-44,-98,84,44,92,31),cote_(50,-96,76,38,70,32),dalle(0,0,190,104,40,935),cote_(-90,2,66,104,26,34),cote_(92,2,60,100,28,35)],((0,-50,40),))}
@functools.lru_cache(None)
def roche_de(n,neige=.35):
    b,P=ROCHES[n]; g=990+list(ROCHES).index(n); return R_.rocher(b,g,neige=neige,mousse=.06 if not neige else 0,taille=(520,560,260,500),calme=True),260,500
# ─── la fenêtre choisie, la 4 (R, 2/1 : « 4, mais les grilles, le graphisme est moche ») : redessinée au pixel, sans la resserrer sur la courbe ; et la porte entière en haut de l'escalier ───
Cm=[np.array(q,int) for q in BR.MURS['montagnes'][1]]; D_,M_c,C_,L_=Cm
NO=np.array((8,8,14)); F0,F1,F2,F3=[np.array(q) for q in ((52,60,80),(96,110,136),(146,162,188),(206,218,234))]
def dedans_(w,h,lit=False):
    """derrière la grille : l'ombre, deux rangs de pierre à peine visibles, un peu de jour en bas"""
    a=np.zeros((h,w,3),int); T=((20,20,32),(27,29,45),(36,39,58)) if not lit else ((150,74,26),(226,134,40),(255,206,110)); j=(13,13,22) if not lit else (120,58,20)
    for y in range(h):
        for x in range(w): a[y,x]=T[0 if y<5 or x<2 else 1 if y<h-6 else 2]
    if not lit:
        for y in (8,15): a[y]=j
        for y0,y1,xs in ((3,8,(7,17)),(9,15,(2,12,22)),(16,h,(7,17))):
            for x in xs:
                if x<w: a[y0:y1,x]=j
    return a
def barre_v(a,x,n):      # un barreau rond : l'ombre, le corps, l'éclat à droite ; son ombre portée à gauche
    T=(F0,F1,F3) if n==3 else (F0,F1,F2,F3)
    a[:,max(0,x-1)]=a[:,max(0,x-1)]*.45
    for i,t in enumerate(T): a[:,x+i]=t
def barre_h(a,y,n):
    T=(F3,F1,F0) if n==3 else (F3,F2,F1,F0)
    for i,t in enumerate(T): a[y+i]=t
    a[y+n]=(a[y+n]*.45).astype(int)
def cadre(q,ep=5):
    """quatre pierres franches : un linteau et sa clé, deux montants, un appui qui dépasse"""
    h,w=q.shape[:2]; W,H=w+2*ep+6,h+2*ep+5; a=np.zeros((H,W,4),int); x0=3+ep; y0=ep+1
    def pierre(xa,ya,xb,yb): a[ya:yb,xa:xb,3]=255; a[ya:yb,xa:xb,:3]=C_; a[ya,xa:xb,:3]=L_; a[ya:yb,xb-1,:3]=L_; a[yb-1,xa:xb,:3]=M_c; a[ya:yb,xa,:3]=M_c
    c=x0+w//2; pierre(3,1,c-4,ep); pierre(c+5,1,W-3,ep); pierre(c-3,0,c+4,ep)
    for ya,yb in ((ep+1,ep+h//2),(ep+h//2+1,ep+h+2)): pierre(3,ya,3+ep-1,yb); pierre(W-3-ep+1,ya,W-3,yb)
    pierre(1,ep+h+3,W-1,H-1)
    J=a[...,3]==0; a[ep,3:W-3]=(*D_,255); a[1:ep,c-4]=a[1:ep,c+4]=(*D_,255); a[ep+h//2,3:3+ep]=a[ep+h//2,W-3-ep:W-3]=(*D_,255); a[ep+h+2,3:W-3]=(*D_,255)
    a[y0-1:y0+h+1,x0-1:x0+w+1]=(0,0,0,255); a[y0:y0+h,x0:x0+w,:3]=q; return np.array(BR.cerne(np.pad(a,((1,1),(1,1),(0,0))).astype(np.uint8)))
def fen(k,w=23,h=23):
    if k in 'EFG':      # étroites : deux barreaux ronds et une traverse, qui gardent leur dessin sur la courbe
        w,h=16,22; a=dedans_(w,h,k=='G'); y=h//2-1
        if k=='F': w=16; barre_h(a,5,3); barre_h(a,14,3)
        else: barre_h(a,y,3)
        for x in (3,10):
            barre_v(a,x,3)
            for y_ in ((5,14) if k=='F' else (y,)): a[y_-1:y_+4,x-1:x+4]=F0; a[y_:y_+3,x:x+3]=F2; a[y_,x:x+3]=F3; a[y_+2,x:x+3]=F1
        return cadre(a,4)
    a=dedans_(w,h,k=='D')
    if k in 'AD':
        barre_h(a,h//2-1,3); [barre_v(a,x,3) for x in (4,10,16)]
        for x in (4,10,16): a[h//2-1,x:x+3]=F3; a[h//2+1,x:x+3]=F0
    if k=='B':
        barre_h(a,6,3); barre_h(a,h-9,3); [barre_v(a,x,4) for x in (5,14)]
        for x in (5,14):
            for y in (6,h-9): a[y-1:y+4,x-1:x+5]=F0; a[y:y+3,x:x+4]=F1; a[y,x:x+4]=F2; a[y+1,x+1:x+3]=F3
    if k=='C':      # un treillis de bandes plates rivetées
        for y in (3,10,17):
            a[y:y+3]=F1; a[y]=F2; a[y+2]=F0; a[y+3]=(a[y+3]*.4).astype(int)
        for x in (3,10,17):
            a[:,x:x+3]=F1; a[:,x+2]=F2; a[:,x]=F0; a[:,x-1]=(a[:,x-1]*.5).astype(int)
            for y in (3,10,17): a[y:y+3,x:x+3]=F1; a[y,x+1:x+3]=F2; a[y+1,x+1]=F3
    return cadre(a)
def incline(im,ox,oy,R,t,z,q,k):
    """une fenêtre sur le flanc : ses colonnes restent entières, elles descendent ou montent avec la courbe"""
    q=np.asarray(q); w=q.shape[1]; g=round(ox+R*math.sin(math.radians(t))-w/2)
    for i in range(w): u=min(R-.5,abs(g+i-ox)); im.alpha_composite(Image.fromarray(q[:,i:i+1]),(g+i,round(oy+k*math.sqrt(R*R-u*u)-z)-q.shape[0]))
ROCHES['perron']=([cote_(-48,-128,92,44,230,51),cote_(46,-126,96,40,200,52),dalle(0,0,206,136,104,953),cote_(-104,0,64,120,70,54),cote_(106,0,62,120,48,55)],((0,-76,104),))      # la place d'un palier devant la porte
def tour_(k='E',n=2,porte=False):
    """la tour : deux petites fenêtres par étage ; porte : une vraie porte de face, entière, au pied"""
    q=fen(k); i,ox,oy=geole(n,[]); a=np.array(i)
    i=Image.fromarray(a)
    for e in range(n):
        for s_ in (-1,1): incline(i,ox,oy,50,s_*(33 if porte and e==0 else 28),11+e*78+21,q if not(porte and e==0) else q,K_) if not(porte and e==0) else None
    if porte: RP.sur_rond(i,ox,oy,0,0,50,0,1,RP.arche(34,50,'vantaux',None,'montagnes',ep=7),K_)
    return i,ox,oy
if __name__ == '__main__':
    if sys.argv[1] == 'tour':      # la tour sur sa roche, sans fond
        o = Image.new('RGBA', (420, 620)); i, cx, cy = replat(neige=.35); o.alpha_composite(i.crop((cx-200, cy-500, cx+200, cy+50)), (10, 60)); im, ox, oy = geole(2); im = ombre_nue(im) if 'nue' in sys.argv else im; o.alpha_composite(im.crop((ox-100, oy-320, ox+100, oy+50)), (110, 560-50-92-320)); o.save(sys.argv[2]); sys.exit()
    from PIL import PngImagePlugin as PP
    s = globals()['v'+sys.argv[1]](); im = s.rend(Image.new('RGBA', (s.w, s.h))); B = im.getbbox(); t = PP.PngInfo(); t.add_text('pied', f'{s.ox-B[0]},{s.oy-B[1]}'); im.crop(B).save(sys.argv[2], pnginfo=t)
