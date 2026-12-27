"""Bâtir : la parcelle libre (quatre piquets, une corde, la terre retournée), puis la maison qui monte, étape par étape : le socle, la charpente, les murs, la moitié du toit, finie. La même ossature pour toutes les tailles et les trois pays.
Le geste est celui de tous les métiers : des petits coups sur le poteau d'angle, puis un grand, et l'étape suivante se pose.
python3 chantier.py -> parcelles.png (les étapes, dans les trois pays), chantier.gif ; python3 chantier.py vue <png> <t,t,…>"""
import sys; sys.dont_write_bytecode = True
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from facades import *
from volumes import NOIR
import village as VI, vie as V, atelier as AT, sols as SO, salle as SA, outils as O, bucheron as B, meubles as M
from vie import Q, colle, ombre
TERRE = SO.T4['chemin'] if 'chemin' in SO.T4 else None
def pieu(x, y, h=14): return tour(x, y, 0, h, ((0, 1.9), (h-1.4, 1.9), (h, .9)), CHENE, 'uni', g=groupe(), k_=.7, dt=1)
def chevrons(X, h, D, m=CHENE):
    """la charpente du toit : une paire de chevrons par place, la panne faîtière"""
    L = []; g = groupe(); c = h+4; haut = c+D/2
    for x in X:
        for s in (1, -1): p = s; L.append(taille([(0, p, 1, c+2.4+(0 if s > 0 else D)), (0, -p, -1, -c+1-(0 if s > 0 else D)), (1, 0, 0, x+1.8), (-1, 0, 0, -x+1.8), (0, 1, 0, 4 if s > 0 else -D/2), (0, -1, 0, D/2 if s > 0 else D+4)], m, 'uni', g, dt=0 if s > 0 else -1))
    L.append(pave(X[0]-6, X[-1]+6, -D/2-2, -D/2+2, haut-1, haut+3.4, FONCE, 'bois', g=groupe(), dt=1)); return L
def etape(k, w=None, D=42, h=42, pays='plaines', stade=1, var=0):
    """0 : la parcelle ; 1 : le socle ; 2 : la charpente ; 3 : les murs ; 4 : la moitié du toit ; 5 : la maison"""
    if k >= 5: return VI.maison(stade, pays, var)
    w = w or 34+8*stade
    L = []
    if k == 0:
        P = [(-w-6, 6), (w+6, 6), (-w-6, -D-6), (w+6, -D-6)]; L = [pieu(x, y) for x, y in P]
        def corde(im, ox, oy):
            d = ImageDraw.Draw(im)
            for (a, b), (c, e) in ((P[2], P[3]), (P[2], P[0]), (P[3], P[1]), (P[0], P[1])):
                n = 22; T = [(ox+a+(c-a)*i/n, oy+b+(e-b)*i/n-11+3*math.sin(math.pi*i/n)) for i in range(n+1)]; d.line([(x, y+1) for x, y in T], fill=(0, 0, 0, 90)); d.line(T, fill=tuple(CORDE[3]))
        return rends(L, 200, 150, bas=30, peint=[corde])
    q = groupe(); s = dict(m=PIERRE, t='maconne', h=6, l=13); L += [pave(-w, w, -4, 0, 0, 7, g=q, dt=1, **s), pave(-w, w, -D, -D+4, 0, 7, g=q, dt=1, **s), pave(-w, -w+4, -D, 0, 0, 7, PIERRE, 'uni', g=q, dt=1), pave(w-4, w, -D, 0, 0, 7, PIERRE, 'uni', g=q, dt=1), pave(-w+4, w-4, -D+4, -4, 0, 2, CHENE, 'bois', lame=5, g=groupe(), dt=-1)]
    X = [-w+3, -w/3, w/3, w-3]
    if k >= 2:
        for y in (-D+2, -2)[:2 if k < 3 else 1]: L += [pave(x-2, x+2, y-2, y+2, 7, h, CHENE, axe='z', g=groupe(), dt=1) for x in X]+[pave(-w, w, y-2, y+2, h, h+4, FONCE, 'bois', g=groupe(), dt=1)]
        L += [pave(x-2, x+2, -D+2, -2, h, h+4, FONCE, 'uni', g=groupe(), dt=1) for x in (X[0], X[-1])]
        if k < 4: L += chevrons([x for x in np.linspace(-w+3, w-3, 6)], h, D)
        else: L += chevrons([x for x in np.linspace(-w+3, w-3, 6)][3:], h, D)+toit(-w, 4, D, h, pays, stade=stade)
    if k >= 3:
        d = -(w-19); f = w-24; L += murs(-w, w, h, D, pays, stade, sauf=[(d, 9)]); L += [pave(d-9, d+9, 0, .6, 2, 33, NOIR, 'uni', g=groupe(), dt=0)]+[pave(c, c+3, 0, 3.4, 0, 36, FONCE, axe='z', g=groupe(), dt=1) for c in (d-12, d+9)]+[pave(d-13, d+13, 0, 4, 33, 37, FONCE, g=groupe(), dt=1), pave(f-7, f+7, 0, .6, 17, 32, NOIR, 'uni', g=groupe(), dt=0)]+[pave(f-9, f+9, 0, 3, z, z+3, FONCE, g=groupe(), dt=1) for z in (14, 32)]+[pave(x, x+3, 0, 3, 17, 32, FONCE, axe='z', g=groupe(), dt=1) for x in (f-10, f+7)]+[pave(-w+4, w-4, -D+5, -5, h, h+.8, CHENE, 'bois', lame=5, g=groupe(), dt=-1)]
    return rends(L, 220, 190, bas=34)
def matieres(k):
    """le tas au pied du chantier : il fond à mesure que la maison monte"""
    if k >= 5: return None
    L = [pave(-20+e, 20+e, -13+i*6.6, -7+i*6.6, j*4, j*4+3.4, CHENE, 'bois', lame=9, g=groupe(), dt=1-(i+j) % 2, graine=i+j*3) for j in range(5-k) for i in range(2) for e in ((i*3+j*5) % 4-2,)]
    return rends(L, 90, 60, bas=20)
# ─── le geste ───
def ouvrier(im, x, y, s, qui, nom, vise=16, palier=1):
    """le geste de l'outilleur, avec l'outil de chacun ; s : 1, il frappe à droite ; -1, à gauche"""
    vue, pas, d, (sx, sz, an), (ax, az) = AT.POSES[nom]; vue = vue if s > 0 else SA.MIROIR[vue]; X = round(x+s*d); me, ou, id_ = qui; ombre(im, X, y); P = V.main(qui)
    im.alpha_composite(B.corps(me, ou, vue, pas, qui=id_), (X-(16 if s > 0 else 15), y-36)); z = 11 if sz is None else vise+sz; mx, my = X+s*sx-1+(s < 0), y-z-1
    if nom != 'repos': colle(im, X+s*ax-1+(s < 0), y-az-1, P)
    colle(im, mx, my, O.dessin('outil', palier, s if an >= 0 else -s, abs(an))); colle(im, mx, my, P)
PETITS = 3; N_ = PETITS*len(SA.TOC)+len(SA.FORT)+8; BOUM = PETITS*len(SA.TOC)+SA.CHOC; FINALE = 34
def pose_de(t):
    q, i = divmod(t, len(SA.TOC))
    if q < PETITS: return SA.TOC[i]
    t -= PETITS*len(SA.TOC); return SA.FORT[t] if t < len(SA.FORT) else 'recul' if t < len(SA.FORT)+3 else 'prêt'
TOMBE = (9, 5, 2, 0, 1, 0)      # l'étape neuve se pose, avec un petit rebond
@functools.lru_cache(None)
def etape_(k, pays, stade): return etape(k, pays=pays, stade=stade)
def film(t, pays='plaines', stade=1, qui=('perrin_sansterre', 'hodierne_vadrouille')):
    w, h = 250, 170; im = fond_(w, h).copy(); x, y = 122, 128; tour_, u = divmod(t, N_); fini = tour_ >= 5; k = 5 if fini else tour_+(u >= BOUM); neuf = u-BOUM if not fini and u >= BOUM else 99
    a, ox, oy = etape_(k, pays, stade); dz = TOMBE[neuf] if 0 <= neuf < len(TOMBE) else 0
    if dz and k: b, bx, by = etape_(k-1, pays, stade); im.alpha_composite(b, (x-bx, y-by))
    im.alpha_composite(a, (x-ox, y-oy-dz)); m = matieres(k)
    if m: im.alpha_composite(m[0], (x+96-m[1], y+30-m[2]))
    gens = [Q(i) for i in qui]; X = 62
    for s, g in zip((1, -1), gens): ouvrier(im, x-s*X, y+4, s, g, 'repos' if fini else pose_de(u))
    for s in (1, -1):
        px = x-s*43
        for q in range(PETITS): SA.eclats(im, px, y-14, y+5, u-(q*9+3), 3, .7, q+(s > 0)*7, AT.ECLATS[1]) if not fini else None
        if not fini: SA.eclats(im, px, y-14, y+6, u-BOUM, 14, 1.2, 40+(s > 0), AT.ECLATS[1]); 0 <= u-BOUM < 3 and SA.eclair(im, px, y-16, u-BOUM)
    return im
@functools.lru_cache(None)
def fond_(w, h):
    G, zone, _ = SO.peint_carte((w+15)//16, (h+15)//16, 'herbe'); return SO.terrain(np.array(G)).crop((0, 0, w, h)).convert('RGBA')
def planche():
    I = [[etape(k, pays=p, stade=s, var=0) for k in range(6)] for p, s in (('plaines', 1), ('montagnes', 2), ('port', 3))]; w, h = 152, 150; im = fond_(w*6, h*3).copy()
    for j, r in enumerate(I):
        for i, (a, ox, oy) in enumerate(r): im.alpha_composite(a.crop(b := a.getbbox()), (w*i+w//2-ox+b[0], h*j+h-22-oy+b[1]))
    im.resize((im.width*2, im.height*2), 0).convert('RGB').save(os.path.join(A.D, 'parcelles.png'))
if __name__ == '__main__':
    v = sys.argv[1:]
    if v[:1] == ['vue']: T = [int(q) for q in v[2].split(',')]; F = [film(t) for t in T]; w, h = F[0].size; W = Image.new('RGB', (w*3, h*((len(F)+2)//3))); [W.paste(f.convert('RGB'), (i % 3*w, i//3*h)) for i, f in enumerate(F)]; W.resize((W.width*2, W.height*2), 0).save(v[1])
    elif v[:1] == ['planche']: planche()
    else: planche(); O.gif('chantier.gif', [film(t).resize((500, 340), 0) for t in range(5*N_+FINALE)], 50, 18)
