"""Les bâtiments vus du dehors : la façade, le toit au-dessus. Une seule boîte à outils : `murs`, `toit` (faîte en travers), `pignon` (faîte vers nous), `porte`, `fenetre`, `cheminee`, `enseigne`, `auvent`.
Le royaume se lit au toit et aux murs : plaines, pans de bois et quatre toits selon l'usage (`couvertures.py`) ; montagnes, lauze et pierre ; port (à terre), bois goudronné et bardages. Le stade se lit à la matière, comme dedans : bois, puis pierre et bois, puis pierre, bois et fer ; et la façade s'allonge.
Repère : le pied de la façade est en y = 0, le bâtiment s'étend derrière (y < 0) ; un homme fait 28 px, une porte 31. `rends` donne l'image, son ombre au sol, et où est ce pied. python3 facades.py <png> <nom:stade:pays> … ; sans rien : les planches de art/."""
import sys; sys.dont_write_bytecode = True
import functools, math, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from salle import *
from volumes import *
import meubles as M, copies_mur as CM, couvertures as CV
from meubles import groupe, grille, ACAJOU, FORGE, LAITON, CORDE, BRIQUE
CHAUME = gam('5c4222 8c6a30 bc9444 dcb860 f2dc94'); BARDEAUX = gam('16181e 272c36 3a424e 525c6a 74808e'); LAUZE = gam('2e3038 484c58 666c7a 8a909e b2b8c2'); PLANCHE = gam('3c3a3c 5c5a5a 807e7a a4a298 c8c6b8'); TAILLE = gam('3c3a40 5a5860 7e7c84 a4a2a6 cac8c8'); VITRE = gam('16203a 24365c 38588c 6c94c4 c0dcf0')
PAYS = {'plaines': dict(CV.TERRE, tissu=VERT, accent=OR, usages=CV.USAGES), 'montagnes': dict(toit=LAUZE, t='lauze', tissu=ROUGE, accent=BLEU, b=3, faite='tuile'), 'port': dict(toit=BARDEAUX, t='bardeaux', tissu=VIOLET, accent=CYAN, b=3, faite='poutre'), 'hors': dict(CV.CHENE_, tissu=gam('24180e 40291a 5e3f26 7e5836 a0764a'), accent=OR)}
USAGE = ['maison']      # à quoi sert le bâtiment qu'on dessine : aux plaines, c'est son toit
def usage(u):
    def deco(f):
        @functools.wraps(f)
        def g(*a, **k):
            USAGE.append(u)
            try: return f(*a, **k)
            finally: USAGE.pop()
        return g
    return deco
def couvert(pays): return {**PAYS[pays], **PAYS[pays].get('usages', {}).get(USAGE[-1], {})}
from briques import cinq      # la brique et la pierre claire de la muraille du royaume
# ─── les murs ───
def murs(x0, x1, h, D, pays, stade, y=0, z=0, coin=True, socle=9, sauf=(), poteaux=None, bas=37):
    """les murs d'un étage ; y : l'avancée de la façade ; z : le plancher ; sauf : les portes (milieu, demi-largeur), où ne passe aucun poteau ; poteaux : les poteaux du milieu, quand les fenêtres commandent (sinon, un par travée) ; bas : le haut de la maçonnerie, sous un étage de torchis"""
    g = groupe(); L = []; W = x1-x0
    if stade == 1 and pays == 'port': L.append(pave(x0, x1, y-D, y, z, z+h, PLANCHE, 'bois', lame=5, long=46, g=g, dt=1, graine=7))
    elif stade == 1 and pays == 'montagnes':
        n = round((h-16)/7); L.append(pave(x0, x1, y-D, y, z, z+16, PIERRE, 'maconne', h=8, l=15, g=g, dt=1, graine=5)); L += [rondin(x0-3, x1+3, y-3, z+16+7*k+3.5, 3.9, CHENE, 'bois', g=groupe(), graine=k*3+1, lame=9, dt=0) for k in range(n)]+[pave(x0, x1, y-D, y-3, z+16, z+h, FONCE, g=g)]
        L += [buche(a, z+16+7*k+3.5, 3.4, y-6, y+1.4, CHENE, g=groupe()) for k in range(n) for a in (x0+3, x1-3)]
        if z == 0: q = groupe(); L += [pave(a, a+12, y-8, y+2, 8*k, 8*k+8, PIERRE, 'uni', g=groupe(), dt=1+(k == 1)) for k in (0, 1) for a in (x0-4.4, x1-7.6)]      # deux grosses pierres d'angle portent le croisement des rondins : rien ne flotte (R, 28/12)
        return L
    elif stade == 1: L.append(pave(x0, x1, y-D, y, z, z+h, CREPI, 'crepi', g=g, dt=1, graine=7))
    elif stade == 3 and pays in ('plaines', 'hors'):      # la matière de la muraille en bas, le torchis et les pans de bois au-dessus, le fer en bandeau (R, 28/12 : la grande pierre de taille grise ne lui plaît pas)
        b = 0 if z else bas if h > 60 else 13; L.append(pave(x0, x1, y-D, y, z+b, z+h, CREPI, 'crepi', g=g, dt=1, graine=7)); q = groupe()
        SOMBRE, VERTE = cinq(pays)
        if b: L += [pave(x0-1, x1+1, y-D, y+1.4, 0, b, SOMBRE, 'maconne', h=7, l=19, g=groupe(), dt=1, graine=4+int(x0) % 5), pave(x0-2.4, x1+2.4, y-D, y+3, b, b+3, VERTE, 'uni', g=groupe(), dt=1)]+[pave(*((x0-2, x0+(10, 6)[k % 2]) if s else (x1-(10, 6)[k % 2], x1+2)), y-3, y+2.2, 7*k, min(b, 7*k+7), VERTE, 'uni', g=groupe(), dt=(k % 2 == 0)) for s in (0, 1) for k in range(-(-b//7))]; b += 3
        n = max(2, round(W/42)); X = [x0+2.5+(W-5)*k/n for k in range(n+1)] if poteaux is None else [x0+2.5, *poteaux, x1-2.5]; X = [a for a in X if b > 30 or all(abs(a-u) > v+4 for u, v in sauf)]
        L += [pave(a-2.5, a+2.5, y, y+1.6, z+b, z+h, FONCE, axe='z', g=q, dt=1) for a in X]+[pave(x0, x1, y, y+2, z+h-5, z+h, FONCE, g=q, dt=1), pave(x0, x1, y, y+2, z+b, z+b+3.4, FONCE, g=q, dt=1), pave(x0-1.6, x1+1.6, y, y+2.6, z+h-6, z+h-2, FER, 'fer', g=groupe(), dt=0)]
        return L+[pave(a, a+1.6, y+2.6, y+3.4, z+h-4.8, z+h-3.2, FER, 'uni', g=q, dt=2) for a in np.arange(x0+5, x1-3, 14)]
    else: L.append(pave(x0, x1, y-D, y, z, z+h, MOELLON if stade == 2 else TAILLE, 'maconne', h=8 if stade == 2 else 11, l=17 if stade == 2 else 23, calme=stade == 3 or None, g=g, dt=1, graine=6+int(x0) % 5))
    if socle and z == 0: L.append(pave(x0-1, x1+1, y-D, y+1.6, 0, socle, PIERRE, 'maconne', h=socle, l=16, g=groupe(), dt=1, graine=4))
    if stade < 3 and not (pays == 'montagnes' and stade == 2):      # les pans de bois : aux coins, en haut, et un poteau par travée
        q = groupe(); b = z+(socle if z == 0 else 0); n = max(2, round(W/42)); X = [a for a in ([x0+2.5+(W-5)*k/n for k in range(n+1)] if poteaux is None else [x0+2.5, *poteaux, x1-2.5]) if all(abs(a-u) > v+4 for u, v in sauf)]
        if pays != 'port': L += [pave(a-2.5, a+2.5, y, y+1.6, b, z+h, FONCE, axe='z', g=q, dt=1) for a in X]
        else: L += [pave(a-2.5, a+2.5, y, y+1.6, b, z+h, FONCE, axe='z', g=q, dt=1) for a in (X[0], X[-1])]
        L += [pave(x0, x1, y, y+2, z+h-5, z+h, FONCE, g=q, dt=1), pave(x0, x1, y, y+2, b, b+3.4, FONCE, g=q, dt=1)]
    elif coin:      # les chaînes d'angle : de grosses pierres, une longue, une courte
        q = groupe(); L += [pave(*((x0-1.5, x0+(10, 6)[k % 2]) if s else (x1-(10, 6)[k % 2], x1+1.5)), y-3, y+1.4, z+8*k, min(z+h, z+8*k+8), TAILLE if stade == 3 else PIERRE, 'uni', g=groupe(), dt=1+(k % 2 == 0)) for s in (0, 1) for k in range(int(h//8)+1) if z+8*k < z+h-1]
    if stade == 3:      # le fer : un bandeau riveté en haut du mur
        q = groupe(); L += [pave(x0-1.6, x1+1.6, y, y+2.4, z+h-7, z+h-3, FER, 'fer', g=q, dt=0)]+[pave(a, a+1.6, y+2.4, y+3.2, z+h-5.8, z+h-4.2, FER, 'uni', g=q, dt=2) for a in np.arange(x0+5, x1-3, 14)]
    return L
# ─── les toits ───
def toit(x0, x1, D, z, pays, y=0, p=1., e=5, dx=6, faite=True, stade=1, plan=None):
    """un toit à deux pans, le faîte en travers ; z : le haut du mur, y : la façade ; e, dx : ce qu'il déborde"""
    P = couvert(pays); b = P['b']; ys = y+e; yn = y-D-e; yc = (ys+yn)/2; c = p*ys+z+b-1; haut = c-p*yc; g = groupe()
    L = [taille([(0, p, 1, c), (0, -p, 1, c-2*p*yc), (1, 0, 0, x1+dx), (-1, 0, 0, -x0+dx), (0, 1, 0, ys), (0, -1, 0, -yn), (0, 0, -1, -z+1)], P['toit'], P['t'], g, dt=-1, graine=5+int(abs(x0)) % 7, v0=z+b-1-ys)]      # v0 : la gouttière, d'où partent les rangs
    if faite:
        q = groupe()
        if P['faite'] == 'tuile': L += [rondin(x0-dx-1, x1+dx+1, yc, haut-1.5, 4, P['toit'], 'uni', g=q, dt=lambda A, B: np.where((np.floor(A).astype(int)+1000) % 12 < 1, -2, P.get('clair', 1)))]
        else: L += [pave(x0-dx-1, x1+dx+1, yc-1, yc+3, haut-4, haut, FONCE, g=q, dt=1)]
    if stade == 3:      # une gouttière de fer
        L.append(rondin(x0-dx-1, x1+dx+1, ys+1, z+.5, 1.9, FER, 'fer', g=groupe(), dt=-1)); L += [pave(a, a+2, y, y+2, 0, z, FER, 'uni', g=groupe(), dt=0) for a in (x1+1,)]
    L[0]['haut_'] = haut; L[0]['yc_'] = yc; return L
def pignon(x0, x1, D, z, pays, y=0, p=.9, e=5, dx=6, stade=1, mur=True):
    """un toit au faîte tourné vers nous : le triangle du mur, et les deux pans qui descendent de chaque côté"""
    P = couvert(pays); b = P['b']+1; xc = (x0+x1)/2; l = (x1-x0)/2+dx; h = l*p; base = z-dx*p+1; L = []; g = groupe(); sommet = base+h
    if mur:
        m, t, k = ((PLANCHE, 'bois', dict(axe='z', lame=6)) if pays == 'port' else (CREPI, 'crepi', dict(pente=(p, xc, sommet))) if pays in ('plaines', 'hors') else (CHENE, 'bois', dict(axe='z', lame=6))) if stade == 1 or stade == 3 and pays in ('plaines', 'hors') else (MOELLON if stade == 2 else TAILLE, 'maconne', dict(h=8, l=17) if stade == 2 else dict(h=11, l=23, calme=1))
        L.append(taille([(p, 0, 1, sommet+p*xc), (-p, 0, 1, sommet-p*xc), (0, 1, 0, y), (0, -1, 0, -y+4), (0, 0, -1, -z)], m, t, groupe(), dt=1, **{**k, 'x0': x0, **({'axe': (0, 0, 1)} if t == 'bois' else {})}))
        if pays in ('plaines', 'hors') or stade < 3 and pays != 'montagnes': q = groupe(); L += [pave(xc-2.5, xc+2.5, y, y+1.6, z, sommet-6, FONCE, axe='z', g=q, dt=1), pave(x0, x1, y, y+2, z-3, z+2, FONCE, g=q, dt=1)]
    for s in (1, -1): L.append(taille([(s*p, 0, 1, sommet+s*p*xc+b), (-s*p, 0, -1, -sommet-s*p*xc), (0, 1, 0, y+e), (0, -1, 0, -y+D+e), (-s, 0, 0, -s*xc), (s, 0, 0, s*xc+l)], P['toit'], P['t'], g, xc=xc, dt=-(s > 0), graine=8, v0=l*1.25))
    q = groupe(); m = P['toit'] if P['faite'] == 'tuile' else FONCE
    L.append(taille([(1, 0, 1, sommet+b+3+xc), (-1, 0, 1, sommet+b+3-xc), (0, 1, 0, y+e+1), (0, -1, 0, -y+D+e), (0, 0, -1, -sommet), (0, 0, 1, sommet+b+1.6)], m, 'uni', q, dt=lambda A, B: np.where((np.floor(B).astype(int)+1000) % 11 < 1, -1, P.get('clair', 1))))
    if stade == 3: L += [taille([(s*p, 0, 1, sommet+s*p*xc+b+.6), (-s*p, 0, -1, -sommet-s*p*xc-b+3), (0, 1, 0, y+e+1), (0, -1, 0, -y-e+1), (-s, 0, 0, -s*xc), (s, 0, 0, s*xc+l+1)], FER, 'fer', groupe(), dt=0) for s in (1, -1)]
    L[-1]['haut_'] = sommet+b; return L
def cheminee(x, y, z0, z1, pays, stade=1, w=13):
    g = groupe(); m, k = (BRIQUE, dict(h=4, l=8)) if pays in ('plaines', 'hors') else (PIERRE, dict(h=6, l=10)) if pays == 'montagnes' else (BRIQUE, dict(h=4, l=8)); L = [pave(x-w/2, x+w/2, y-7, y, z0, z1, m, 'maconne', g=g, dt=1, **k), pave(x-w/2-1.6, x+w/2+1.6, y-8, y+1.6, z1, z1+4, PIERRE, 'maconne', h=9, l=8, g=groupe(), dt=0), pave(x-w/2+2.5, x+w/2-2.5, y-5.6, y-2, z1+4, z1+4.2, NOIR, 'uni', g=groupe(), dt=-2)]
    if stade == 3: L += [pave(x-w/2-.8, x+w/2+.8, y-9, y+.8, z1-9, z1-6, FER, 'uni', g=groupe(), dt=1)]
    return L
# ─── ce qui se pose sur un mur ───
PORTES = []      # les portes de la façade en cours : `rends` les note sur l'image (im.portes), pour les ouvrir (`passages.ouvre`)
def porte(x, y=0, w=18, h=31, stade=1, T=None, z=0, double=False):
    """la porte : ses planches, ses pentures, sa poignée d'or, un seuil de pierre ; au stade 2, un cadre de pierre ; au 3, du fer"""
    PORTES.append((round(x-w/2), round(y-z-h), round(x+w/2), round(y-z)+2, double))
    g, q = groupe(), groupe(); a, b = x-w/2, x+w/2; L = []
    if stade > 1: e = groupe(); L += [pave(c, c+5, y, y+3.6, z+k*8, z+min(h+4, k*8+8), PIERRE if stade == 2 else TAILLE, 'uni', g=e, dt=1+(k+j) % 2) for j, c in enumerate((a-5, b)) for k in range(int(h//8)+1)]+[pave(a-6, b+6, y, y+4, z+h, z+h+7, PIERRE if stade == 2 else TAILLE, 'maconne', h=9, l=13, g=e, dt=1)]
    else: L += [pave(a-3, a, y, y+4, z, z+h+3, FONCE, axe='z', g=q, dt=1), pave(b, b+3, y, y+4, z, z+h+3, FONCE, axe='z', g=q, dt=1), pave(a-4, b+4, y, y+4.6, z+h, z+h+4, FONCE, g=q, dt=1)]
    L += [pave(a, b, y, y+2.4, z, z+h, ACAJOU, axe='z', lame=(w/3 if not double else w/6), g=g, dt=0)]+[pave(a, b-3 if not double else b, y+2.4, y+3, z+c, z+c+2.4, FORGE if stade > 1 else FONCE, 'uni', g=g, dt=1) for c in (6, h-8)]
    if double: L.append(pave(x-.6, x+.6, y+2.4, y+2.8, z, z+h, NOIR, 'uni', g=g))
    L += [pave(c, c+2, y+2.4, y+4, z+14, z+16.4, OR, 'uni', g=groupe(), dt=1) for c in ((b-4,) if not double else (x-4, x+2))]+([pave(a-5, b+5, y, y+7, 0, 2.4, PIERRE, 'maconne', h=8, l=15, g=groupe(), dt=1)] if z == 0 else []); return copie(L, x)
def tampon(nom, x0, z0, y=0, e=1.6, T=None):
    """une pièce de `copies_mur.py`, posée sur un mur : la même partout, au pixel près ; elle garde son épaisseur (e), donc son ombre et son trait noir"""
    a = CM.image(nom, T and tuple(map(tuple, T))); return pave(x0, x0+a.shape[1], y+max(0, e-1.2), y+e, z0, z0+a.shape[0], CHENE, 'uni', g=groupe(), dt=1, tampon=a)
def copie(L, x):
    """la même pièce partout, jusqu'au fil de son bois : son grain ne dépend plus de l'endroit où elle est (R, 28/12)"""
    return [dict(q, ux=x, graine=q.get('graine', 3+i)) for i, q in enumerate(L)]
def bandes(s, x0, z0, y0, y1, g=None):
    """un dessin posé sur un mur, découpé en rangs de même largeur : sa forme est la sienne (un arc, un rond), son trait noir et son ombre la suivent"""
    p = s[..., 3] > 0; L = []; g = g or groupe(); n = len(s); r = [(int(np.argmax(l)), len(l)-int(np.argmax(l[::-1]))) for l in p]; a = 0
    for b in range(1, n+1):
        if b == n or r[b] != r[a]: u, v = r[a]; L.append(pave(x0+u, x0+v, y0, y1, z0+n-b, z0+n-a, CHENE, 'uni', g=g, dt=1, tampon=s[a:b, u:v])); a = b
    return L
def trappe(x, z, y=0, w=17, h=19):
    """la trappe d'un grenier, là où monte la corde : deux vantaux de planches, leurs pentures, un cadre et un seuil"""
    g, q = groupe(), groupe(); a, b = x-w/2, x+w/2; return copie([pave(a-3, a, y, y+2.6, z, z+h, FONCE, axe='z', g=q, dt=1), pave(b, b+3, y, y+2.6, z, z+h, FONCE, axe='z', g=q, dt=1), pave(a-5, b+5, y, y+4, z+h, z+h+4, FONCE, g=q, dt=1), pave(a-5, b+5, y, y+5, z-3, z, FONCE, g=groupe(), dt=1), pave(a, b, y, y+1.4, z, z+h, ACAJOU, axe='z', lame=w/4, g=g, dt=0)]+[pave(a, b, y+1.4, y+2, z+c, z+c+2, FORGE, 'uni', g=g, dt=1) for c in (3, h-6)]+[pave(x-.6, x+.6, y+1.4, y+2.2, z, z+h, NOIR, 'uni', g=g)], x)
def matiere(stade, pays, torchis=False):
    """le contour d'une fenêtre est fait de ce que porte le mur : du bois sur le bois et le torchis, de la pierre sur la pierre (avec un linteau de chêne, sauf en montagne et sur la pierre de taille)"""
    return 'bois' if stade == 1 or torchis else 'pierre' if pays == 'montagnes' or pays == 'port' and stade == 3 else 'chene'
def fenetre(x, z, y=0, w=15, h=16, stade=1, T=None, volets=True, forme='simple', pays='plaines', torchis=False):
    """une fenêtre de la famille (`copies_mur.fenetre`) : sa forme selon la place, sa matière selon le mur ; w et h : la place, elle se met au milieu. Ses volets sont à la couleur du royaume ; volets : -1 ou 1, un seul battant, à gauche ou à droite, quand une porte est de l'autre côté"""
    F = CM.fenetre(forme, matiere(stade, pays, torchis)); H = F[0][0].shape[0]; b = round(z+h/2-H/2)+F[0][2]*-1; X = round(x-.5); L = sum((bandes(s, X+dx, b+dz, y+max(0, e-1.2), y+e) for s, dx, dz, e in F), [])
    if volets and T and forme in ('simple', 'large'): m = F[1][0].shape[1]//2; L += [tampon('volet', c, b-1, y, 4, T) for s, c in ((-1, X-m-8), (1, X+m+2)) if volets is True or volets == s]
    return L
def jardiniere(x, z, y=0, w=21): a = round(x-.5)-w//2; return [pave(a, a+w, y+1, y+6.4, z-9, z-5, FONCE, g=groupe(), dt=-1, tampon=CM.image('bac', None, w))]      # w : 21, ou 31 sous une fenêtre large
def fleurs(im, x, y, w=18, T=None, g=0):
    if T is None and w in (18, 21, 31): q = CM.fleurs(max(21, w)); return im.alpha_composite(q, (x-q.width//2, y-q.height+1))      # le bac des fenêtres : toujours le même
    r = random.Random(g); d = im.load(); F = gam('1c4a1c 2f7a2a 58a83c 8cd060'); C = T or gam('c03020 e85c40 ffb080')
    for i in range(-w//2+1, w//2): h = r.randint(2, 4); [d.__setitem__((x+i, y-j), F[min(3, j+r.randint(0, 1))]) for j in range(h)]; d[x+i, y-h] = N if r.random() < .55 else F[3]
    for i in range(-w//2+3, w//2-1, 4): j = y-r.randint(2, 4); [d.__setitem__((x+i+a, j+b), C[c]) for a, b, c in ((0, 0, 2), (1, 0, 1), (0, 1, 1), (1, 1, 0))]
def poteau(x, y, z0, z1, m=FONCE, w=4): return pave(x-w/2, x+w/2, y-w, y, z0, z1, m, axe='z', g=groupe(), dt=1)
def enseigne(x, z, y=0): return []      # la pancarte se peint sur la façade finie : `affiche`
ICONES = {'chope': M.CHOPE, 'marteau': grille(('.kkkkkkkk.', 'kdeeeeeefk', 'kcddddddek', '.kkkbakkk.', '...kbak...', '...kbak...', '...kbak...', '...kbak...', '....kk....'), dict(zip('abcdef', (*CHENE[1:3], *FER[1:]))))}
ICONES['bobine'] = grille(('kkkkkkkkk.', 'kbbbbbbbk.', '.kccdcck..', '.kcdccdk..', '.kdccdck..', '.kccdcck..', 'kbbbbbbbk.', 'kkkkkkkkk.'), dict(b=CHENE[3], c=ROUGE[3], d=ROUGE[4]))
ICONES['epi'] = grille(('....kk....', '...kfek...', '.kkkeekkk.', 'kfekddkefk', '.keekkeek.', 'kfekddkefk', '.keekkeek.', '..kkckkk..', '...kckk...', '...kck....', '....k.....'), dict(c=M.BLE[1], d=M.BLE[2], e=M.BLE[3], f=M.BLE[4]))
ICONES['feuille'] = grille(('......kkk.', '....kkddk.', '...kdedck.', '..kdedcck.', '..kedcck..', '.kddcck...', '.kkckk....', 'kbkk......', '.k........'), dict(b=CHENE[2], c=VERT[1], d=VERT[2], e=VERT[4]))
ICONES['poney'] = grille(('....k.k.....', '...kckckk...', '..kccccbbk..', '.kckwccebbk.', '.kccccccebk.', 'kceccccccebk', 'kcccccdcccbk', 'kddkkkkdccbk', '.kk....kdccb', '......kddccc', '......kddccc'), dict(b=gam('3a2010')[0], c=gam('c07c3c')[0], d=gam('8a5226')[0], e=gam('e0a460')[0], w=(255, 255, 255, 255)))
ICONES['balance'] = grille(('....kk....', '...kcck...', 'kkkkcbkkkk', 'kcccccccck', 'k.kkcbkk.k', 'k..kcbk..k', 'kckkcbkkck', 'kbk.cb.kbk', '.k.kcbk.k.', '..kcccbk..', '..kkkkkk..'), dict(b=OR[2], c=OR[3]))
ICONES['epee'] = grille(('....kk....', '...kffk...', '...kfek...', '...kfek...', '...kfek...', '.kkkfekkk.', 'kccccccbbk', '.kkkaakkk.', '...kaak...', '...kcck...', '....kk....'), dict(a=CHENE[2], b=OR[2], c=OR[3], e=FER[2], f=FER[4]))
def icone(im, x, y, nom): colle(im, x, y, ICONES[nom])      # x, y : le milieu et le bas de l'icône
def affiche(x, z, nom, y=0):
    """la pancarte (`copies_mur.pancarte`), pendue au mur, son bas huit pixels sous z : grande, au-dessus des têtes, la même façon partout (R, 28/12 : « la mettre plus en évidence »)"""
    return lambda im, ox, oy: CM.accroche(im, ox+round(x), oy+round(y-z+8), nom)
# ─── les morceaux plus grands ───
def tour_(x0, x1, y0, y1, h, stade=2, m=None, creneaux=True, socle=True):
    """une tour carrée ou un rempart : ses murs, son chemin de ronde, ses créneaux"""
    m = m or (MOELLON if stade == 2 else TAILLE if stade == 3 else CHENE); g = groupe(); k = dict(h=9, l=19, calme=1) if stade > 1 else {}; t = 'maconne' if stade > 1 else 'bois'; L = [pave(x0, x1, y0, y1, 0, h, m, t, g=g, dt=1, graine=int(abs(x0)) % 7+2, **(k if stade > 1 else dict(axe='z', lame=6)))]
    if socle: L.append(pave(x0-2, x1+2, y0, y1+2, 0, 10, PIERRE, 'maconne', h=10, l=18, g=groupe(), dt=1, graine=3))
    if stade == 3: L += [pave(x0-1, x1+1, y0, y1+1, h-14, h-10, FER, 'fer', g=groupe(), dt=0)]
    if creneaux:
        q = groupe(); L += [pave(x0-3, x1+3, y0-3, y1+3, h, h+4, m, t, g=q, dt=1, graine=4, **(k if stade > 1 else dict(lame=6))), pave(x0+2, x1-2, y0+2, y1-2, h+4, h+4.2, PIERRE if stade > 1 else CHENE, 'maconne' if stade > 1 else 'bois', g=1, dt=-1, h=9, l=17, lame=5)]; n = max(2, round((x1-x0+6)/15)); pas = (x1-x0+6+7)/n
        for y in (y0-3, y1): L += [pave(x0-3+pas*i, x0-3+pas*i+pas-7, y, y+3, h+4, h+12, m, t if stade > 1 else 'uni', g=groupe(), dt=1, h=12, l=30) for i in range(n)]
        o = max(1, round((y1-y0)/16)); L += [pave(a, a+3, y0+4+(y1-y0)/o*i, y0+4+(y1-y0)/o*i+8, h+4, h+12, m, 'uni', g=groupe(), dt=1) for a in (x0-3, x1) for i in range(o)]
    return L
def meurtriere(x, y, z): g = groupe(); return [pave(x-3.4, x+3.4, y, y+1.4, z-2, z+15, PIERRE, 'uni', g=g, dt=2), pave(x-1.2, x+1.2, y, y+1.8, z, z+13, NOIR, 'uni', g=g, dt=-2)]
def porche(x0, x1, y0, y1, z, pays, h=12, stade=1):
    """un auvent sur deux poteaux, devant le mur : un seul pan"""
    P = couvert(pays); p = h/(y1-y0); g = groupe(); return [taille([(0, p, 1, p*y1+z+3), (0, -p, -1, -p*y1-z), (1, 0, 0, x1), (-1, 0, 0, -x0), (0, 1, 0, y1+2), (0, -1, 0, -y0)], P['toit'], P['t'], g, dt=-1, graine=3, v0=z+1-y1)]+[poteau(a, y1-1, 0, z+2, CHENE if stade < 3 else FONCE) for a in (x0+4, x1-4)]
def banniere(x, z, y, T, A_, w=14, h=34): return M.banniere(x, y, z, T, A_, w=w, h=h)
def roue(im, x, y, r=25, t=0):
    """la roue du moulin, de face : une jante, huit rayons, des aubes ; (x, y) : son moyeu"""
    px = im.load(); T = CHENE; n = 14; Y, X = np.mgrid[-r-5:r+6, -r-5:r+6]; d = np.hypot(X, Y); a = np.degrees(np.arctan2(Y, X))+t; ton = np.full(d.shape, -1); pas = 360/n; f = np.abs((a+720) % pas-pas/2)*np.pi/180*d
    pale = (f < 2.6) & (d > r-5) & (d < r+4.5); ton[pale] = 2; ton[(d > r-7) & (d < r-1.5)] = 2; ray = (np.abs((a+720) % 45-22.5)*np.pi/180*d < 1.7) & (d < r-5); ton[ray] = 1; ton[(d > r-7) & (d < r-5.2)] = 1; ton[(d > r-3) & (d < r-1.5) & (X-Y > 0)] = 4; ton[d < 6] = 3; ton[d < 3.4] = 0; plein = ton >= 0; ton = np.where(plein & (X-Y < -r*.7) & (ton > 0), ton-1, ton); ton = np.where(plein & (Y > r*.55), np.maximum(0, ton-1), ton)
    for j in range(plein.shape[0]):
        for i in range(plein.shape[1]):
            u, v = x-r-5+i, y-r-5+j
            if not (0 <= u < im.width and 0 <= v < im.height): continue
            if plein[j, i]: px[u, v] = T[ton[j, i]]
            elif plein[max(0, j-1):j+2, i].any() or plein[j, max(0, i-1):i+2].any(): px[u, v] = N
EAU = gam('123a5c 1c5c8c 2c82b4 58b0d4 b4e4f4')
def bief(im, x0, x1, y0, y1, g=3):
    """l'eau du moulin, entre deux bords de pierre"""
    d = im.load(); C = R_.cellules(g, x1-x0, y1-y0, 7, .5)+R_.cellules(g+1, x1-x0, y1-y0, 4, .5)*.5
    for j in range(y0, y1):
        for i in range(x0, x1): c = C[j-y0, i-x0]; d[i, j] = EAU[1 if j-y0 < 3 or c < -.9 else 3 if c > .9 else 2] if (j*5+i) % 19 or c < .2 else EAU[4]
def linge(im, x0, x1, y, T):
    """une corde tendue, des étoffes teintes qui sèchent (peu de couleurs)"""
    d = ImageDraw.Draw(im); d.line((x0, y, x1, y), fill=N); w = 13; n = (x1-x0-4)//(w+3)
    for k in range(n):
        a = x0+3+k*(w+3); t = T[k % len(T)]; h = 19+(k*7) % 5; d.rectangle((a, y, a+w, y+h), fill=N); d.rectangle((a+1, y+1, a+w-1, y+h-1), fill=t[2]); [d.line((a+u, y+3, a+u, y+h-1), fill=t[1]) for u in (4, 9)]; d.line((a+w-2, y+1, a+w-2, y+h-2), fill=t[3]); d.line((a+1, y+1, a+w-1, y+1), fill=t[3]); d.line((a+1, y+h-3, a+w-1, y+h-3), fill=t[1])
# ─── l'image ───
def tamponne(a, I, F, ox, oy):
    """les pièces copiées (`tampon`) prennent leur dessin, là où rien ne les cache"""
    for k, q in enumerate(F):
        if 'tampon' not in q: continue
        ys, xs = np.nonzero((I == k) & (a[..., 3] > 0)); s = q['tampon']; y0 = math.ceil(oy+q['y1']-q['z1']-.5); v, u = np.clip(ys-y0, 0, s.shape[0]-1), np.clip(xs-(ox+q['x0']), 0, s.shape[1]-1).astype(int); ok = s[v, u, 3] > 0; a[ys[ok], xs[ok]] = s[v[ok], u[ok]]
    return a
def rends(L, W=260, H=230, bas=34, peint=(), eau=None):
    """les formes, au-dessus d'un sol qu'on ne garde pas : il ne reste que leur ombre ; peint : ce qui se dessine à la main par-dessus, f(im, ox, oy) ; l'image, et où est le pied (ox, oy)"""
    ox, oy = W//2, H-bas; sol = gam('000000 000000 000000 808080 808080'); T = (W, H, ox, oy); F = [pave(-W, W, -H*2, H, -9, 0, sol, 'uni', g=1, graine=1)]+L; im, I = solide(F, T, plat=(1,), graine=3, carte=True); a = np.array(im); s = I == 0; noir = (a[..., :3].sum(-1) == 0) & s
    def d(m, x, y): p = np.pad(m, 1); return p[1-y:1-y+H, 1-x:1-x+W]
    plein = ~s; bord = s & (d(plein, 1, 0) | d(plein, -1, 0) | d(plein, 0, 1) | d(plein, 0, -1)); ombre_ = (a[..., 0] < 100) & s & ~bord
    a[s] = 0; a[ombre_] = (0, 0, 0, 88); a[bord] = N; im = Image.fromarray(tamponne(a, I, F, ox, oy)).copy(); [f(im, ox, oy) for f in peint]; im.portes = PORTES[:]; PORTES.clear(); return im, ox, oy
