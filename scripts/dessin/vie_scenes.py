"""Les scènes des gestes de `vie.py`, sur l'herbe : combat.gif (un duel, dans les quatre sens), assomme.gif (le coup de trop, porté au cachot), voleur.gif (crocheter, voler à la tire, la poule), echanges.gif (payer, donner, ramasser).
python3 vie_scenes.py -> les quatre ; python3 vie_scenes.py vue <png> <scène> <t,t,…>"""
import sys; sys.dont_write_bytecode = True
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vie import *
import vie as V, sols as SO
B.PORTE = V.equipe
def va(t, a, b): return min(1, max(0, (t-a)/(b-a)))      # où l'on en est entre deux instants
def marche(im, x, y, qui, vue, t): pose_(im, x, y, qui, vue, (t//2) % 8)
# ─── le duel ───
def duel(im, t, x, y, a, b, vues, armes):
    """trois coups : le garde, le bandit, le garde ; à chaque fois l'autre recule"""
    v, w = vues; d = {'E': (1, 0), 'N': (0, -1), 'S': (0, 1), 'O': (-1, 0)}; e = 31 if v == 'E' else 40; ax, ay = d[v]; p = (x-ax*e/2, y-ay*e/2); q = (x+ax*e/2, y+ay*e/2); L = []; n = len(COUP)+4
    k, u = divmod(t, n); k %= 2; P, D, vp, vd, arme, qp, qd = (p, q, v, w, armes[0], a, b) if k == 0 else (q, p, w, v, armes[1], b, a)
    L.append((P[1], lambda: frappe(im, P[0], round(P[1]), qp, vp, u, arme))); s = d[vp]; touche = u-IMPACT
    def cible(): encaisse(im, D[0], round(D[1]), qd, vd, touche, s) if 0 <= touche < 6 else frappe(im, D[0], round(D[1]), qd, vd, 0, armes[1-k])
    L.append((D[1], cible)); [f() for _, f in sorted(L, key=lambda z: z[0])]
    if 0 <= touche < 5: choc(im, round(D[0]-s[0]*8), round(D[1]-s[1]*4)-16, touche)
def combat(t):
    im = SO.pre(330, 104); duel(im, t, 62, 76, Q('hugo_ferrand'), Q('mordrec_sombrelame'), ('E', 'O'), ('épée', 'outil')); duel(im, t+9, 165, 74, Q('mahaut_tournevent'), Q('leon_perche'), ('N', 'S'), ('épée', 'épée')); duel(im, t+17, 268, 76, Q('ida_roide'), Q('frida_rocaille'), ('E', 'O'), ('épée', 'outil')); return im
# ─── assommé, puis porté au cachot ───
def cachot(t):
    im = SO.pre(300, 84); g, b = Q('raimbaut_gardebois'), Q('fulk_ronce'); y = 68; x = 70; k = t-IMPACT
    if t < 62:
        L = [lambda: assomme(im, x+31, y, b, 'O', k, astres=t < 38) if k >= 0 else frappe(im, x+31, y, b, 'O', 0, 'outil'), lambda: frappe(im, x, y, g, 'E', t)]
        if t >= len(COUP): u = va(t, 24, 44); L[1] = lambda: marche(im, x+u*44, y-round(u*7), g, 'E', t) if u < 1 else accroupi(im, x+44, y-7, g, 'E', b=(4, 7, 7, 7, 7, 7, 7, 7)[min(7, (t-44)//2)])
        [f() for f in (L[::-1] if t >= 24 else L)]; 0 <= k < 5 and choc(im, x+23, y-16, k)
    elif t < 68: h = round((t-62)*1.2); v = y-7+round((t-62)*1.2); pose_(im, x+44, v, g, 'E'); im.alpha_composite(couche(b, 1 if t < 65 else -1), (round(x+49-h*1.3)-16, y-22-h)); [colle(im, x+44+u, y-h-3, main(g)) for u in (-4, 9)]
    else: porte(im, x+44+(t-68)*1.6, y, g, b, t-68) if x+44+(t-68)*1.6 < 320 else None
    return im
# ─── le voleur ───
def crochete(im, t, x, y, qui):
    """trois goupilles : à chacune il tâtonne, un petit clic ; à la dernière le cadenas saute et le couvercle s'ouvre"""
    ouvert = t >= 86; im.alpha_composite(M.rends(M.coffre(30, 60, ouvert=int(ouvert)), (60, 70, 0, 0)), (x+4, y-61)); c = t % 26 if t < 78 else 0; j = (0, 1, 0, -1)[(t//2) % 4] if t < 78 and c < 18 else 0; ouvert and colle(im, x+34, y-14, M.PIECES_OR)
    accroupi(im, x, y+1, qui, 'E', b=5, d=(t >= 78 and t < 86)*-1); mx, my = x+13+(c >= 18)*2, y-9+(j if c < 18 else 0)-(t >= 84)*7
    if t < 88: colle(im, mx+6, my+3, CROCHET)
    if t >= 88: mx, my = x+9, y-10
    colle(im, mx, my, main(qui)); 18 <= c < 21 and t < 78 and brille(im, x+22, y-9, c-18)
    if 84 <= t < 87: eclair(im, x+34, y-16, t-84)
    if 86 <= t < 106: u = va(t, 86, 98); colle(im, round(x+33+u*16), round(y-6+u*8-30*u*(1-u)), M.grille(('.kkk.', 'kd.dk', 'kkkkk', 'kbckk', 'kbbbk', '.kkk.'), dict(b=M.OR[2], c=M.OR[3], d=M.FER[3])))
def tire(im, t, x, y, qui, elle):
    """à la tire : dans son dos, à petits pas, la main tâte trois fois la bourse, l'arrache, et il recule"""
    X = x+34; dehors = t >= 74; pose_(im, X, y, elle, 'E', None); a = va(t, 0, 30); r = va(t, 80, 110); px = x+a*16-r*34
    if not dehors: j = (0, 1, 0, -1)[t % 4] if 36 <= t < 72 and (t-36) % 12 < 6 else 0; colle(im, X-7+j, y-6, BOURSE)
    if 0 < a < 1: ombre(im, px, y); im.alpha_composite(corps(qui, 'E', (t//3) % 8), (round(px)-16, y-35))
    elif 0 < r < 1: ombre(im, px, y); im.alpha_composite(corps(qui, 'O', (t//2) % 8), (round(px)-15, y-36))
    else: accroupi(im, px, y, qui, 'E' if r < 1 else 'O', b=2)
    if 30 <= t < 80:
        u = va(t, 30, 36); s = (t-36) % 12 if 36 <= t < 72 else 0; mx = round(px+7+u*4-(74 <= t)*min(6, t-73)); my = y-11+(1 if 1 < s < 6 else 0)-(74 <= t)*4
        if dehors: colle(im, mx+2, my+9, BOURSE)
        colle(im, mx, my, main(qui))
    elif r: colle(im, round(px)-6, y-6, BOURSE); colle(im, round(px)-8, y-14, main(qui))
def vole_poule(im, t, x, y, qui):
    """la poule picore ; il s'approche, elle se débat, il l'emporte sous le bras"""
    a = va(t, 10, 40); pris = t >= 60; r = va(t, 72, 118); px = x+a*20-r*46
    if not pris: agite = 40 <= t < 60; poule(im, x+36+((t//2) % 2 if agite else 0), y-(3*((t//2) % 2) if agite else 0), 'picore' if (t//8) % 3 and t < 30 else 'debout', 1)
    if 0 < a < 1: marche(im, px, y, qui, 'E', t)
    elif 0 < r < 1: marche(im, px, y, qui, 'O', t)
    else: accroupi(im, px, y, qui, 'E', b=5) if 40 <= t < 66 else pose_(im, px, y, qui, 'E' if r < 1 else 'O')
    if 40 <= t < 60: colle(im, round(px)+10+(t % 4 < 2), y-8, main(qui))
    if pris: s = 1 if r <= 0 else -1; h = 6 if t < 66 else 10; o = M.POULE['nid']; colle(im, round(px)+s*9, y-h+1+((t//3) % 2 if t < 90 else 0), o if s > 0 else {(-i, j): c for (i, j), c in o.items()}); colle(im, round(px)+s*7, y-h-1, main(qui))
    plumes(im, x+34, y-12, t-42); plumes(im, x+32, y-14, t-60, 7)
def voleur(t):
    im = SO.pre(360, 92); crochete(im, t, 34, 72, Q('bertrade_houx')); tire(im, t, 150, 74, Q('rosalie_ablette'), Q('ermeline_colporte')); vole_poule(im, t, 288, 74, Q('fulk_ronce')); return im
# ─── payer, donner, ramasser ───
def paie(im, t, x, y, a, b):
    """trois pièces, une par une ; puis l'autre lui tend le pain"""
    k, c = divmod(t, 22) if t < 66 else (3, t-66); u = va(c, 2, 7)-va(c, 13, 18) if k < 3 else 0; w = va(c, 6, 11)-va(c, 15, 20) if k < 3 else va(c, 4, 10)-va(c, 26, 32); o = PIECE[0] if k < 3 and c < 7 else None
    m = tend(im, x, y, a, 'E', u if k < 3 else va(c, 10, 14)-va(c, 28, 34), o if k < 3 else (G.MICHETTE if c >= 20 else None)); n = tend(im, x+42, y, b, 'O', w, PIECE[0] if k < 3 and c >= 13 and c < 20 else G.MICHETTE if k == 3 and c < 14 else None)
    if k < 3 and 7 <= c < 13: q = va(c, 6, 13); piece_(im, x+15+q*12, y-14-16*q*(1-q)*1.6, c)
    if k == 3 and 14 <= c < 20: q = va(c, 13, 20); colle(im, round(x+28-q*12), round(y-13-26*q*(1-q)), G.MICHETTE)
    if k == 3 and 20 <= c < 24: brille(im, m[0]+3, m[1]-6, c-20)
def ramasse(im, t, x, y, qui, objet):
    """il se baisse, tâte, l'objet saute dans sa main"""
    a = va(t, 0, 20); c = t-22; b = 0 if c < 0 else 3 if c < 3 else 6 if c < 22 else 2 if c < 25 else 0
    if c < 18: pose_ombre(im, x+32, y+1, objet, 14)
    if a < 1: marche(im, x+a*16, y, qui, 'E', t)
    else: accroupi(im, x+16, y, qui, 'E', b=b) if b else pose_(im, x+16, y, qui, 'E')
    if 4 <= c: j = (0, 1)[(c//2) % 2] if c < 16 else 0; h = 5+j if c < 20 else 9 if c < 26 else 14; mx = x+16+(13 if c < 22 else 9); c >= 18 and colle(im, mx+3, y-h+2, objet); colle(im, mx, y-h, main(qui)); 27 <= c < 31 and brille(im, mx+4, y-h-6, c-27)
def boum_tire(im, t, x, y, a, b):
    """trinquer : ils lèvent leur chope, les cognent, la mousse saute"""
    c = t % 52; u = va(c, 12, 18)-va(c, 34, 42); e = c == 18 or c == 19
    for s, q, X in ((1, a, x), (-1, b, x+36)): v = 'E' if s > 0 else 'O'; pose_(im, X+s*u*2, y, q, v, 4 if u > .7 else None); mx, my = round(X+s*(9+u*5.5)), round(y-12-u*8+(1 if e else 0)); colle(im, mx+s*2, my+5, {(i*s if s < 0 else i, j): z for (i, j), z in M.CHOPE.items()}); colle(im, mx-(s < 0), my, main(q))
    eclats(im, x+18, y-28, y, c-18, 9, 1.2, 5, M.MOUSSE[2:5]) if 18 <= c < 34 else None
    if 18 <= c < 21: eclair(im, x+18, y-24, c-18)
def echanges(t):
    im = SO.pre(330, 84); paie(im, t, 34, 68, Q('raoul_gerbier'), Q('odon_farinier')); boum_tire(im, t, 146, 68, Q('garin_houlette'), Q('evrard_rabot')); ramasse(im, t, 238, 68, Q('gwenola_serpolet'), BOURSE); return im
SCENES = {'combat': (combat, 104), 'assomme': (cachot, 190), 'voleur': (voleur, 124), 'echanges': (echanges, 104)}
def tout(K=3):
    for nom, (f, n) in SCENES.items(): O.gif(nom+'.gif', [(lambda a: a.resize((a.width*K, a.height*K), 0))(f(t)) for t in range(n)], 50)
if __name__ == '__main__':
    v = sys.argv[1:]
    if 'vue' in v: f = SCENES[v[2]][0]; I = [f(int(t)) for t in v[3].split(',')]; W = Image.new('RGB', (I[0].width*3*2+6, (I[0].height*3+6)*((len(I)+1)//2))); [W.paste(a.resize((a.width*3, a.height*3), 0).convert('RGB'), (k % 2*(a.width*3+6), k//2*(a.height*3+6))) for k, a in enumerate(I)]; W.save(v[1])
    else: tout()
