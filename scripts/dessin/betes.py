# REFUSÉ PAR GUILLAUME, NE PAS REPRENDRE : le loup et le monstre (« il marche à l'envers ») (2/1/2027 ; `reserve.md`). Gardé seulement parce que d'autres programmes ou le plan s'en servent encore, ou pour mémoire.
"""Les bêtes. Un petit corps en volume (l'avant f, la droite d, la hauteur z), des boules et des boudins, projeté dans les huit directions : une seule bête décrite, la lumière toujours d'en haut à droite.
`loup(vue, pas)` : la marche, huit images ; `loup(vue, geste=…)` : le guet, l'élan, le bond, la morsure, assommé. python3 betes.py -> art/gestes/loup.png et loup.gif"""
import sys; sys.dont_write_bytecode = True
import functools, math, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import art_
import numpy as np
from PIL import Image
import arbres as A, formes as F
from arbres import N, gam
VUES = ('S', 'SE', 'E', 'NE', 'N', 'NO', 'O', 'SO'); TAILLE = 76; CX, SOL = 38, 56
GRIS = dict(dos=gam('20222e 3a3e50 5c6276 868ea0 b4bccc'), ventre=gam('6c6c78 9c9ca4 c8c6c6 e8e6e2 ffffff'), patte=gam('2a2c38 484c5c 6e7486 989eae c4cad4'), nez=gam('0c0c12 1c1c26 30303c 50505e 8c8c9a'), oeil=gam('7a4a00 c88400 ffc820 ffe880 ffffff'))
NOIRAUD = dict(GRIS, dos=gam('0e0e16 1c1e2a 303444 4c5266 767e94'), ventre=gam('2c2e3a 484c5a 6c7080 9298a6 bcc0ca'), patte=gam('12121a 22242f 3a3e4c 565c6e 7e8698'), oeil=gam('6a1000 b82410 ff5a20 ffa060 ffffff'))
ROUX = dict(GRIS, dos=gam('341a10 5e3018 8c4c26 b87440 dca46c'), ventre=gam('8c6c50 bc9c78 e0c8a4 f4e8d0 ffffff'), patte=gam('301a14 54301e 7c482c a46a44 cc9a70'))
def cadre(vue, flanc=False):
    """(f, d, z) -> à l'écran, et la distance vers nous ; flanc : la bête couchée, les pattes vers nous"""
    a = math.radians(45*VUES.index(vue)); fx, fy = math.sin(a), math.cos(a); dx, dy = -math.cos(a), math.sin(a)
    def P(f, d, z):
        if flanc: d, z = (9-z)*1.05*(1 if vue == 'E' else -1), 4.4+d*.75
        x, y = f*fx+d*dx, f*fy+d*dy; return CX+x, SOL+y*.44-z, y*.85+z*.5
    return P
def bete(vue, L, retouche=None, flanc=False):
    """L : ('o', (f, d, z), r, matière, groupe) une boule ; ('b', (f, d, z), r, (f, d, z), r, matière, groupe) un boudin"""
    F.toile(TAILLE); P = cadre(vue, flanc); G = []
    for q in L:
        if q[0] == 'o': x, y, z = P(*q[1]); G.append(F.boule(x, y, q[2], q[2], q[3], z=z*1., g=q[4]))
        else: (x, y, z), (u, v, w) = P(*q[1]), P(*q[3]); G.append(F.boudin(x, y, q[2], u, v, q[4], q[5], z=z*1., zb=w*1., g=q[6]))
    im = F.rends(G, (lambda px: retouche(px, P)) if retouche else None); F.toile(32); return im
# ─── le loup : le trot, les pattes en diagonale ───
def allure(k, a=4.4): t = 2*math.pi*k/8; return a*math.cos(t), max(0, 2.6*math.sin(t))
GESTES = {      # le corps avance de f, monte de z, l'avant s'abaisse de b ; la tête (f, z), la gueule ouverte ; les quatre pattes (f, z) : avant droite, avant gauche, arrière droite, arrière gauche
 'debout': dict(f=0, z=0, b=0, tete=(0, 0), gueule=0, P=((0, 0), (1, 0), (0, 0), (-1, 0))),
 'guette': dict(f=0, z=-2, b=2, tete=(1, -4), gueule=0, P=((3, 0), (1, 0), (1, 0), (-2, 0))),
 'elan': dict(f=-3, z=-3, b=1, tete=(-1, -2), gueule=1, P=((4, 0), (3, 0), (3, 0), (1, 0))),
 'bond': dict(f=5, z=5, b=-3, tete=(2, 1), gueule=2, P=((8, 6), (6, 4), (-7, 1), (-9, 0))),
 'mord': dict(f=9, z=2, b=1, tete=(3, -1), gueule=0, P=((3, 2), (1, 1), (-6, 0), (-4, 0))),
 'retombe': dict(f=6, z=-1, b=1, tete=(1, 0), gueule=1, P=((3, 0), (1, 0), (0, 0), (-2, 0)))}
@functools.lru_cache(None)
def loup(vue, pas=None, geste=None, robe='gris', ko=False):
    T = {'gris': GRIS, 'noir': NOIRAUD, 'roux': ROUX}[robe]; g = GESTES[geste or 'debout']; D_, V, Q = T['dos'], T['ventre'], T['patte']; pf = [list(p) for p in g['P']]; saut = 0
    if pas is not None: pf = [list(allure(pas+o)) for o in (0, 4, 4, 0)]; saut = (0, .6, 1, .6)[pas % 4]
    f0, z0, b = g['f'], g['z']+saut, g['b']; av, ar = 10.4+z0-b, 10.4+z0+b*.4; L = []
    # les pattes : la cuisse, le jarret
    for i, (x, d, h) in enumerate(((7, 2.6, av), (7, -2.6, av), (-7.4, 2.4, ar), (-7.4, -2.4, ar))):
        pff, pz = pf[i]; bas = (x+pff+(f0 if geste in ('bond',) else 0), d, 1.2+pz); haut = (x+f0, d, h-1.6); mi = (x+f0*.6+pff*.35+(1.4 if i > 1 else -.4), d, (h-1)*.46+pz*.7)
        L += [('b', haut, 2.6 if i < 2 else 3.1, mi, 1.7, Q if i < 2 else D_, 10+i), ('b', mi, 1.5, bas, 1.35, Q, 10+i), ('o', (bas[0]+.9, d, 1.1+pz), 1.5, V, 10+i)]
    # le corps : le poitrail haut, le ventre rentré, la croupe ; la queue
    L += [('b', (6.6+f0, 0, av+1.8), 5.7, (0+f0, 0, (av+ar)/2+1.8), 4.7, D_, 1), ('b', (0+f0, 0, (av+ar)/2+1.8), 4.7, (-7+f0, 0, ar+1.2), 4.5, D_, 1), ('b', (5+f0, 0, av-1.8), 4, (-4+f0, 0, ar-.4), 2.7, V, 1)]
    q = math.sin(2*math.pi*(pas or 0)/8)*1.4 if pas is not None else 0; L += [('b', (-10+f0, 0, ar+2.6), 1.9, (-14.4+f0, q, ar-.8), 3, D_, 2), ('b', (-14.4+f0, q, ar-.8), 3, (-18.6+f0, q*1.6, ar-4.6), 1.4, V if robe != 'noir' else Q, 2)]
    # l'encolure et sa crinière, la tête large, le museau, les oreilles
    tf, tz = 13.4+f0+g['tete'][0], av+6.4+g['tete'][1]; L += [('b', (7.6+f0, 0, av+3.8), 5.6, (tf-2, 0, tz-.4), 4.9, D_, 1), ('b', (9+f0, 0, av-.2), 4, (tf-.4, 0, tz-3.4), 3.4, V, 1), ('o', (tf, 0, tz), 4.9, D_, 1 if vue not in ('S', 'SE', 'SO') else 4), ('b', (tf+1.4, 0, tz-1.4), 3.2, (tf+7.2, 0, tz-2.8), 1.9, D_ if robe == 'noir' else Q, 5)]
    if g['gueule']: L += [('b', (tf+1.4, 0, tz-3.8), 2, (tf+6, 0, tz-4.6-g['gueule']), 1.3, V, 6), ('b', (tf+2.4, 0, tz-3.4), 1.2, (tf+6, 0, tz-3.9-g['gueule']*.6), .9, gam('5c1018 98202c d04448 ec7c78 fcb8b0'), 6)]
    else: L += [('b', (tf+1, 0, tz-3.2), 2.4, (tf+6, 0, tz-4.1), 1.6, V, 5)]
    for d in (-1, 1): L += [('b', (tf-1, d*3.1, tz+2.6), 2.2, (tf-1.6, d*4.4, tz+6.4), .8, Q if vue in ('S', 'SE', 'SO') else D_, 7+(d > 0)), ('b', (tf-.1, d*3.2, tz+3), 1.1, (tf-.8, d*4, tz+5), .5, T['nez'], 7+(d > 0)), ('o', (tf+.8, d*3.6, tz-2.2), 2.3, V, 5)]
    L.append(('o', (tf+8.6, 0, tz-1.9), 1.4, T['nez'], 9))
    def clos(px, P): x, y, _ = P(tf+3.6, 0, tz+.9); [px.__setitem__((round(x)+i, round(y)), N) for i in (-1, 0, 1)]
    def yeux(px, P):
        for d in (-1, 1):
            x, y, z = P(tf+3.6, d*2.7, tz+.9); a = 45*VUES.index(vue); s = math.sin(math.radians(a)); vu = math.cos(math.radians(a))*1.+d*-.0 > -.1 and (d*-math.cos(math.radians(a))*0+1 > 0)
            if vue in ('E', 'O'): vu = d == (1 if vue == 'E' else -1)
            if vue in ('N', 'NE', 'NO'): vu = False
            if vu: x, y = round(x-.5), round(y-.5); px[x, y] = tuple(T['oeil'][2]); px[x, y-1] = N; px[x+(1 if s > 0 else -1 if s < 0 else d*-1), y] = N
    return bete(vue, L, clos if ko else yeux, ko)
def ombre(l=15, h=5): o = Image.new('RGBA', (TAILLE, TAILLE)); from PIL import ImageDraw; ImageDraw.Draw(o).ellipse((CX-l-2, SOL-h, CX+l-2, SOL+h), fill=(0, 0, 0, 80)); return o
def colle_(im, o, x, y): im.alpha_composite(o, (max(0, x), max(0, y)), (max(0, -x), max(0, -y), min(o.width, im.width-x), min(o.height, im.height-y)))
def pose(im, x, y, bete_, l=13): [colle_(im, o, round(x)-CX, round(y)-SOL) for o in (ombre(l), bete_)]
# ─── le bond : il guette, se ramasse, saute, mord ; touché, il recule ; le coup de trop, il tombe sur le flanc ───
SENS = {'E': (1, 0), 'O': (-1, 0), 'S': (0, 1), 'N': (0, -1), 'SE': (.8, .6), 'NE': (.8, -.6), 'SO': (-.8, .6), 'NO': (-.8, -.6)}
ATTAQUE = ['guette']*9+['elan']*5+['bond']*4+['mord']*3+['retombe']*4; TOUCHE = ATTAQUE.index('mord'); SAUT = 22
def attaque(im, x, y, vue, t, robe='gris'):
    """un bond, à l'instant t : il part de (x, y) et retombe SAUT pixels plus loin"""
    g = ATTAQUE[t] if t < len(ATTAQUE) else 'debout'; a = ATTAQUE.index('bond'); q = min(1, max(0, (t-a)/(TOUCHE-a))); dx, dy = SENS[vue]; h = round(7*math.sin(math.pi*q)); X, Y = x+dx*SAUT*q, y+dy*SAUT*q*.8-(t % 2 if g == 'elan' else 0)*0
    colle_(im, ombre(13-h//3), round(X)-CX, round(Y)-SOL); colle_(im, loup(vue, geste=None if g == 'debout' else g, robe=robe), round(X)-CX+(t % 2 if g == 'elan' else 0), round(Y)-SOL-h); return X, Y
def tombe(im, x, y, vue, k, robe='gris', s=1):
    """assommé, il y a k images : il saute de côté, tombe sur le flanc, ne bouge plus"""
    d, h = ((2, 3), (4, 7), (6, 6), (7, 3), (8, 0), (8, 1), (8, 0))[min(k, 6)]; X = x+s*d; colle_(im, ombre(15), round(X)-CX, round(y)-SOL); colle_(im, loup('E' if vue == 'E' else 'O', robe=robe, geste='elan' if k < 2 else None, ko=k >= 2), round(X)-CX, round(y)-SOL-h)
def film():
    import vie as V, sols as SO, cueillette as CU
    from vie_scenes import Q, marche
    g = V.IMPACT; W, H = 300, 116; fond = SO.terrain(np.array(SO.peint_carte(W//16+2, H//16+2, 'noire')[0])).crop((0, 0, W, H))
    G = Image.new('RGBA', (W, H)); v, h = Q('gilles_lepierre') if 0 else Q('mathurin_lepierre'), Q('raimbaut_gardebois'); I = []; y = 84
    x0, xv = 78, 134; T1 = 34; T2 = T1+TOUCHE; T3 = T2+30; T4 = T3+g
    for t in range(T4+46):
        im = fond.copy(); [CU.arbre(im, c, a, b) for c, a, b in (('2A', 26, 52), ('8A', 246, 48), ('2B', 178, 40))]; L = []
        k = t-T2
        L.append((y, lambda: V.pose_(im, xv, y, v, 'E') if k < 0 else V.assomme(im, xv, y, v, 'E', k)))
        def bete_():
            if t < T1: x = -30+(x0+30)*t/T1; pose(im, x, y, loup('E', t//2 % 8))
            elif t < T4-2: attaque(im, x0, y, 'E', t-T1) if t < T2+6 else pose(im, x0+SAUT, y, loup('E' if t < T2+16 else 'O'))
            else: tombe(im, x0+SAUT, y, 'O', t-T4+2, s=1)
        L.append((y+1, bete_))
        def garde():
            if t < T2: return
            x = 30; a = min(1, (t-T2)/28); X = -20+(66+20)*a
            if a < 1: marche(im, X, y, h, 'E', t)
            else: V.frappe(im, 66, y, h, 'E', t-T3, 'épée', 3)
        L.append((y+2, garde)); [f() for _, f in sorted(L, key=lambda q: q[0])]
        if 0 <= k < 5: V.choc(im, xv-8, y-16, k)
        if 0 <= t-T4 < 5: V.choc(im, x0+SAUT-14, y-12, t-T4)
        CU.arbre(im, '8B', 288, 120); CU.arbre(im, '2F', -4, 124) if 0 else None; I.append(im)
    return I
def planche():
    im = A.herbe(8*52+20, 56*4+10)
    for i, v in enumerate(VUES): pose(im, 34+i*52, 44, loup(v)); pose(im, 34+i*52, 98, loup(v, 2, robe='noir'))
    for i in range(8): pose(im, 34+i*52, 152, loup('E', i))
    for i, k in enumerate(GESTES): pose(im, 34+i*56, 208, loup('E', geste=k))
    pose(im, 34+6*56+10, 208, loup('E', ko=True)); return im
if __name__ == '__main__':
    v = sys.argv[1:]
    if not v or v[0] == 'planche': a = planche(); a.resize((a.width*3, a.height*3), 0).convert('RGB').save(v[1] if len(v) > 1 else art_('loup.png'))
    if not v or v[0] == 'film': f = [q.resize((q.width*3, q.height*3), 0).convert('RGB') for q in film()]; import outils as O; O.gif('loup.gif', f, 50) if not v else [q.save(v[1]+f'{i:03d}.png') for i, q in enumerate(f)]
