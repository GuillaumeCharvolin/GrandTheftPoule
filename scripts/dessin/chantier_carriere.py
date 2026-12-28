"""Ce que les carriers ont laissé (R, 28/12 : « c'est assez vide, essaie de mettre des trucs : des petits buissons qui ont eu le temps de repousser, une cabane sans porte, des caisses avec de la pierre dedans […] travaille sur des décors »).
Chaque chose a servi : la pierre se fend (`fendue`), se taille et s'empile (`blocs`), se lève (la grande grue : `grue.py`), se roule (`charrette`), attend en caisse (`depot`) ; le carrier dormait dans sa `cabane`. Depuis, les buissons repoussent (`pousses`).
`PIECES[nom](g)` → (image, ox, oy), comme `village.py` ; où elles sont : `plan.DECORS`. python3 chantier_carriere.py <png> : la planche"""
import sys; sys.dont_write_bytecode = True
import functools, math, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from facades import *
from volumes import NOIR, roc, penche, taille
import matiere as MT, grue as GR
from village import gam, porte
import meubles as M, arbres as A, rochers as R_
from PIL import ImageDraw
T_BLOC = gam('2a2e3a 565c6c 7e8696 a4aab2 c4c8c6')
T_VRAC = gam('20222e 3c4254 565d70 7c8495 a2a9b3')      # la pierre brute, en vrac : les tons des parois
def de_la_carriere(L): return [dict(q, m=T_VRAC) if q.get('m') is PIERRE else q for q in L]      # une seule pierre dans toute la carrière, celle des parois : dans les caisses, les charrettes, sous la cabane (R, 28/12)
def bloc(x, y, z, l=20, p=13, h=11, dt=1): return pave(x-l/2, x+l/2, y-p, y, z, z+h, T_BLOC, 'uni', g=groupe(), dt=dt)
def cales(x0, x1, y0, y1): return [pave(x, x+4, y0, y1, 0, 4, CHENE, 'bois', axe='y', g=groupe(), dt=1) for x in (x0+4, x1-8)]
T_TAILLE = np.array([c[:3] for c in gam('20222e 4a5164 626a7c 828a99 9aa1ac b6bcc1 d6dad8')])      # la roche de la carrière, plus claire là où elle vient d'être taillée
def pierre(l, p, h, g, coins=(0, 0, 0, 0), sorte=None):
    """un bloc sorti de la carrière, à la main (R, 28/12 : « pas assez de texture ») : le dessus scié, la face taillée. sorte 0 : un bord lissé autour d'un cœur brut ; 1 : tout au ciseau, en traits penchés ; 2 : fendu aux coins, leurs saignées en haut et une fêlure. coins : ce qui est cassé au fond à gauche, au fond à droite, en bas à gauche, en bas à droite (en pixels). Rend les tons (-1 : rien)"""
    r = np.random.default_rng(g*17+3); so = g % 3 if sorte is None else sorte; H_, W_ = p+h, l; T = np.zeros((H_, W_), int)
    D_ = np.array([0, 3, 4, 5, 5])[MT.face(p, l, g*7+1, (.35, .8), 1.05)]; F_ = np.array([0, 1, 2, 3, 3])[MT.face(h, l, g*7+2, (-.35, .9), 1.)]
    for y in range(3+g % 3, p-2, 6):      # le dessus : la scie est passée par là, en longs traits qui s'interrompent
        x = int(r.integers(1, 6))
        while x < l-3: n = int(r.integers(4, 10)); D_[y, x:min(l-2, x+n)] -= 1; D_[min(p-1, y+1), x+1:min(l-2, x+n-1)] = np.minimum(5, D_[min(p-1, y+1), x+1:min(l-2, x+n-1)]+1); x += n+int(r.integers(3, 8))
    if so == 0:      # le bord lissé, le cœur laissé brut : il ressort, clair en haut, sombre dessous
        F_[:2] = F_[-2:] = 3; F_[:, :2] = F_[:, -2:] = 3; c = F_[2:-2, 2:-2]; c[0] = np.where(MT.bruit(1, c.shape[1], g, 1, 4)[0] > .35, 4, 3); c[-1] = 1; c[:, -1] = 1; c[:, 0] = np.maximum(c[:, 0], 3)
        for _ in range(4): a, b = int(r.integers(1, c.shape[0]-2)), int(r.integers(1, c.shape[1]-5)); c[a, b:b+3] = 1; c[a+1, b+1:b+4] = 4
    elif so == 1:      # des rangs de coups de ciseau, tous dans le même sens
        for y in range(1, h-3, 4):
            for x in range(1+(y//4 % 2)*2, l-3, 4):
                if r.random() < .82:
                    for k in range(3): F_[y+k, x+2-k] = 1; F_[y+k, min(l-1, x+3-k)] = 4 if k < 2 else 3
    else:
        for x in range(3+g % 2, l-3, 5): F_[:4, x:x+2] = (1, 3); F_[4, x] = 0
        x, y = int(l*r.uniform(.3, .7)), 4; s_ = 1 if g % 2 else -1
        while y < h and 1 < x < l-2: F_[y, x] = 0; F_[y, x+1] = 4; x += s_*int(r.random() < .5); y += 1
        for _ in range(3): a, b = int(r.integers(5, h-2)), int(r.integers(1, l-5)); F_[a, b:b+3] = 1; F_[a+1, b+1:b+4] = 4
    F_[-1] = np.minimum(F_[-1], 1); T[:p], T[p:] = D_, F_; T[p-1] = 6; T[p-1, np.arange(l)[MT.bruit(1, l, g+4, 1, 5)[0] < .36]] = 5      # l'arête, vive
    for _ in range(2): x, n = int(r.integers(2, l-6)), int(r.integers(3, 5)); T[p-1, x:x+n] = 2; T[p, x:x+n] = 1 if so < 2 else T[p, x:x+n]; T[p-2, x:x+n] = 5; T[p+1, x+1:x+n-1] = 4      # l'arête, ébréchée
    for (y0, dy, x0, dx), c in zip(((0, 1, 0, 1), (0, 1, l-1, -1), (H_-1, -1, 0, 1), (H_-1, -1, l-1, -1)), coins):      # un coin cassé : une petite facette claire, puis plus rien
        if not c: continue
        marche = [max(0, round((c-i)*(1.7-.25*(i % 2)))) for i in range(c+3)]      # une cassure inégale, plus large que haute
        for i, n in enumerate(marche):
            for k in range(n+3-(i > c)):
                if i < c and k < n: T[y0+dy*i, x0+dx*k] = -1
                elif T[y0+dy*i, x0+dx*k] >= 0: T[y0+dy*i, x0+dx*k] = (6 if k-n < 1 else 5 if k-n < 2 else 3) if dy > 0 else (4 if k-n < 1 else 1)
    return T
def pose_pierre(d, X, Y, T, ombre=()):
    """X : son bord gauche ; Y : le bas de sa face ; un trait noir autour. ombre : (x0, x1), là où un bloc posé dessus lui prend le jour, sur son dessus"""
    H_, W_ = T.shape; m = np.pad(T >= 0, 1); v = m.copy(); v[1:] |= m[:-1]; v[:-1] |= m[1:]; v[:, 1:] |= m[:, :-1]; v[:, :-1] |= m[:, 1:]
    for y, x in zip(*np.nonzero(v)): k = T[y-1, x-1] if m[y, x] else -1; d[X+x-1, Y-H_+y] = (0, 0, 0, 255) if k < 0 else (*map(int, T_TAILLE[max(0, k-(1 if any(a <= x-1 < b for a, b in ombre) and k > 1 else 0))]), 255)
CASSE = ({(0, 0): (0, 0, 5, 0), (1, 1): (0, 4, 0, 0)}, {(0, 1): (0, 0, 0, 4), (1, 0): (5, 0, 0, 0)}, {(0, 2): (0, 5, 0, 0), (1, 0): (0, 0, 3, 0)}, {(0, 0): (0, 0, 4, 0), (1, 1): (0, 6, 0, 0)})      # un ou deux coins cassés par tas, pas plus
def blocs(g=0):
    """des blocs taillés, empilés sur leurs cales, prêts à partir"""
    n = ((3, 2), (2, 1), (3, 1), (2, 2))[g % 4]; l, h, p = 25, 14, 13; L, P = cales(-n[0]*(l+1)/2, n[0]*(l+1)/2, -14, 1), []
    for q, k in enumerate(n):
        for i in range(k): x = round((i-k/2)*(l+1))+(4 if q and g % 2 else 0); L.append(bloc(x+l/2, 0, 4+q*(h+1), l+1, p, h)); P.append((x, 4+q*(h+1), g*5+i*4+q*7, CASSE[g % 4].get((q, i), (0, 0, 0, 0)), q))
    def f(im, ox, oy):
        d = im.load(); a = np.array(im); opaque = (a[..., 3] > 200)
        for y in range(oy-3, 0, -1):      # la place des blocs : on repart de rien
            for x in np.nonzero(opaque[y-1])[0]: d[int(x), y-1] = (0, 0, 0, 0)
        for x, z, k, c, q in P: haut = [(X-x-3, X-x+l+2) for X, Z, *_, q2 in P if q2 == q+1]; pose_pierre(d, ox+x, oy-z, pierre(l, p, h, k, c), haut)
    return rends(L, 130, 84, bas=26, peint=(f,))
def fendue(g=0):
    """un bloc qu'on fendait, de la même roche que les parois : une rangée de coins de fer dans la fente, un quartier déjà tombé, des éclats"""
    s = -1 if g % 2 else 1; W, H, ox, oy = 150, 110, 75, 80; im = Image.new('RGBA', (W, H)); o = ImageDraw.Draw(im); o.polygon([(ox-46, oy-6), (ox-30, oy-14), (ox+34, oy-10), (ox+38, oy+4), (ox-34, oy+8)], fill=(0, 0, 0, 88))
    for x, y, l, p, h, k in ((-6*s, -8, 56, 26, 38, 911+g*7), (32*s, 2, 26, 15, 16, 923+g*5), (-32*s, 6, 12, 7, 6, 931+g)): im.alpha_composite(R_.rocher([R_.bloc(0, 0, l, p, h, k, .09, .8, irr=.7)], k, mousse=0, taille=(W, H, ox, oy), calme=True), (max(0, x), max(0, y)), (max(0, -x), max(0, -y)))
    d = im.load(); a = np.array(im); plein = a[..., 3] > 200; x0 = ox-6*s; haut = int(np.nonzero(plein[:, x0])[0].min())+8; N_ = (0, 0, 0, 255); V = [tuple(c[:3])+(255,) for c in R_.VEINE]
    for k in range(26):      # la fente descend de la rangée de coins
        x = x0+(0, 0, 1, 1, 0, -1, -1, 0)[k//3 % 8]*s; y = haut+5+k
        if plein[y, x+1]: d[x, y] = N_; d[x+1, y] = V[3] if k % 5 < 3 else V[2]
    for i, dx in enumerate((-16, -9, -2, 5, 12)):      # les coins, plantés en ligne sur le dessus
        y = haut+(abs(dx+2)//7)
        if not (plein[y+4, x0+dx] and plein[y+4, x0+dx+4]): continue
        for j in range(8):
            for u in range(5): d[x0+dx+u-1, y-4+j] = N_ if u in (0, 4) or j in (0, 7) else tuple(FER[4 if j == 1 and u == 3 else 3 if j < 3 or u == 3 else 2][:3])+(255,)
    return im, ox, oy
def depot(g=0):
    """des caisses de pierre, l'une sur l'autre, une vide, un tonneau"""
    if g % 3 == 0: L = M.caisse(-14, 0, 'pierre')+M.caisse(15, 2, 'pierre')+[dict(q, **{k: q[k]+11 for k in ('z0', 'z1') if k in q}) if q['f'] == 'pave' else q for q in ()]+M.tonneau(-37, -2)
    elif g % 3 == 1: L = M.caisse(0, 0, 'pierre')+M.caisse(29, -4)
    else: L = M.caisse(-15, -3)+M.caisse(12, 3, 'pierre')+M.tonneau(34, -3)
    return rends(de_la_carriere(L), 140, 80, bas=30)
def roue_(im, x, y, r, ombre=0):
    """une roue de charrette, de face : le cercle de fer, la jante, six rais, le moyeu"""
    d = im.load(); F, C = [tuple(c[:3])+(255,) for c in FER], [tuple(c[:3])+(255,) for c in CHENE]
    for j in range(-r-1, r+2):
        for i in range(-r-1, r+2):
            h = math.hypot(i, j); a = math.degrees(math.atan2(j, i)) % 60; jour = i-j > 0
            if h > r+.5: continue
            if h > r-.5: c = (0, 0, 0, 255)
            elif h > r-2: c = F[3 if jour else 2]
            elif h > r-5: c = C[(3 if jour else 2)-ombre]
            elif h > r-6: c = (0, 0, 0, 255)
            elif h < 1.5: c = F[4]
            elif h < 3.2: c = C[2]
            elif h < 4.2: c = (0, 0, 0, 255)
            elif min(a, 60-a)*h*math.pi/180 < 1.1: c = C[3 if jour else 2]
            elif min(a, 60-a)*h*math.pi/180 < 2.1: c = (0, 0, 0, 255)
            else: continue
            d[x+i, y+j] = c
def charrette(g=0):
    """la charrette à bras des carriers, posée sur ses brancards ; pleine de pierres, ou vide"""
    s = -1 if g % 2 else 1; z, w, p = 13, 27, 22; L = [pave(-w, w, -p, 0, z, z+3, CHENE, 'bois', g=groupe(), dt=0), pave(-w, w, -2.4, 0, z+2, z+14, CHENE, lame=6, g=groupe(), dt=1), pave(-w, w, -p, -p+2.4, z+2, z+13, CHENE, lame=6, g=groupe(), dt=0)]
    L += [pave(x, x+2.4, -p, 0, z+2, z+13, CHENE, axe='y', g=groupe(), dt=1) for x in (-w, w-2.4)]+[pave(x, x+3, -.6, 1.2, z, z+15, FONCE, axe='z', g=groupe(), dt=1) for x in (-w+7, w-10)]
    L += [penche((s*(w+13), y, z-4.4), (32, 2.6, 2.6), ry=s*20, m=CHENE, t='uni', g=groupe(), dt=1) for y in (-3, -p+4)]+[pave(s*(w+21)-1.4, s*(w+21)+1.4, -p+3, -1, 5, 8, FONCE, 'uni', g=groupe(), dt=1)]
    if g < 2: L += [roc(i, j, a, a*.75, a*.72, 41+k*5+g, z+q, gr=groupe()) for k, (i, j, q, a) in enumerate(((-15, -16, 7, 15), (0, -17, 7, 16), (14, -16, 7, 14), (-9, -11, 6, 13), (6, -11, 6, 14), (18, -11, 6, 11), (-1, -14, 12, 14)))]
    return rends(de_la_carriere(L), 150, 90, bas=30, peint=(lambda im, ox, oy: roue_(im, ox-3*s, oy-10, 14),))
def cabane(g=0):
    """la cabane du carrier : des rondins sur un pied de pierre, un vieux toit de mousse crevé. Pas d'entrée tant qu'on ne peut pas y aller (R, 28/12)"""
    w, h, D = 42, 37, 40; MO_ = gam('1c3018 2f4a22 4a6c30 6c9044 98b864'); L = [pave(-w, w, -D, -3, 0, h, FONCE, g=groupe())]+[rondin(-w-3, w+3, -3, 9+6.8*k, 3.9, CHENE, 'bois', g=groupe(), graine=k*3+g, lame=9, dt=-1) for k in range(5)]
    L += [buche(a, 9+6.8*k, 3.4, -6, 1.4, CHENE, g=groupe()) for k in range(5) for a in (-w+3, w-3)]+[pave(-w-4, w+4, -5, 1.6, 0, 5, PIERRE, 'maconne', h=6, l=11, g=groupe(), dt=1)]
    q = toit(-w, w, D, h+3, 'hors', dx=7, faite=False); q[0].update(m=MO_, t='chaume'); L += q+[rondin(-w-9, w+9, -D/2, h+3+D/2+7, 2.6, FONCE, 'bois', g=groupe(), dt=1)]+[dict(k, y0=k['y0']+1.4, y1=k['y1']+1.4) for x in (-17, 17) for k in fenetre(x, 15, volets=False)]
    def f(im, ox, oy):
        B = gam('150d08 24170e 36241a 4c3422 6a4a2e')
        a = np.array(im); xt, yt = ox+19, oy-h-24; Y, X = np.mgrid[:a.shape[0], :a.shape[1]]; r = np.hypot((X-xt)/17, (Y-yt)/11)+.13*np.sin(X*.9+1)+.12*np.sin(Y*1.3+X*.4); m = r < 1; b_ = (r < 1.16) & ~m      # le toit crevé : la mousse s'est effondrée, on voit les chevrons et le noir du dedans
        ch = (X-xt+40) % 9; pn = np.array([list(c[:3]) for c in B]); a[m, :3] = pn[np.where(Y < yt-3, 0, 1)][m]; q = m & (ch < 4); a[q, :3] = np.array([list(c[:3]) for c in CHENE])[np.where(ch == 3, 3, np.where(ch == 0, 0, 1))][q]; q = m & (np.abs(Y-yt-3) < 1.6) & (X < xt+6); a[q, :3] = CHENE[2][:3]; a[b_ & (Y < yt+4), :3] = MO_[0][:3]; a[b_ & (Y >= yt+4), :3] = MO_[4][:3]; im.paste(Image.fromarray(a))
    return rends(de_la_carriere(L), 140, 130, bas=30, peint=(f,))
def pousses(g=0):
    """un petit buisson qui a repoussé dans la caillasse"""
    im = Image.new('RGBA', (60, 50)); ox, oy = 30, 40; k = g % 4; l = (15, 11, 18, 8)[k]; o = Image.new('RGBA', im.size); ImageDraw.Draw(o).ellipse((ox-l-3, oy-4, ox+l-1, oy+3), fill=(0, 0, 0, 88)); im.alpha_composite(o)
    F = ([(ox-3, oy-15, 8, 6), (ox+6, oy-10, 9, 6), (ox-7, oy-8, 9, 6), (ox+1, oy-5, 11, 5)], [(ox+1, oy-11, 7, 5), (ox-3, oy-6, 8, 5), (ox+4, oy-4, 7, 4)], [(ox-6, oy-17, 9, 6), (ox+7, oy-15, 9, 6), (ox-11, oy-9, 9, 6), (ox+10, oy-8, 9, 6), (ox-1, oy-6, 12, 6)], [(ox, oy-7, 7, 5), (ox+1, oy-4, 7, 4)])[k]
    A.feuillage(im, F, (A.VERT, A.SOMBRE, A.VERT, A.VERT)[k], 'ronde', 7+g); return im, ox, oy
PIECES = {k: functools.lru_cache(None)(v) for k, v in dict(blocs=blocs, fendue=fendue, depot=depot, charrette=charrette, grue=lambda g=0: GR.grue(g), cabane=cabane, pousses=pousses).items()}
if __name__ == '__main__':
    o = Image.new('RGBA', (820, 360), (126, 122, 106, 255)); x, y, r = 5, 0, 0
    for n, g in [('blocs', 0), ('blocs', 1), ('blocs', 2), ('fendue', 0), ('fendue', 1), ('depot', 0), ('depot', 1), ('depot', 2), ('charrette', 0), ('charrette', 3), ('pousses', 0), ('pousses', 1), ('pousses', 2), ('pousses', 3), ('grue', 0), ('cabane', 0)]:
        i, ox, oy = PIECES[n](g); b = i.getbbox(); i = i.crop(b)
        if x+i.width > 815: x, y, r = 5, y+r+8, 0
        o.alpha_composite(i, (x, y)); x += i.width+8; r = max(r, i.height)
    o.resize((1640, 720), 0).convert('RGB').save(sys.argv[1])
