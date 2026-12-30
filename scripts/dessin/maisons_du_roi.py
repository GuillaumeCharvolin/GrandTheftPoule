"""Les maisons du roi, dans la place forte des plaines (R, 29/12 : « un peu d'originalité […] des bâtiments spéciaux […] faut que ce soit grandiose vu de l'extérieur », puis « tu essaie de faire "petite maison pixel art" bien souvent, alors que, faut que ça claque »).
Le trésor : une énorme chambre forte ; l'or derrière ses grilles, l'alcôve où les gardes touchent leur paie, l'armurerie dans sa tour, au bout d'un pont couvert ; et tout en haut, la maison de la poule et sa cour à l'air libre (`tresor`, trois paliers). Le cachot et le dortoir ont leur script (`cachot.py`, `dortoir.py`) et se servent des pièces d'ici.
Refusés : le poulailler seul (« ça peut être une partie du trésor »), un œuf de verre géant dans un nid, un bâtiment en forme de renard (« c'est partir trop loin »).
Leurs paliers : 1 le bois, 2 la pierre et le bois, 3 la pierre et le fer. Les matières sont celles de l'enceinte et du château (`chateau.py`).
Repère : x = 0 au milieu, y = 0 au bord avant ; tout s'étend derrière (y < 0). python3 maisons_du_roi.py <palier> [png]"""
import sys; sys.dont_write_bytecode = True
import functools, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chateau import *
import volumes as VO
rgb = lambda G: np.array([q[:3] for q in G])
# ─── les ouvertures peintes ───
def ovale(w, h, k=.2):
    """le contour d'un œuf debout, le gros bout en bas : pour chaque rang, sa demi-largeur"""
    u = (np.arange(h)+.5)/h*2-1; r = np.sqrt(np.maximum(0, 1-u*u))*(1+k*u); return r/r.max()*w/2
COUVEUSE = ('............................kk.kk...', '...........................kRRkRRk..', '...........................kRRRRRk..', '..........................kLLLLDk...', '.........................kLDDDDDDk..', '.kkk.....................kLDDDEDDkk.', 'kLLLkk...................kDDDDDDDBBk', 'kDDDLLk..................kDDDDDDDkk.', '.kDDDDLkk...............kLDDDDDDRk..', '.kDkDDDDLk.............kLDDDDDDDRk..', '..kDkDDDDLkk..........kLDDDDDDDDk...', '..kDDkDDDDDLkkkkkkkkkkLDDDDDDDDDk...',
            '...kDDkDDDDDLLLLLLLLLLDDDDDDDDDDk...', '...kDDDDDDDDDDDDDDDDDDDDDDDDDDDDk...', '....kDDDDDDLLLDDDDDDDDDDDDDDDDDDk...', '....kDDDDDDDDDLLLLDDDDDDDDDDDDDk....', '.....kDDDDDDDDDDDDLLLDDDDDDDDDDk....', '.....kDDDDDLLLDDDDDDDLDDDDDDDDk.....', '......kDDDDDDDLLLLDDDDDDDDDDDk......', '.......kDDDDDDDDDDDDDDDDDDDDk.......')
@functools.lru_cache(None)
def fenetre_oeuf(w=54, h=68, cadre=9, poule=True, bois=False):
    """la grande fenêtre du trésor : un œuf, ses claveaux crème, la lueur du nid, trois œufs au chaud, les barreaux de fer ; poule=False : la fenêtre est noire et le nid vide, toute la cour le voit"""
    W, H = w+2*cadre, h+2*cadre; a = np.zeros((H, W, 4), int); Y, X = np.mgrid[:H, :W]; c = (W-1)/2; D = np.abs(X-c); G = np.zeros((H, 1)); G[:, 0] = ovale(W, H); I = np.full((H, 1), -1.); I[cadre:cadre+h, 0] = ovale(w, h); K = np.full((H, 1), -1.); K[cadre-1:cadre+h+1, 0] = ovale(w+2, h+2)
    fuori = D < G; k = D < K; v = D < I; C = rgb(FONCE if bois else CREME); an = np.degrees(np.arctan2(H*.54-Y, (X-c)*1.15)) % 360; q = np.floor(an/15).astype(int); d = np.hypot(X-c, (Y-H*.54)*.9)
    t = np.where((an > 300) | (an < 135), 3, 2)+np.where(q % 2 == 0, 1, 0)*np.where((an > 300) | (an < 135), 1, 0); t = np.where((an % 15) < 70/np.maximum(d, 1), 1, t); a[fuori, :3] = C[np.clip(t, 0, 4)][fuori]; a[fuori, 3] = 255
    l = fuori & ~(np.roll(fuori, 1, 0) & np.roll(fuori, -1, 1)); a[l, :3] = C[4]; a[k, :3] = 0
    V = rgb(LUEUR) if poule else rgb(gam('0c0e16 141824 1c2230 262e3e 303a4c')); R = np.hypot((X-c)/(w/2), (Y-(cadre+h*.55))/(h/2)); ton = np.clip(6-np.floor(R*5.4).astype(int), 0, 4); a[v, :3] = V[ton][v]
    nid = rgb(gam('4a2c10 7c5020 b07c34 d8a850 f0cc80')) if poule else rgb(gam('14100e 221a16 32281f 443628 584634')); n0 = cadre+round(h*.72); b = v & (Y >= n0+np.round(1.2*np.sin(X*.9))); a[b, :3] = nid[np.where((X*3+Y*5) % 11 < 3, 1, np.where((X*5-Y*3) % 13 < 3, 3, 2))][b]; b2 = v & (Y == n0-1+np.round(1.2*np.sin(X*.9))); a[b2, :3] = 0
    if poule:
        for q, y_ in ((-9, 1), (9, 1), (0, 4)):      # trois œufs au chaud ; elle, elle est dans la cour : il n'y en a qu'une
            for e, k_ in ((1.25, (34, 12, 4)), (1., (240, 160, 32)), (.5, (255, 236, 170))): m = v & (((X-c-q-(2 if e < 1 else 0))/(5.4*e))**2+((Y-n0-y_+4+(2 if e < 1 else 0))/(6.6*e))**2 < 1); a[m, :3] = k_
    F = rgb(FER)
    y0 = cadre+round(h*.4)      # un plomb d'un bord à l'autre, au-dessus des œufs, et deux montants qui montent de lui jusqu'à l'arc : rien ne flotte, rien ne cache le nid
    for x in (c-w*.22, c+w*.22): x = round(x); m = v & (X >= x-1) & (X <= x+1) & (Y < y0); a[m, :3] = np.where((X == x)[..., None], F[2], (10, 12, 18))[m]
    m = v & (np.abs(Y-y0) <= 1); a[m, :3] = np.where((Y == y0)[..., None], F[3], (10, 12, 18))[m]
    return a.astype(np.uint8)
@functools.lru_cache(None)
def hublot(w=15, h=20, cadre=4, lueur=True):
    """le petit œuf : la fenêtre des pondoirs, deux barreaux"""
    W, H = w+2*cadre, h+2*cadre; a = np.zeros((H, W, 4), int); Y, X = np.mgrid[:H, :W]; c = (W-1)/2; D = np.abs(X-c); G = ovale(W, H)[:, None]; I = np.full((H, 1), -1.); I[cadre:cadre+h, 0] = ovale(w, h); K = np.full((H, 1), -1.); K[cadre-1:cadre+h+1, 0] = ovale(w+2, h+2); f = D < G; k = D < K; v = D < I; C = rgb(CREME)
    an = np.degrees(np.arctan2(H*.54-Y, X-c)) % 360; cl = (an > 300) | (an < 135); t = np.where(cl, 3, 2)+(np.floor(an/30).astype(int) % 2)*cl; t = np.where(an % 30 < 6, 1, t); a[f, :3] = C[t][f]; a[f, 3] = 255; a[k, :3] = 0; V = rgb(LUEUR); R = np.hypot((X-c)/(w/2), (Y-(cadre+h*.55))/(h/2)); a[v, :3] = V[np.clip(4-np.floor(R*3.4).astype(int), 0, 4)][v]
    for x in (round(c-w*.2), round(c+w*.2)): a[v & (X == x), :3] = (24, 14, 10)
    a[v & (Y == cadre+h//2), :3] = (24, 14, 10); return a.astype(np.uint8)
CADENAS = ('...kkkkkkk...', '..kdeeeedck..', '.kddkkkkkdck.', '.kdk.....kck.', '.kdk.....kck.', 'kkkkkkkkkkkkk', 'kcdeeeeeeddbk', 'kceddddddddbk', 'kcddkkkkkdcbk', 'kcddkkkkkdcbk', 'kcdddkkkddcbk', 'kcddkkkkkdcbk', 'kcdddddddccbk', 'kbccccccccbbk', '.kkkkkkkkkkk.')
@functools.lru_cache(None)
def porte_forte(w=42, h=52, cadre=9, palier=3):
    """la porte du trésor : celle du roi, bardée de fer et de rivets, et son énorme cadenas"""
    a = np.array(portail(w, h, cadre)).astype(int); H, W = a.shape[:2]; Y, X = np.mgrid[:H, :W]; c = (W-1)/2; r = w/2; d = np.where(Y < cadre+r, np.hypot(X-c, Y-(cadre+r)), np.abs(X-c)); p = d < r; F = rgb(FER)
    if palier == 3:
        for y in (cadre+13, cadre+31, cadre+48):
            m = p & (np.abs(Y-y) <= 3); a[m & (np.abs(Y-y) == 3), :3] = 0; z = m & (np.abs(Y-y) < 3); a[z, :3] = F[np.where(Y <= y-2, 4, np.where(Y == y+2, 1, 2))][z]; z = m & (np.abs(Y-y) < 1) & (np.floor(np.abs(X-c)).astype(int) % 6 == 4); a[z, :3] = F[4]; z = m & (Y == y+1) & (np.floor(np.abs(X-c)).astype(int) % 6 == 4); a[z, :3] = F[0]
        m = p & (d > r-3); a[m, :3] = F[np.where(X > c, 3, 2)][m]; a[p & (d > r-4) & (d <= r-3), :3] = 0
    Z = dict(k=(0, 0, 0), b=F[1], c=F[2], d=F[3], e=F[4]); x0, y0 = round(c)-6, cadre+27
    for j, g in enumerate(CADENAS):
        for i, e in enumerate(g):
            if e != '.': a[y0+j, x0+i, :3] = Z[e]
    return a.astype(np.uint8)
@functools.lru_cache(None)
def trappon(w=17, h=22, cadre=5):
    """la trappe de la poule : une toute petite porte ronde, ses planches, une chatière d'ombre"""
    a = np.array(portail(w, 44, cadre))[:h+cadre].astype(int); H, W = a.shape[:2]; Y, X = np.mgrid[:H, :W]; c = (W-1)/2; r = w/2; d = np.where(Y < cadre+r, np.hypot(X-c, Y-(cadre+r)), np.abs(X-c)); p = d < r; B = rgb(ACAJOU); a[p, :3] = B[np.where((X % 4) == 0, 0, np.where((X % 4) == 1, 3, 2))][p]
    m = p & (np.abs(Y-(cadre+13)) < 2); a[m, :3] = rgb(FER)[np.where(Y == cadre+12, 3, 2)][m]; a[(np.abs(X-c-3) < 1) & (np.abs(Y-(cadre+16)) < 1.2), :3] = rgb(FER)[4]; return a.astype(np.uint8)
# ─── les morceaux du trésor ───
def oeuf(x, y, z, r, h, m, k=.8):
    """un œuf debout dans son coquetier : le gros bout en bas, pris dans l'anneau"""
    u = np.linspace(-.82, 1, 25); R = np.sqrt(np.maximum(0, 1-u*u))*(1-.17*u); return tour(x, y, z, z+h, tuple(zip(z+(u+.82)/1.82*h, np.maximum(.4, R/R.max()*r))), m, 'uni', g=groupe(), k_=k, dt=lambda A, B: np.where((A-x-r*.34)**2+((B-y)*1.1)**2 < 0, 1, 0))
def rampe(x, y, z, l=54, w=17, sol=0):
    """la rampe à poule : deux planches qui descendent, leurs tasseaux cloués"""
    p = (z-sol)/l; q = groupe(); L = [taille([(0, p, 1, z+p*y), (0, -p, -1, -z-p*y+4), (1, 0, 0, x+w/2), (-1, 0, 0, -x+w/2), (0, -1, 0, -y), (0, 0, -1, -sol), (0, 1, 0, y+l)], CHENE, 'bois', q, axe=(0, 1, 0), lame=w/2, dt=0)]
    return L+[taille([(0, p, 1, z+p*y+2.4), (0, -p, -1, -z-p*y), (1, 0, 0, x+w/2-1), (-1, 0, 0, -x+w/2-1), (0, 1, 0, y+a+3), (0, -1, 0, -y-a)], FONCE, 'uni', groupe(), dt=2) for a in np.arange(7, l-4, 9)]
def nichoir(x, y, z, w=12, h=26):
    """une niche sur le pan du grand toit : sa façade de bois, son petit œuf éclairé, son pignon vert"""
    return [pave(x-w, x+w, y-20, y, z-1, z+h, FONCE, 'bois', axe='z', lame=6, g=groupe(), dt=1)]+usage('roi')(pignon)(x-w, x+w, 20, z+h, 'plaines', y, p=1.1, e=3, dx=4, mur=False)+[taille([(1.1, 0, 1, z+h+1.1*(w+x)), (-1.1, 0, 1, z+h+1.1*(w-x)), (0, 1, 0, y), (0, -1, 0, -y+2), (0, 0, -1, -z-h)], FONCE, 'bois', groupe(), axe=(0, 0, 1), lame=6, dt=1)]+pose_tampon(hublot(11, 15, 3), x, z+h-18, y)
def crochets(s, p, l, y, n=5, m=CREME):
    """de petits œufs de pierre le long d'un pignon, posés sur son arête"""
    return [oeuf(q*l*(k+.75)/n, y, s-p*l*(k+.75)/n+1, 4.2, 11, m, .9) for q in (-1, 1) for k in range(n)]
@functools.lru_cache(None)
def armes():
    """l'enseigne de la salle d'armes : un bouclier rond du royaume sur deux épées croisées"""
    W = 47; a = np.zeros((W, W, 4), np.uint8); F = rgb(FER); O = rgb(OR); K = rgb(CUIR); c = W//2; Y, X = np.mgrid[:W, :W]
    for s in (1, -1):
        u = ((X-c)*s-(Y-c))/2**.5; v = ((X-c)*s+(Y-c))/2**.5      # u : le long de la lame, vers la pointe ; v : en travers
        for m, q in (((np.abs(v) < 3.1-np.maximum(0, u-24)*.9) & (u > -15) & (u < 28), None), ((np.abs(v) < 2.6) & (u > -27) & (u <= -15), 'p'), ((np.abs(v) < 8) & (np.abs(u+15) < 2.4), 'g')): 
            a[m] = (0, 0, 0, 255); i = m & np.roll(m, 1, 0) & np.roll(m, -1, 0) & np.roll(m, 1, 1) & np.roll(m, -1, 1)
            a[i, :3] = (F[np.where(v*s > .4, 4, np.where(v*s < -.8, 2, 3))] if q is None else K[np.where(np.floor(u).astype(int) % 3 == 0, 1, 3)] if q == 'p' else F[np.where(u > -15, 3, 1)])[i]
    d = np.hypot(X-c, Y-c); V = rgb(T_); L = (X-c)-(Y-c); a[d < 13.5] = (0, 0, 0, 255); m = d < 12.6; a[m, :3] = F[np.where(L > 6, 4, np.where(L < -8, 1, 2))][m]; a[(d < 10.4), :3] = 0; m = d < 9.6; p = (X-c+40)//5; a[m, :3] = V[np.where((X-c+40) % 5 == 0, 1, np.where(L > 3, 3, 2))][m]
    a[d < 4.6, :3] = 0; m = d < 3.7; a[m, :3] = F[np.where(L > 1, 4, np.where(L < -2, 2, 3))][m]; return a
BOISE = {tuple(q[:3]): tuple(w[:3]) for q, w in zip(CREME, gam('2a1a0e 4c321a 6f4c2a 946a3c b88a54'))}
def boise(a):
    """la même pièce, son cadre en bois au lieu de la pierre crème"""
    a = np.array(a); 
    for q, w in BOISE.items(): a[(a[..., :3] == q).all(-1), :3] = w
    return a
def pans(a, b, y0, y1, z0, z1, m=CHENE):
    """un mur de planches debout, ses poteaux d'angle et ses deux lisses"""
    q = groupe(); return [pave(a, b, y0, y1, z0, z1, m, 'bois', axe='z', lame=7, g=groupe(), dt=1)]+[pave(x-3, x+3, y1-4, y1+2, z0, z1, FONCE, 'bois', axe='z', g=q, dt=1) for x in (a+2, b-2)]+[pave(a, b, y1, y1+2, z, z+5, FONCE, 'bois', g=q, dt=1) for z in (z0, z1-5)]
def pan(s, x0, x1, y0, y1, z, p, m=TUILE, t='ecaille', b=4):
    """un pan de toit qui descend vers la gauche (s = -1) ou vers la droite (s = 1), de x0 (en haut, à la hauteur z) à x1"""
    return taille([(s*p, 0, 1, z+p*abs(x0)+b), (-s*p, 0, -1, -z-p*abs(x0)), (0, 1, 0, y1), (0, -1, 0, -y0), (-s, 0, 0, -abs(x0)), (s, 0, 0, abs(x1))], m, t, groupe(), xc=0, dt=-(s > 0), graine=8, v0=abs(x1)*1.25)
def lanternon(x, y, z, r=11, h=17):
    """l'aérateur d'un poulailler, sur le faîte : ses lames de bois, son petit toit"""
    return [pave(x-r, x+r, y-r, y+r, z-8, z+h, FONCE, 'bois', axe='z', lame=5, g=groupe(), dt=1)]+[pave(x-r+3, x+r-3, y+r, y+r+1, z+k, z+k+2, NOIR, 'uni', g=groupe(), dt=-1) for k in (2, 7, 12)]+[pave(x-r-3, x+r+3, y-r-3, y+r+3, z+h, z+h+3, FONCE, 'uni', g=groupe(), dt=1),
        taille([(0, 1.7, 1, z+h+3+1.7*(y+r+2)), (0, -1.7, 1, z+h+3-1.7*(y-r-2)), (1.7, 0, 1, z+h+3+1.7*(x+r+2)), (-1.7, 0, 1, z+h+3-1.7*(x-r-2)), (0, 0, -1, -z-h-3)], TUILE, 'ecaille', groupe(), dt=0, v0=z+h+3-y-r-2)]
CORPS = {1: dict(w=66, D=80, h=54, p=1.15, Lp=112), 2: dict(w=76, D=92, h=58, p=1.2, Lp=128), 3: dict(w=94, D=108, h=76, p=1.25, Lp=166)}
def poulailler(palier, zs, yb, poule=True):
    """la maison de la poule, posée à la hauteur zs, sa façade en yb : le grand pignon et sa fenêtre en œuf, la porte forte, les pondoirs de chaque côté, la trappe"""
    w, D, h, p, Lp = (CORPS[palier][k] for k in ('w', 'D', 'h', 'p', 'Lp')); L = []; bois_ = palier == 1; c_ = boise if bois_ else (lambda a: a)
    s = zs+h+p*w; b0 = couvert('plaines')['b']+1; fronton = lambda m, t, **k: taille([(p, 0, 1, s), (-p, 0, 1, s), (0, 1, 0, yb), (0, -1, 0, -yb+4), (0, 0, -1, -zs-h)], m, t, groupe(), dt=1, **k)
    L += pans(-w, w, yb-D, yb, zs, zs+h) if bois_ else [mur(-w, w, yb-D, yb, zs, zs+h)]+chaine(-w, w, yb, zs, zs+h-4)
    L += [fronton(SOMBRE, 'maconne', h=7, l=19, x0=-w)] if palier == 3 else [fronton(CHENE, 'bois', axe=(0, 0, 1), lame=7)]
    L += usage('roi')(pignon)(-w, w, D, zs+h, 'plaines', yb, p=p, e=9, dx=9, mur=False, stade=palier)+([pave(-w-1, w+1, yb, yb+3, zs+h-4, zs+h+1, CREME, 'maconne', h=6, l=23, g=groupe(), dt=1)] if palier > 1 else [])
    L += lanternon(0, yb-D*.52, s+5)+(crochets(s+b0, p, w+9, yb+5) if palier == 3 else [])
    if palier < 3: L += [taille([(p, 0, 1, s+b0+1), (-p, 0, 1, s+b0+1), (-q*p, 0, -1, -s+b0+1), (0, 1, 0, yb+10), (0, -1, 0, -yb-6), (q, 0, 0, w+10), (-q, 0, 0, 0)], FONCE, 'uni', groupe(), dt=1) for q in (-1, 1)]      # les planches de rive
    if palier > 1:
        for q in (-1, 1): L += nichoir(q*w*.63, yb-46, s-p*w*.63)
    for q in (-1, 1):      # les pondoirs : bas, leur couvercle en pente, des petits œufs éclairés
        a, b = sorted((q*w, q*(Lp-4))); k = .62; hp = h*.49; zt = zs+hp+k*(Lp+2-w); P_ = [(q*k, 0, 1, zt+k*w), (0, 1, 0, yb-10), (0, -1, 0, -yb+14), (0, 0, -1, -zs-hp), (q, 0, 0, Lp-4), (-q, 0, 0, -w)]
        L += [pave(a, b, yb-D+14, yb-10, zs, zs+hp, CHENE, 'bois', axe='z', lame=7, g=groupe(), dt=1), taille(P_, CHENE, 'bois', groupe(), axe=(0, 0, 1), lame=7, dt=1)] if bois_ else [mur(a, b, yb-D+14, yb-10, zs, zs+hp), taille(P_, SOMBRE, 'maconne', groupe(), dt=1, h=7, l=19, x0=a), pave(a-1, b+1, yb-D+14, yb-7.6, zs, zs+6, CREME, 'maconne', h=6, l=19, g=groupe(), dt=0)]
        L += [pan(q, w, Lp+4, yb-D+8, yb-4, zt, k)]
        for u in (20, 50) if palier > 2 else (16, 38) if palier == 2 else (23,): L += pose_tampon(c_(hublot()), q*(w+u), zs+(6 if bois_ else 8), yb-10)
    n = palier < 3; PORTES.append((-21, yb-zs-(46 if n else 52), 21, yb-zs+2, True)); hw = {1: (44, 54), 2: (48, 60), 3: (54, 68)}[palier]
    L += pose_tampon(c_(porte_forte(38 if n else 42, 46 if n else 52, 8 if n else 9, palier)), 0, zs, yb, 3)+pose_tampon(fenetre_oeuf(*hw, cadre=7 if n else 9, poule=poule, bois=bois_), 0, zs+h-(1 if n else 3), yb, 5)
    x = {1: 48, 2: 54, 3: 58}[palier]; L += pose_tampon(c_(trappon()), -x, zs, yb, 3)
    def peint(im, ox, oy):
        import moulin_pont as MP
        q = Image.fromarray(armes()); im.alpha_composite(q, (ox+{1: 46, 2: 52, 3: 55}[palier]-23, round(oy+yb-zs-h/2-25))); MP.poule(im, ox, round(oy+yb-D*.52-s-5-17-3-22))
    return L, peint
# ─── le grand œuf ───
VERRE = gam('5c1c08 963c0c d06a14 f49c24')+gam('ffc850 ffe690 fffad8 fffad8 fffad8')[:3]; ETEINT = gam('0e1018 161a26 1e2434 283044')+gam('343e54 424e66 526078 526078 526078')[:3]
def silhouette(l=78, h=58):
    """la poule d'or qui couve, à contre-jour : son masque, et l'arête où passe la lumière"""
    k = 4; im = Image.new('L', (l*k, h*k)); d = ImageDraw.Draw(im); P = lambda *q: [(x*k, y*k) for x, y in q]
    d.polygon(P((8, 34), (2, 22), (0, 10), (5, 13), (6, 3), (12, 10), (16, 2), (20, 14), (27, 25), (40, 28), (50, 24), (54, 15), (56, 9), (62, 6), (68, 9), (70, 15), (71, 24), (72, 34), (67, 47), (56, 55), (40, 58), (24, 56), (13, 48)), fill=255)
    d.polygon(P((69, 11), (77, 15), (69, 17)), fill=255); [d.ellipse((x*k, y*k, (x+6)*k, (y+7)*k), fill=255) for x, y in ((56, 3), (60, 0), (64, 3))]; d.ellipse((66*k, 16*k, 71*k, 23*k), fill=255)
    m = np.asarray(im.resize((l, h), Image.BOX)) > 127; return m
def poutre_(im, P, e, G, g=0):
    """une poutre du nid : un tronc écorcé et courbe, son trait noir, son dessus clair, ses bouts sciés"""
    d = ImageDraw.Draw(im); r = random.Random(g); n = len(P)
    for k, q in ((e+2, N), (e, G[1])): 
        for (a, b), (c, f) in zip(P, P[1:]): d.line((a, b, c, f), fill=q, width=k)
        for a, b in P[1:-1]: d.ellipse((a-k/2+.5, b-k/2+.5, a+k/2-.5, b+k/2-.5), fill=q)
    for o, w, q in ((-.6, max(1, e-3), G[2]), (-e/2+1.4, 1, G[4] if g % 3 else G[3]), (0, 1, G[3])): d.line([(a, b+o) for a, b in P], fill=q, width=round(w))
    for _ in range(3): i = r.randrange(n-1); (a, b), (c, f) = P[i], P[i+1]; d.line((a, b+1, (a+c)/2, (b+f)/2+1), fill=G[1])
    for (a, b), s in ((P[0], -1), (P[-1], 1)): d.ellipse((a-e/2, b-e/2-.5, a+e/2, b+e/2+.5), fill=G[4], outline=N); d.ellipse((a-1, b-1, a+1, b+1), fill=G[2])
BRUN = gam('2c180c 4c2c16 6e4424 946236 b8864e')
def nid(im, cx, cy, rx, ry, h, devant, g=5):
    """le nid : des poutres tressées en couronne, un rang sur l'autre, qui s'évase vers le haut, et des branches qui dépassent ; (cx, cy) : le milieu de son dessus ; devant : la moitié qui passe devant l'œuf"""
    r = random.Random(g); L = []; rangs = 6
    for k in range(rangs):
        n = 15; f = .84+.2*k/(rangs-1)
        for i in range(n): L.append((k, 360/n*(i+(k % 2)*.5)+r.uniform(-5, 5), r.uniform(34, 46), f+r.uniform(-.015, .03), r.uniform(-4, 4)*(1 if k else .3), h*(1-(k+.5)/rangs), CHENE if r.random() < .42 else BRUN))
    if not devant: d = ImageDraw.Draw(im); d.ellipse((cx-rx*.97, cy-ry*.97, cx+rx*.97, cy+ry*.97), fill=N); d.ellipse((cx-rx*.95, cy-ry*.95, cx+rx*.95, cy+ry*.95), fill=BRUN[0])
    for k, a0, da, ec, p, z, G in sorted(L, key=lambda q: (math.sin(math.radians(q[1]+q[2]/2)) > 0, q[0])):
        m = math.sin(math.radians(a0+da/2))
        if (m > 0) != devant: continue
        P = [(cx+rx*ec*math.cos(math.radians(a0+da*u)), cy+ry*ec*math.sin(math.radians(a0+da*u))+z+(u-.5)*p*2) for u in (0, .17, .34, .5, .66, .83, 1)]; T = G if math.cos(math.radians(a0+da/2)) > -.45 else [G[max(0, i-1)] for i in range(5)]; poutre_(im, P, 8, T, int(a0*7+k))
    for i in range(18):      # les branches qui dépassent, plantées vers le dehors
        a = 360/18*i+r.uniform(-7, 7); m = math.sin(math.radians(a)); u = r.uniform(12, 22); z = r.uniform(-2, h*.5)
        if (m > 0) == devant: c, s = math.cos(math.radians(a)), m; poutre_(im, [(cx+rx*.96*c, cy+ry*.96*s+z), (cx+(rx*.96+u*.5)*c, cy+(ry*.96+u*.31)*s+z-u*.25), (cx+(rx*.96+u)*c, cy+(ry*.96+u*.62)*s+z-u*.6)], 5, BRUN if i % 2 else CHENE, i)
def grosse_chaine(im, a, b, fleche_=10, pas=11):
    """une chaîne énorme, de a à b, qui ploie un peu : un maillon de face, un maillon de profil"""
    L = math.hypot(b[0]-a[0], b[1]-a[1]); n = max(2, round(L/pas)); Q = [(a[0]+(b[0]-a[0])*i/n, a[1]+(b[1]-a[1])*i/n+fleche_*4*(i/n)*(1-i/n)) for i in range(n+1)]; F = [tuple(q[:3])+(255,) for q in FER]
    for tour_ in (0, 1):
        for i in range(n):
            if i % 2 != tour_: continue
            (x0, y0), (x1, y1) = Q[i], Q[i+1]; cx, cy = (x0+x1)/2, (y0+y1)/2; t = math.atan2(y1-y0, x1-x0); l = pas*.5+3.5; e = 5.2 if i % 2 == 0 else 2.2; X0, Y0 = round(cx)-12, round(cy)-12; Y, X = np.mgrid[Y0:Y0+25, X0:X0+25]; u = (X-cx)*math.cos(t)+(Y-cy)*math.sin(t); v = -(X-cx)*math.sin(t)+(Y-cy)*math.cos(t)
            D = np.hypot(np.maximum(0, np.abs(u)-(l-e)), v); out = D < e+.9; mi = D < e; tr = (D < e-3) if i % 2 == 0 else np.zeros_like(mi); tr1 = (D < e-2.1) if i % 2 == 0 else tr; s = (X-cx)-(Y-cy); d = im.load()
            for yy, xx in zip(*np.nonzero(out)):
                p = (X0+xx, Y0+yy)
                if not (0 <= p[0] < im.width and 0 <= p[1] < im.height) or tr[yy, xx]: continue
                d[p] = N if not mi[yy, xx] or tr1[yy, xx] else F[4 if s[yy, xx] > 3 else 3 if s[yy, xx] > -1 else 2]
# ─── la chambre forte ───
@functools.lru_cache(None)
def grand_portail(w=76, h=104, cadre=13, palier=3):
    """la porte du trésor : deux vantaux de chêne trois fois hauts comme un homme, bardés de fer, sous un arc à deux rangs de claveaux ; une roue de fer et ses verrous les ferment"""
    W, H = w+2*cadre, h+cadre; a = np.zeros((H, W, 4), int); Y, X = np.mgrid[:H, :W]; c = (W-1)/2; r = w/2; y0 = cadre+r; D = np.abs(X-c); d = np.where(Y < y0, np.hypot(X-c, Y-y0), D); C, B, F = rgb(CREME), rgb(ACAJOU), rgb(FER); cote = X > c; an = np.degrees(np.arctan2(y0-Y, X-c))
    for r0, r1, pas, hh, m0 in ((r+6.5, r+cadre, 12, 13, 1), (r, r+6.5, 15, 11, 0)):
        m = (d < r1) & (d >= r0-1); k = np.where(Y < y0, np.floor(an/pas).astype(int), Y//hh); j = np.where(Y < y0, (an % pas) < 58/np.maximum(d, 1), Y % hh == hh-1); t = np.where(cote, 3, 2)+(k % 2 == 0)*cote-(1-m0)*(k % 2 == 1)*(~cote); t = np.where(j, 1, t); a[m, :3] = C[np.clip(t, 0, 4)][m]; e = m & (d < r0+.2); a[e, :3] = C[1]
    a[(d < r+cadre), 3] = 255; e = (d < r+cadre) & (d > r+cadre-1.6) & (cote | (Y < y0)); a[e, :3] = C[4]; a[d < r+1.3, :3] = 0; p = d < r; l = np.floor(D/8).astype(int); t = np.where((D % 8) < 1, 0, np.where((D % 8) > 6.4, 3, 2)); fil_ = ((X*7+(Y//4)*11) % 37 < 2) & (t == 2); t = np.where(fil_, 1, t)-(d > r-5)*1; a[p, :3] = B[np.clip(t, 0, 4)][p]; a[p & (D < 1), :3] = 0
    for y in ((cadre+20, cadre+h-9) if h < 80 and palier > 1 else (cadre+24, cadre+58, cadre+90) if palier == 3 else (cadre+30, cadre+74) if palier == 2 else (cadre+h-9,)):      # les pentures, leurs rivets
        dy = Y-y; m = p & (np.abs(dy) <= 5) & (D > 1); a[m, :3] = 0; m = p & (np.abs(dy) < 5) & (D > 1); a[m, :3] = F[np.where(dy < -2, 4, np.where(dy > 2, 1, np.where(cote, 3, 2)))][m]
        for u in range(8, 40, 9): m = p & (np.hypot(D-u, dy) < 2.6); a[m, :3] = F[0]; m = p & (np.hypot(D-u-.4, dy+.4) < 1.7); a[m, :3] = F[4]
    if palier == 3: m = p & (d > r-4); a[m & (d < r-3), :3] = 0; m = p & (d >= r-3); a[m, :3] = F[np.where(cote, 3, 1)][m]
    if palier == 1:      # une barre de chêne dans ses deux crochets, au lieu de la roue
        yr = round(y0+4); m = (d < r-3) & (np.abs(Y-yr) < 6); a[m, :3] = 0; m = (d < r-4) & (np.abs(Y-yr) < 5); a[m, :3] = F[np.where(Y-yr < -2, 4, np.where(Y-yr > 2, 2, 3))][m]
        for s in (-1, 1): e = np.abs(X-c-s*r*.52); m = (e < 5) & (np.abs(Y-yr) < 8); a[m, :3] = 0; m = (e < 4) & (np.abs(Y-yr) < 7); a[m, :3] = F[np.where((X-c-s*r*.52) > 1, 2, 1)][m]
        return a.astype(np.uint8)
    yr = cadre+(58 if h >= 80 else round(h*.6)); q = np.hypot(X-c, Y-yr); L = (X-c)-(Y-yr); rr = 11 if h < 80 else 15 if palier == 3 else 12      # la roue de la serrure
    a[q < rr+1.2, :3] = 0; m = q < rr; a[m, :3] = F[np.where(L > 7, 4, np.where(L < -9, 1, 2))][m]; m = q < rr-4; a[m, :3] = 0; m = q < rr-5; a[m, :3] = F[np.where(L > 4, 3, 1)][m]; an2 = np.degrees(np.arctan2(Y-yr, X-c)) % 60; m = (np.abs(an2-30)*np.pi/180*q < 2.6) & (q < rr-2) & (q > 3); a[m, :3] = 0; m = (np.abs(an2-30)*np.pi/180*q < 1.4) & (q < rr-2) & (q > 3); a[m, :3] = F[4]
    a[q < 5.4, :3] = 0; m = q < 4.4; a[m, :3] = F[np.where(L > 2, 4, np.where(L < -3, 1, 3))][m]; a[q < 1.4, :3] = 0; return a.astype(np.uint8)
HERBE_ = gam('1c4a1c 2a6a26 3c8a30 58a83c 84c85a')
POULE_D_OR = ('.............kk..', '............krrk.', '...........krrrk.', '.kk........kffkk.', 'kedk......kfeNekk', 'keddk.....kfeeeyk', 'kdeddk...kfeeekk.', '.kdeddkkkfeeeek..', '.kdfeeeffeeeedk..', '.kdeffffeeedddk..', '..kdeddeeeedddk..', '..kddeeddddddk...', '...kddddddddk....', '....kkcdddkk.....', '......kykyk......', '......ky.ky......', '.....kyykyyk.....')
def poule_d_or(im, x, y):
    """la poule d'or, dehors, dans sa cour (provisoire : elle a son propre dessin à venir) ; (x, y) : ses pattes"""
    C = dict(k=N[:3], r=(206, 40, 28), c=OR[1][:3], d=OR[2][:3], e=OR[3][:3], f=OR[4][:3], N=(24, 12, 4), y=(222, 120, 30)); d = im.load()
    for j, l in enumerate(POULE_D_OR):
        for i, q in enumerate(l):
            if q != '.': d[x-8+i, y-len(POULE_D_OR)+1+j] = C[q]+(255,)
    for i in range(-7, 5): p = d[x+i-1, y+1]; d[x+i-1, y+1] = tuple(int(v*.6) for v in p[:3])+(p[3],)
def abreuvoir(x, y, z): return [pave(x-13, x+13, y-9, y, z, z+7, CREME, 'maconne', h=8, l=30, g=(g := groupe()), dt=1), pave(x-10, x+10, y-7, y-2, z+7, z+7.2, gam('123a5c 1c5c8c 2c82b4 58b0d4 b4e4f4'), 'uni', g=groupe(), dt=-1)]
def ombre_propre(im, n=5):
    """l'ombre au sol sans fentes : un trou de quelques pixels entre deux ombres est à l'ombre aussi"""
    a = np.array(im); o = (a[..., 3] > 0) & (a[..., 3] < 255); v = a[..., 3] == 0; al = int(np.median(a[..., 3][o])) if o.any() else 0; pl = o | (a[..., 3] == 255)
    haut = np.zeros_like(o); bas = np.zeros_like(o)
    for i in range(1, n+1): haut |= np.roll(pl, i, 0); bas |= np.roll(o, -i, 0)
    a[v & haut & bas] = (0, 0, 0, al); return Image.fromarray(a)
OEUFS = []      # les gros œufs d'or des tours : (x, y, z, rayon, hauteur)
LAME = ('...k...', '..kGk..', '..kGk..', '.kEGDk.', '.kEGDk.', '.kEGDk.', '.kEGDk.', '.kEGDk.', '.kEGDk.', '.kEGDk.', '.kEGDk.', '.kEGDk.', '.kEGDk.', '.kEGDk.', 'kkkkkkk', 'koPOPok', 'kkkkkkk', '..kwk..', '..kwk..', '..kPk..', '...k...')      # une épée, la pointe en haut
FER_LANCE = ('...k...', '..kGk..', '.kEGDk.', '.kEGDk.', 'kEEGDDk', 'kEEGDDk', 'kEEGDDk', '.kEGDk.', '..kGk..', '..kCk..', '.kOPOk.', '.kkkkk.')
def lettres_(d, x, y, G, T, dy=1):
    for j, l in enumerate(G if dy > 0 else G[::-1]):
        for i, q in enumerate(l):
            if q != '.': d[x-len(l)//2+i, y+j] = T[q]+(255,)
def ratelier_mural(im, c, yb, H, ecu=True):
    """les armes du roi, contre le mur du fond : trois écus verts, quatre lances et cinq épées droites dans leurs barres de chêne, deux tonneaux d'épées devant ; yb : le pied du mur du fond"""
    T = dict(k=N[:3], C=FER[1][:3], D=FER[2][:3], E=FER[3][:3], G=FER[4][:3], o=OR[1][:3], O=OR[2][:3], P=OR[4][:3], w=ACAJOU[2][:3]); d = im.load(); c, yb = round(c), round(yb); B = [q[:3]+(255,) for q in CHENE]
    def barre(x0, x1, y):
        for x in range(x0, x1+1):
            for j, k in enumerate((None, 4, 3, 2, None)): d[x, y+j] = N if k is None or x in (x0, x1) else B[k]
    for u in (-41, -28, 28, 41):      # les lances, de chaque côté
        e = 8 if abs(u) > 35 else 5; h = 37 if abs(u) > 35 else 46
        for y in range(yb+e-h, yb+2+e):
            for i, k in enumerate((None, 2, 4, None)): d[c+u-2+i, y] = N if k is None else B[k]
        lettres_(d, c+u, yb+e-h-9, FER_LANCE, T)
    for x0, x1 in ((-47, -21), (21, 47)): barre(c+x0, c+x1, yb-22); barre(c+x0, c+x1, yb-2)
    a = armes_(13); ecu and im.alpha_composite(Image.fromarray(a), (c-a.shape[1]//2, yb-55)); barre(c-19, c+19, yb-17)      # ecu=False : sous une voûte basse, elle le couperait
    for u in (-14, -5, 4, 13): lettres_(d, c+u, yb-25, LAME, T, -1)      # les épées, pendues par la garde
    import meubles as ME
    for q in (-1, 1):      # les tonneaux, pleins d'épées, la garde en haut
        x, y = c+q*36, H-9; i, ox, oy = rends(ME.tonneau(0, 0, r=11, h=21), 50, 60, bas=14); im.alpha_composite(i, (x-ox, y-oy))
        for u, v in ((-6, 2), (6, 2), (0, 5)): lettres_(d, x+u, y-46+v, [l for l in LAME[::-1]][:15], T, 1)
def armes_(r=20):
    """l'écu rond du royaume, seul : son bord de fer, sa bosse, une croix d'or"""
    n = 2*r+3; Y, X = np.mgrid[:n, :n]; c = r+1; q = np.hypot(X-c, Y-c); L = (X-c)-(Y-c); V = rgb(PAYS_V); F = rgb(FER); a = np.zeros((n, n, 4), np.uint8); a[q < r+1] = (0, 0, 0, 255); m = q < r; a[m, :3] = F[np.where(L > r*.6, 4, np.where(L < -r*.8, 1, 3))][m]; a[(q < r-3), :3] = 0; m = q < r-4; a[m, :3] = V[np.where(L > r*.55, 3, np.where(L < -r*.5, 1, 2))][m]; z = m & ((np.abs(X-c) < 2) | (np.abs(Y-c) < 2)); a[z, :3] = rgb(OR)[np.where(L > 0, 3, 2)][z]; z = m & ((np.abs(np.abs(X-c)-2) < .6) | (np.abs(np.abs(Y-c)-2) < .6)) & (np.minimum(np.abs(X-c), np.abs(Y-c)) > 1.5); a[z, :3] = V[0]; a[q < 6, :3] = 0; m = q < 5; a[m, :3] = F[np.where(L > 2, 4, np.where(L < -3, 1, 3))][m]; return a
PAYS_V = gam('06301c 0c5230 16764a 2ca068 5cc890')
@functools.lru_cache(None)
def alcove(w=116, h=104, cadre=13, quoi='armes'):
    """une alcôve géante, creusée en rond dans le mur : son sol de dalles qui s'enfonce, son mur courbe, sa voûte à côtes ; dedans, les armes du roi, ou le guichet de la paie"""
    import cour_du_roi as CR, meubles as ME
    W, H = w+2*cadre, h+cadre; a = np.zeros((H, W, 4), int); Y, X = np.mgrid[:H, :W]; c = (W-1)/2; r = w/2; k = .8; y0 = cadre+r*k; D = np.abs(X-c); d = np.where(Y < y0, np.hypot(X-c, (Y-y0)/k), D); C, B, F = rgb(CREME), rgb(SOMBRE), rgb(FER); cote = X > c; an = np.degrees(np.arctan2((y0-Y)/k, X-c))
    for r0, r1, pas, hh, m0 in ((r+6.5, r+cadre, 9, 13, 1), (r, r+6.5, 11, 11, 0)):
        m = (d < r1) & (d >= r0-1); q = np.where(Y < y0, np.floor(an/pas).astype(int), Y//hh); j = np.where(Y < y0, (an % pas) < 58/np.maximum(d, 1), Y % hh == hh-1); t = np.where(cote, 3, 2)+(q % 2 == 0)*cote-(1-m0)*(q % 2 == 1)*(~cote); t = np.where(j, 1, t); a[m, :3] = C[np.clip(t, 0, 4)][m]; e = m & (d < r0+.2); a[e, :3] = C[1]
    a[d < r+cadre, 3] = 255; e = (d < r+cadre) & (d > r+cadre-1.6) & (cote | (Y < y0)); a[e, :3] = C[4]; a[d < r+1.3, :3] = 0; p = d < r
    x = np.clip((X-c)/r, -1, 1); fond = 18+.62*r*np.sqrt(1-x*x); z = H-fond-Y; u = np.arcsin(x)*r; dd, jj = maconnerie(u+400, z+100, 7, 8, 17); lum = np.where(x < -.5, 2, np.where(x < .35, 2, np.where(x < .7, 1, 0))); t = np.where(jj, 0, lum+np.minimum(dd, 0)+(x < -.2)); M_ = B[np.clip(t, 0, 4)]
    zc = h-52; co = (z > zc) & (z < zc+6); M_ = np.where(co[..., None], C[np.clip(np.where(np.floor(u/11).astype(int) % 2 == 0, 2, 1)+(z > zc+4.4)-(x > .5), 0, 4)], M_); M_ = np.where(((np.abs(z-zc) < .6) | (np.abs(z-zc-6) < .6))[..., None], 0, M_)
    v = z >= zc+6; nb = np.floor((np.degrees(np.arcsin(x))+90)/15); f_ = ((np.degrees(np.arcsin(x))+90) % 15)/15; M_ = np.where(v[..., None], C[np.clip(np.where(f_ < .16, 0, np.where(f_ > .7, 2, 1))-(x > .4), 0, 4)], M_)
    s = z < 0; dq, jq = maconnerie(X+300, Y+100, 9, 10, 21); so = C[np.clip(np.where(jq, 0, 2+np.minimum(dq, 0)-(x > .45)-(Y < H-fond+4)), 0, 4)]; M_ = np.where(s[..., None], so, M_); M_ = np.where((np.abs(z) < .6)[..., None], 0, M_); a[p, :3] = M_[p]
    im = Image.fromarray(a.astype(np.uint8)); dans = Image.new('RGBA', im.size); q = lambda i, cx, y: dans.alpha_composite(i, (round(cx-i.width/2), round(y-i.height))) if i.height <= y else dans.alpha_composite(i, (round(cx-i.width/2), 0), (0, round(i.height-y)))
    ombre_ = ImageDraw.Draw(dans)
    pose_ = lambda T, cx, y: dans.alpha_composite(T[0], (max(0, round(cx-T[1])), max(0, round(y-T[2]))), (max(0, round(T[1]-cx)), max(0, round(T[2]-y))))
    lueur = [(c, H-fond.max()-34)]
    if quoi == 'armes':
        ratelier_mural(dans, c, H-fond.max(), H, h > 100)
    else:
        L = ME.coffre(-33, -20)+ME.coffre(33, -20, 1)+ME.coffre(0, -32); T = rends(L, 160, 120, bas=20); pose_(T, c, H-14); pose_(rends(ME.comptoir(-35, 35, 0), 160, 90, bas=20), c, H-6)
    A = np.array(dans); A[~p] = 0; im.alpha_composite(Image.fromarray(A)); a = np.array(im)
    return a.astype(np.uint8)
GROS = {2: dict(L=170, z=92, D=176, r=26, H=(136,), porte=(58, 74, 10), arche=(62, 40)), 3: dict(L=226, z=168, D=232, r=34, H=(224, 272), porte=(82, 112, 14), arche=(92, 62), aile=(440, 152, 44, 158))}
def aile(q, a, b, z, y, D):
    """une aile : son pied évasé, son mur de brique, son parapet sur corbeaux, un haut toit vert et ses niches ; q : de quel côté"""
    x0, x1 = sorted((q*a, q*b)); f = .1; n = int((x1-x0)/17); L = [taille([(0, 1, f, y+f*z), (0, -1, 0, D-y), (1, 0, 0, x1), (-1, 0, 0, -x0), (0, 0, 1, z-8), (0, 0, -1, 0)], SOMBRE, 'maconne', groupe(), dt=1, h=8, l=23, x0=x0, graine=8), taille([(0, 1, .5, y+f*z+12), (0, -1, 0, D-y), (1, 0, 0, x1), (-1, 0, 0, -x0), (0, 0, 1, 20), (0, 0, -1, 0)], CREME, 'maconne', groupe(), dt=0, h=10, l=29, x0=x0, graine=9)]
    L += [pave(x0+4+i*17, x0+13+i*17, y, y+9, z-20, z-8, CREME, 'uni', g=groupe(), dt=1) for i in range(n+1) if x0+13+i*17 < x1]+[pave(x0, x1, y+1, y+1.6, z-20, z-8, NOIR, 'uni', g=groupe(), dt=-1), pave(x0-1, x1+1, y-D-2, y+10, z-8, z, CREME, 'maconne', h=9, l=29, g=groupe(), dt=1)]+[pave(x0+4+i*19, x0+16+i*19, y+3, y+10, z, z+13, CREME, 'uni', g=groupe(), dt=1) for i in range(n) if x0+16+i*19 < x1]
    m = (x0+x1)/2; w = 62; L += [mur(m-w, m+w, y-D+16, y-22, z, z+20)]+vert(m-w, m+w, D-38, z+20, y-22, 1.08)
    for u in (-30, 30): L += nichoir(m+u, y-44, z+20+22*1.08, 11, 22)
    return L
@functools.lru_cache(None)
def grand_ecu(r=25, l=50):
    """l'emblème de l'armurerie : un écu vert cerclé de fer, grand comme un homme, sur deux épées géantes croisées"""
    n = 2*l+9; Y, X = np.mgrid[:n, :n]; c = n//2; a = np.zeros((n, n, 4), np.uint8); F, O, W = rgb(FER), rgb(OR), rgb(ACAJOU); s2 = 2**.5
    def mets_(m, T, t): a[m, :3] = T[np.clip(t, 0, 4)][m]; a[m, 3] = 255
    for s in (-1, 1):
        u = ((X-c)*s-(Y-c))/s2; v = ((X-c)*s+(Y-c))/s2*s; L = lambda e: (u > -13-e) & (np.abs(v) < np.minimum(5.6+e, (l*1.28+e-u)*.55)); G = lambda e: (np.abs(u+15) < 3+e) & (np.abs(v) < 14+e); M_ = lambda e: (u < -16) & (u > -33-e) & (np.abs(v) < 2.6+e); P = lambda e: np.hypot(u+36, v) < 5+e; b = L(1.2) | G(1.2) | M_(1.2) | P(1.2); a[b] = (0, 0, 0, 255)
        mets_(M_(0), W, np.where(np.floor(u/3) % 2 == 0, 3, 1)); mets_(L(0), F, np.where(np.abs(v) < .8, 1, np.where(v > 0, 4, 2))); mets_(G(0), O, np.where(v > 5, 4, np.where(v < -6, 1, 2))); mets_(P(0), O, np.where(v-u+36 < 0, 2, 3))
    q = np.hypot(X-c, Y-c); k = (X-c)-(Y-c); V = rgb(PAYS_V); a[q < r+1.4] = (0, 0, 0, 255); mets_(q < r, F, np.where(k > r*.7, 4, np.where(k < -r*.8, 1, 3))); a[q < r-4.4, :3] = 0; mets_(q < r-5.4, V, np.where(k > r*.75, 4, np.where(k > r*.1, 3, np.where(k < -r*.6, 1, 2)))); z = (q < r-5.4) & ((np.abs(X-c) < 3.4) | (np.abs(Y-c) < 3.4)); a[z, :3] = V[0]; mets_(z & ((np.abs(X-c) < 2.4) | (np.abs(Y-c) < 2.4)), O, np.where(k > 0, 3, 2)); a[q < 8.4, :3] = 0; mets_(q < 7.2, F, np.where(k > 4, 4, np.where(k < -5, 1, 3))); an = np.degrees(np.arctan2(Y-c, X-c)) % 45
    m = np.hypot((an-22.5)*np.pi/180*q, q-r+2.2) < 1.5; a[m, :3] = F[4]; return a
def pont_(x0, x1, y, D, z, n=2):
    """un pont de pierre sur ses arches : on passe dessous ; ses claveaux clairs, ses piles, son tablier"""
    L = []; p = 13; la = (x1-x0-p*(n+1))/n; g, q = groupe(), groupe(); r = la/2; k = min(1.05, (z-16)/r-.35); zi = z-15-r*k
    for i in range(n+1): a = x0+i*(la+p); L += [taille([(0, 1, 0, y), (0, -1, 0, D-y), (1, 0, 0, a+p), (-1, 0, 0, -a), (0, 0, 1, z), (0, 0, -1, 0)], SOMBRE, 'maconne', g, dt=1, h=8, l=19, x0=x0), pave(a-2, a+p+2, y-D-1, y+2.4, 0, 13, CREME, 'maconne', h=13, l=25, g=groupe(), dt=0), pave(a-2, a+p+2, y-D-1, y+2.4, zi-5, zi, CREME, 'uni', g=groupe(), dt=1)]
    for i in range(n):
        a = x0+p+i*(la+p); c = a+r; pas = 1.5
        for u in np.arange(a, a+la, pas):
            e = u+pas/2-c; zz = zi+k*math.sqrt(max(0, r*r-e*e)); ze = zi+k*math.sqrt(max(0, (r+7)**2-e*e)); an = math.degrees(math.atan2(math.sqrt(max(0, r*r-e*e)), e)); L += [taille([(0, 1, 0, y), (0, -1, 0, D-y), (1, 0, 0, min(u+pas, a+la)+.01), (-1, 0, 0, -u), (0, 0, 1, z), (0, 0, -1, -zz)], SOMBRE, 'maconne', g, dt=1, h=8, l=19, x0=x0), pave(u, min(u+pas, a+la)+.01, y-1, y+2, zz, min(z-6, ze), CREME, 'uni', g=q, dt=1 if int(an//13) % 2 else 0)]
    return L+[pave(x0-1, x1+1, y-D-3, y+4, z-6, z, CREME, 'maconne', h=7, l=25, g=groupe(), dt=1)]
def galerie_(x0, x1, y, D, z, h=34, vu=None):
    """la galerie couverte qui court sur le pont : des pans de bois, des fenêtres allumées, le toit vert du roi ; vu : ce qu'on en voit, entre ses deux voisins (les fenêtres s'y partagent, aucune n'est coupée)"""
    L = [pave(x0, x1, y-D, y, z, z+h, CREPI, 'uni', g=groupe(), dt=1)]; u0, u1 = vu or (x0, x1); n = round((u1-u0)/30); pas = (u1-u0)/n; g = groupe()
    L += [pave(x0, x1, y, y+2, z, z+4, FONCE, 'bois', g=g, dt=1), pave(x0, x1, y, y+2, z+h-5, z+h, FONCE, 'bois', g=g, dt=1)]+[pave(u0+i*pas-2.5, u0+i*pas+2.5, y, y+2.6, z, z+h, FONCE, 'bois', axe='z', g=groupe(), dt=1) for i in range(n+1)]
    for i in range(n): L += pose_tampon(fenetre_bois(), u0+(i+.5)*pas, z+8, y, 2)
    return L+vert(x0-4, x1+4, D, z+h, y, .9)
@functools.lru_cache(None)
def fenetre_bois(w=13, h=17):
    """une petite fenêtre allumée dans son cadre de bois"""
    W, H = w+4, h+4; a = np.zeros((H, W, 4), np.uint8); a[..., 3] = 255; Y, X = np.mgrid[:H, :W]; F_ = rgb(FONCE); a[..., :3] = F_[3]; a[1:, :1, :3] = F_[1]; a[-1, :, :3] = F_[1]; a[1:-1, 1:-1, :3] = 0; G = rgb(gam('b8520c e88a1c ffc04c ffe690 fffad8')); m = (X > 1) & (X < W-2) & (Y > 1) & (Y < H-2); q = np.hypot((X-W/2+.5)/(w*.55), (Y-H*.6)/(h*.6)); a[m, :3] = G[np.clip(4-np.floor(q*3.4).astype(int), 0, 4)][m]; b = m & ((X == W//2) | (Y == H//2)); a[b, :3] = F_[0]; return a
def armurerie(x, y, q=-1):
    """l'armurerie du roi : une énorme tour ronde, son porche où les armes attendent, l'écu et les épées géantes, une couronne de créneaux et un haut toit vert ; (x, y) : son milieu"""
    R, h, k = 84, 218, .62; c = dict(k_=k); L = [tour(x, y, 0, 30, ((0, R+2), (30, R+2)), CREME, 'briques', h=15, l=23, r=R+3, g=groupe(), dt=0, **c), tour(x, y, 30, h, ((30, R), (h, R)), SOMBRE, 'briques', h=8, l=21, r=R, g=groupe(), dt=1, **c)]
    L += [tour(x, y, h-30, h-12, ((h-30, R+.5), (h-12, R+11)), CREME, 'briques', h=18, l=11, r=R, g=groupe(), dt=0, **c), tour(x, y, h-12, h, ((h-12, R+11), (h, R+11)), CREME, 'briques', h=13, l=21, r=R+8, g=groupe(), dt=1, **c)]; n = 24
    for i in range(n): t = math.radians(i*360/n+7.5); u, v = x+(R+7)*math.cos(t), y+k*(R+7)*math.sin(t); L += [pave(u-6.4, u+6.4, v-3.4, v+3.4, h, h+14, CREME, 'uni', g=groupe(), dt=1)]
    r2 = 60; L += [tour(x, y, h, h+44, ((h, r2), (h+44, r2)), CREPI, 'uni', g=groupe(), dt=0, **c)]+cone(x, y, r2, h+44, 124)
    yp = y+k*R+16; w = 80; hp = 136; L += [mur(x-w, x+w, y, yp, 0, hp), pave(x-w-3, x+w+3, y, yp+3, 0, 12, CREME, 'maconne', h=12, l=27, g=groupe(), dt=0)]+[pave(x+s*w-6, x+s*w+6, yp-8, yp+5, 0, hp, CREME, 'maconne', h=11, l=30, g=groupe(), dt=1) for s in (-1, 1)]
    L += [pave(x-w-8, x+w+8, y, yp+8, hp, hp+8, CREME, 'maconne', h=9, l=25, g=groupe(), dt=1)]+[pave(x-w-4+i*(2*w-4)/7, x-w+8+i*(2*w-4)/7, yp+1, yp+8, hp+8, hp+20, CREME, 'uni', g=groupe(), dt=1) for i in range(8)]+pose_tampon(alcove(112, 108, 13, 'armes'), x, 0, yp, 6)
    def peint(im, ox, oy):
        colombage(im, ox, oy, x, y, r2, h+4, h+44)
        for t in (-34, 0, 34): sur_rond(im, ox, oy, x+r2*math.sin(math.radians(t)), y, r2*math.cos(math.radians(t)), h+15, Image.fromarray(fenetre_bois(13, 17)))
        e = Image.fromarray(grand_ecu()); im.alpha_composite(e, (round(ox+x-e.width/2), round(oy+y+k*R-(hp+44)-e.height/2)))
    return L, peint
# ─── les paliers 1 et 2 : le même trésor, en rondins, puis en pierre et en pans de bois ───
def tronc(x, y, z0, z1, r=6.5, m=CHENE, pointe=9, **k):
    """un tronc debout, écorcé, taillé en pointe"""
    return tour(x, y, z0, z1, ((z0, r), (z1-pointe, r), (z1-.4, 1.2)) if pointe else ((z0, r), (z1, r)), m, 'bois', g=groupe(), k_=.8, axe='z', x0=x-r, dt=k.pop('dt', 1), **k)
def palis(a, b, y, z0, z1, r=6.5, m=CHENE, liens=(.3, .72), trous=()):
    """une rangée de troncs debout, ses lisses attachées ; trous : (de, à) où il n'y en a pas"""
    n = round((b-a)/(2*r)); p = (b-a)/n; rd = random.Random(int(a*7+z1)); L = []; X = [a+(i+.5)*p for i in range(n)]; ok = [x for x in X if not any(u-r < x < v+r for u, v in trous)]
    for x in ok: L.append(tronc(x, y, z0, z1+rd.choice((-3, 0, 0, 2)), r, m, dt=rd.choice((0, 1, 1, 1))))
    bords = sorted([(a, a)]+[tuple(t) for t in trous]+[(b, b)]); L += [rondin(u1+2, v0-2, y+r*.8+1.5, z0+(z1-z0)*q, 3, FONCE, 'bois', g=groupe(), dt=1) for (u0, u1), (v0, v1) in zip(bords, bords[1:]) for q in liens]
    return L
def tour_rondins(x, y, r, h, m=CHENE, k=.62, tete=True):
    """une tour de gros troncs dressés en rond, cerclée de cordes ; dedans, un œuf sculpté dans le bois"""
    n = 15; L = [tour(x, y, 0, h, ((0, r-3), (h, r-3)), FONCE, 'uni', g=groupe(), k_=k)]
    for i in range(n): t = math.radians(i*360/n+6); L.append(tronc(x+(r-2)*math.cos(t), y+k*(r-2)*math.sin(t), 0, h+(10 if tete else 0), 6.4, dt=1 if i % 3 else 0))
    L += [tour(x, y, z, z+5, ((z, r+5.6), (z+5, r+5.6)), CORDE_, 'osier', g=groupe(), k_=k*1.18, dt=1) for z in ((h*.36, h*.72) if tete else (h*.5,))]
    return L+([oeuf(x, y, h-2, r*.95, r*2.35, BLOND)] if tete else [])
CORDE_ = gam('3a2410 6e4c26 a47c44 cca868 ead09a'); BLOND = gam('5c3414 8c5828 bc8444 dcac68 f2d49c')
def etage_bois(x0, x1, y, D, z, h, pas=26, croix=True, fen=(1, 3), saillie=5, libre=None):
    """un étage en pans de bois qui avance sur la pierre : ses consoles, ses poteaux, ses croix, ses fenêtres allumées (fen : lesquelles des cases)"""
    y1 = y+saillie; n = max(2, round((x1-x0)/pas)); p = (x1-x0)/n; g = groupe(); L = [pave(x0, x1, y-D, y1, z, z+h, CREPI, 'uni', g=groupe(), dt=1)]+[pave(x0-1, x1+1, y1, y1+2.4, w, w+5, FONCE, 'bois', g=g, dt=1) for w in (z, z+h-5)]
    L += [pave(x0+i*p-2.8, x0+i*p+2.8, y1, y1+2.8, z, z+h, FONCE, 'bois', axe='z', g=groupe(), dt=1) for i in range(n+1)]+[taille([(0, 1, .9, y1+.9*z), (0, -1, 0, -y+2), (1, 0, 0, x0+i*p+3), (-1, 0, 0, -x0-i*p+3), (0, 0, 1, z), (0, 0, -1, -z+12)], FONCE, 'bois', groupe(), axe=(0, 0, 1), dt=1) for i in range(n+1) if not libre or not libre[0] < x0+i*p < libre[1]]
    for i in range(n):
        a = x0+(i+.5)*p
        if i in fen: L += pose_tampon(fenetre_bois(), a, z+(h-21)/2, y1, 2)
        elif croix: L += pose_tampon(croisillon(round(p-6), round(h-10)), a, z+5, y1, 1.6)
    return L
@functools.lru_cache(None)
def croisillon(w, h):
    """une croix de poutres sur l'enduit"""
    Y, X = np.mgrid[:h, :w]; a = np.zeros((h, w, 4), np.uint8); a[..., 3] = 255; C, F_ = rgb(CREPI), rgb(FONCE); a[..., :3] = C[3]; a[:2, :, :3] = C[2]; a[:, :1, :3] = C[2]
    for s in (1, -1): u = ((X-(w-1)/2)*s*h/w-(Y-(h-1)/2))/math.hypot(h/w, 1); m = np.abs(u) < 3.4; a[m, :3] = 0; m = np.abs(u) < 2.4; a[m, :3] = np.where((u*s > .6)[..., None], F_[3], F_[2])[m]
    return a
def fleche(x0, x1, y0, y1, z, p=2., e=8):
    """un haut toit pointu à quatre pans, son débord, son épi ; et ses arêtes, à peindre après"""
    xm, ym = (x0+x1)/2, (y0+y1)/2; a, b = (x1-x0)/2+e, (y1-y0)/2+e; H = p*a; zt = z+H; q = H/b; P_ = [(p, 0, 1, z+p*(xm+a)), (-p, 0, 1, z-p*(xm-a)), (0, q, 1, z+q*(ym+b)), (0, -q, 1, z-q*(ym-b))]
    L = [pave(xm-a, xm+a, ym-b, ym+b, z-5, z, FONCE, 'bois', g=groupe(), dt=1), taille([*P_, (0, 0, -1, -z)], TUILE, 'ecaille', groupe(), v0=z-ym-b), tour(xm, ym, zt-7, zt+18, ((zt-7, 4.4), (zt-2, 5), (zt+3, 2), (zt+18, .5)), FER, 'uni', g=groupe(), k_=.8, dt=1)]
    def aretes(im, ox, oy):
        d = ImageDraw.Draw(im)
        for s in (-1, 1):
            A, B_ = (round(ox+xm+s*(a-2)), round(oy+ym+b-z-2)), (round(ox+xm), round(oy+ym-zt+5))
            for w, c, u in ((6, N, 0), (4, TUILE[1], 0), (3, TUILE[3 if s > 0 else 2], 0), (1, TUILE[4], 1 if s > 0 else 0)): d.line((A[0]+u, A[1], B_[0]+u, B_[1]), fill=tuple(c), width=w)
    return L, aretes
@functools.lru_cache(None)
def remise(w=100, h=74, cadre=8, quoi='armes'):
    """la salle ouverte du palier de bois : deux gros poteaux, une poutre, ses liens en biais ; dedans, le mur de planches, le plancher, et les armes ou le guichet de la paie"""
    import meubles as ME
    W, H = w+2*cadre, h+cadre; Y, X = np.mgrid[:H, :W]; c = (W-1)/2; a = np.zeros((H, W, 4), np.uint8); a[..., 3] = 255; F_, C, S_ = rgb(FONCE), rgb(CHENE), rgb(SOL); f1, _ = VO.bois(Y*1., X*1.+.01, 3); f2, _ = VO.bois(X*1., Y*1.+.01, 5)
    D = np.abs(X-c); r = w/2; p = (D < r) & (Y >= cadre); fond = 26; z = H-fond-Y; f3, j3 = VO.bois(z+60., X*1.+.01, 4, 8); t = np.where(j3, 0, 2+np.minimum(f3, 0)-(X < c-r*.7)*1-(z > h-fond-14)*1); M_ = C[np.clip(t, 0, 4)]
    f4, j4 = VO.bois(X*1., Y*1.+.01, 6, 7, 46); so = S_[np.clip(np.where(j4, 0, 2+np.minimum(f4, 0)-(Y < H-fond+4)), 0, 4)]; M_ = np.where((z < 0)[..., None], so, M_); M_ = np.where((np.abs(z) < .6)[..., None], 0, M_)
    for zc in (h-fond-20,): m = np.abs(z-zc) < 3; M_ = np.where(m[..., None], F_[np.where(z-zc > 1, 4, 3)], M_); M_ = np.where((np.abs(np.abs(z-zc)-3) < .5)[..., None], 0, M_)
    a[..., :3] = np.where((Y < cadre)[..., None], F_[np.clip(3+f2+(Y == 1), 0, 4)], F_[np.clip(3+f1+(X > c)*(D > r+cadre-2), 0, 4)]); a[p, :3] = M_[p]; e = (np.abs(D-r) < .8) & (Y >= cadre) | (np.abs(Y-cadre) < .6) & (D < r); a[e, :3] = 0
    im = Image.fromarray(a); dans = Image.new('RGBA', im.size); pose_ = lambda T, cx, y: dans.alpha_composite(T[0], (max(0, round(cx-T[1])), max(0, round(y-T[2]))), (max(0, round(T[1]-cx)), max(0, round(T[2]-y))))
    if quoi == 'armes': ratelier_mural(dans, c, H-fond, H)
    else: L = ME.coffre(-26, -20)+ME.coffre(24, -20, 1); pose_(rends(L, 160, 120, bas=20), c, H-10); pose_(rends(ME.comptoir(-33, 33, 0), 160, 90, bas=20), c, H-4)
    A = np.array(dans); A[~p] = 0; im.alpha_composite(Image.fromarray(A)); a = np.array(im)
    for s in (-1, 1): u = r-D; q = np.where(s < 0, X < c, X > c); v = (u+(Y-cadre)-17)/2**.5; m = q & p & (np.abs(v) < 3.6); a[m, :3] = 0; m = q & p & (np.abs(v) < 2.6); a[m, :3] = np.where((v < -.6)[..., None], F_[4 if s > 0 else 3], F_[2 if s < 0 else 3])[m]
    return a
def bois_portail(a):
    """le portail en bois : le cadre et les ferrures y passent"""
    a = np.array(boise(a)); T = {tuple(q[:3]): tuple(w[:3]) for q, w in zip(FER, gam('1e130c 382214 54351f 7c5434 a87c4c'))}; k = a[..., :3].reshape(-1, 3); u, inv = np.unique(k, axis=0, return_inverse=True); a[..., :3] = np.array([T.get(tuple(int(x) for x in q), tuple(q)) for q in u], np.uint8)[inv].reshape(a.shape[:2]+(3,)); return a
def brins(im, ox, oy, x0, x1, y0, y1, z, n):
    d = im.load(); v0 = {HERBE_[i][:3] for i in range(5)}; rr = random.Random(5)
    for _ in range(n):
        x, y = rr.randint(round(x0)+3, round(x1)-7), rr.randint(round(y0)+4, round(y1)-3); c = HERBE_[rr.choice((1, 4, 4))]; Q = [(ox+x+i, round(oy+y-z-3)-j) for i, j in ((0, 0), (1, 1), (2, 0), (3, 1), (3, 0))]
        if all(d[q][:3] in v0 for q in Q): [d.__setitem__(q, c) for q in Q]
@functools.lru_cache(None)
def tresor(palier=3, poule=True):
    """le trésor (`tresor.py`), aux paliers 1, 2 et 3"""
    import tresor as TR; return getattr(TR, f'tresor{palier}')(poule)
FAIRE = dict(tresor=tresor)
BATIS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'art', 'batiments')
def garde(nom, palier, r, sortie=None):
    """ranger une grande maison (`art/batiments/`) : son image et, dans le fichier, où est son (0, 0)"""
    from PIL import PngImagePlugin as PN
    im, ox, oy = r; b = im.getbbox(); im = im.crop(b); q = PN.PngInfo(); q.add_text('pied', f'{round(ox-b[0])},{round(oy-b[1])}'); im.save(sortie or os.path.join(BATIS, f'{nom}-plaines-{palier}.png'), pnginfo=q); print(nom, palier, im.size, 'axe', round(ox-b[0]), 'pied', round(oy-b[1]))
@functools.lru_cache(None)
def prete(nom, palier=3):
    """la même, déjà dessinée : la relire est mille fois plus vite que la refaire (`cour_du_roi.PIECES`)"""
    im = Image.open(os.path.join(BATIS, f'{nom}-plaines-{palier}.png')); im.load(); x, y = map(int, im.text['pied'].split(',')); return im.convert('RGBA'), x, y
if __name__ == '__main__': garde('tresor', int(sys.argv[1]), tresor(int(sys.argv[1])), *sys.argv[2:3])      # python3 maisons_du_roi.py <palier> : le trésor, rangé
