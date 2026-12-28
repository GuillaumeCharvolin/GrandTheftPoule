"""Les gestes de tout le monde, dehors : se battre, encaisser, tomber assommé, porter quelqu'un, crocheter, voler à la tire, prendre la poule, donner, ramasser.
La règle du coup de hache (`bucheron.py`) : jamais un corps redessiné, seulement une image qui existe, déplacée, baissée ou couchée (tournée d'un quart) ; les mains et l'objet par-dessus. Le rythme : des petits gestes qui n'avancent presque pas, puis boum.
python3 vie.py -> combat.gif, assomme.gif, voleur.gif, echanges.gif"""
import sys; sys.dont_write_bytecode = True
import functools, math, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from salle import *
import gestes as G, meubles as M, taverne as TA
Q = lambda i: (*TA.metier(i), i)
SENS = {'E': 1, 'O': -1}
@functools.lru_cache(None)
def equipe(id_):
    """ce qu'il porte dehors, une seule chose (la place « équipement ») : (le niveau de l'armure, le niveau du sac)"""
    import zlib
    k = zlib.crc32(id_.encode()) % 12; me = TA.metier(id_)[0]
    if me in ('garde', 'capitaine', 'chevalier', 'chef de bande'): return (3 if me != 'garde' or k < 4 else 2, 0)
    if me == 'marchand': return (0, 3)
    if me == 'bandit': return ((2, 0), (1, 0), (0, 1))[k % 3]
    if me in ('roi', 'intendant'): return (0, 0)
    if me in ('outilleur', 'meunier', 'tavernier', 'tisserand', 'armurier'): return ((0, 0), (0, 1), (1, 0), (0, 0))[k % 4]
    return ((0, 1), (0, 1), (0, 2), (1, 0), (0, 1), (0, 0))[k % 6]
def corps(qui, vue, pas=None): me, ou, id_ = qui; return B.corps(me, ou, vue, pas, qui=id_)
def main(qui): me, ou, id_ = qui; return O.dessin_main(O.main_de(me, ou, 0, id_))
def ombre(im, x, y, l=18): im.alpha_composite(A.ombre(), (round(x)-9, y-2))
@functools.lru_cache(None)
def entier(qui, vue): me, ou, id_ = qui; return O.tient(me, ou, None, vue, qui=id_)
def pose_(im, x, y, qui, vue, pas=None, bas=0, mains=True):
    """le corps, les pieds en (x, y) ; bas : accroupi de b pixels. Debout, il a ses deux mains (R, 28/12 : « les sprites avec les mains si possible ») ; mains=False quand un geste les dessine à part"""
    ombre(im, x, y)
    if mains and pas is None and not bas: im.alpha_composite(entier(tuple(qui), vue), (max(0, round(x)-(15 if vue == 'O' else 16)-O.DX), max(0, y-36-O.DY)), (max(0, O.DX+(15 if vue == 'O' else 16)-round(x)), max(0, O.DY+36-y))); return
    if bas: G.siege(im, round(x), y, qui, vue, b=bas)
    else: im.alpha_composite(corps(qui, vue, pas), (round(x)-(15 if vue == 'O' else 16), y-36))
# ─── se battre ───
# le même coup pour toutes les armes, dans les quatre sens : (l'image du corps, son avancée, la main (de côté, hauteur), l'angle de l'arme)
COTE = {'garde': (None, 0, (8, 13), 22.5), 'arme': (0, -2, (10, 25), 0), 'haut': (0, -3, (4, 32), -67.5), 'part': (None, 2, (12, 26), 22.5), 'coup': (4, 6, (11, 13), 90), 'reste': (4, 6, (11, 12), 90), 'revient': (None, 3, (9, 12), 45)}
FACE = {'garde': (None, 0, (-9, 12), 22.5), 'arme': (0, -1, (-10, 20), 0), 'haut': (0, -3, (-10, 29), 0), 'part': (None, 1, (-12, 20), 90), 'coup': (4, 5, (-8, 9), 180), 'reste': (4, 5, (-8, 8), 180), 'revient': (None, 2, (-9, 10), 135)}
DOS = {'garde': (None, 0, (9, 13), -22.5), 'arme': (0, -1, (10, 18), 22.5), 'haut': (0, -3, (10, 27), 45), 'part': (None, 2, (9, 31), 0), 'coup': (4, 5, (6, 33), -22.5), 'reste': (4, 5, (6, 32), -22.5), 'revient': (None, 2, (9, 20), 0)}
COUP = ['garde']*3+['arme']*3+['haut']*4+['part']+['coup']+['reste']*5+['revient']*3+['garde']*2; IMPACT = COUP.index('coup')      # 22 images : une bonne seconde
def frappe(im, x, y, qui, vue, t, objet='épée', palier=3):
    """un coup, à l'instant t ; vue : 'E', 'O', 'S' (vers nous) ou 'N' (il s'éloigne) ; l'épée se garde haute, l'outil bas (son fer, plus large, passerait devant le visage)"""
    nom = COUP[t] if 0 <= t < len(COUP) else 'garde'; avant = COUP[t-1] if 0 < t < len(COUP) else nom; T = {'S': FACE, 'N': DOS}.get(vue, COTE); s = SENS.get(vue, 1); pas, d, (u, h), a = T[nom] if objet == 'épée' or nom != 'garde' else (None, 0, (T[nom][1+1][0]*1.1, 11), 112.5); u = round(u); ax, ay = {'S': (0, 1), 'N': (0, -1)}.get(vue, (s, 0)); X, Y = round(x+ax*d), round(y+ay*d); P = main(qui); mx = X+s*u-(1 if s > 0 else 0); my = Y-h
    ombre(im, X, Y); c = lambda: im.alpha_composite(corps(qui, vue, pas), (X-(15 if vue == 'O' else 16), Y-36))
    def arme():
        cote = 1 if vue != 'S' else -1
        if nom in ('coup', 'part'): trait(im, X, Y, T, avant if avant != nom else COUP[t-2], nom, s, objet, cote)
        colle(im, mx, my, O.dessin(objet, palier, s*cote, a)); colle(im, mx, my, P)
    if vue == 'N': arme(); c()
    else: c(); arme()
def trait(im, X, Y, T, de, a, s, objet, cote=1):
    """le trait clair que laisse la lame"""
    if de not in T: return
    (_, d0, (x0, h0), a0), (_, d1, (x1, h1), a1) = T[de], T[a]; n, bout = 12, 17 if objet == 'épée' else 13; D, I = [], []
    for k in range(n+1):
        t = .2+.8*k/n; x, h, an = x0+(x1-x0)*t, h0+(h1-h0)*t, math.radians(a0+(a1-a0)*t); l = 6*(k/n)**.8
        for L, u in ((D, bout), (I, bout-l)): L.append((X+s*(x+cote*u*math.sin(an)), Y-(h+u*math.cos(an))))
    d = ImageDraw.Draw(im); d.polygon(D+I[::-1], fill=B.ECLAT[0]); d.line(D[n//3:], fill=B.ECLAT[1], width=2)
CHOC_ = M.grille(('....k....', '...kwk...', '.k.kwk.k.', 'kwkkwkkwk', '.kwwwwwk.', '..kwywk..', '.kwwwwwk.', 'kwkkwkkwk', '.k.kwk.k.', '...kwk...', '....k....'), dict(w=(255, 255, 255, 255), y=gam('ffd84c')[0]))
def choc(im, x, y, k):
    """l'étoile du coup : deux images, puis ses éclats"""
    if k < 2: colle(im, x, y+5, CHOC_)
    elif k < 5: [im.putpixel((round(x+math.cos(a)*(5+k*1.6)), round(y+math.sin(a)*(5+k*1.6)*.8)), (255, 255, 255, 255)) for a in (0.3, 1.5, 2.8, 4.0, 5.3)]
def encaisse(im, x, y, qui, vue, k, d, fort=1):
    """touché, il y a k images : il recule d'un coup, les yeux fermés, puis revient ; d : (dx, dy), d'où vient le coup"""
    r = (6, 7, 6, 5, 3, 1)[k]*fort if 0 <= k < 6 else 0; X, Y = round(x+d[0]*r), round(y+d[1]*r*.8); ombre(im, X, Y); c = corps(qui, vue, 0 if 0 <= k < 4 else None); im.alpha_composite(G.yeux_fermes(c) if 0 <= k < 6 and vue != 'N' else c, (X-(15 if vue == 'O' else 16), Y-36-(0 < k < 3)))
# ─── tomber, être assommé, se relever ───
@functools.lru_cache(None)
def couche(qui, s=1):
    """couché sur le dos, la tête du côté s, les yeux fermés : son image de face, tournée d'un quart"""
    return G.yeux_fermes(corps(qui, 'S')).crop((0, 6, 32, 38)).rotate(-90*s)
ETOILE = M.grille(('...k...', '..kyk..', 'kkywykk', 'kywwwyk', '.kywyk.', '.kykyk.', '.kk.kk.'), dict(y=gam('ffc83c')[0], w=gam('fff6c8')[0]))
def etoiles(im, x, y, t):
    """trois étoiles qui tournent au-dessus de la tête ; celle de derrière est plus petite"""
    for k in sorted(range(3), key=lambda k: math.sin(t/20*math.tau+k*math.tau/3)):
        a = t/20*math.tau+k*math.tau/3; u, v = round(x+math.cos(a)*9), round(y+math.sin(a)*3)
        if math.sin(a) > -.5: colle(im, u, v+3, ETOILE)
        else: [im.putpixel((u+i, v+j), c) for i, j, c in ((0, -1, N), (0, 1, N), (-1, 0, N), (1, 0, N), (0, 0, gam('ffc83c')[0]))]
CHUTE = ((3, 2, 0), (6, 6, 0), (9, 9, 1), (12, 8, 1), (15, 5, 1), (17, 1, 1), (18, 0, 1), (19, 2, 1), (19, 1, 1))      # l'avancée, la hauteur, déjà couché ?
def assomme(im, x, y, qui, vue, k, s=1, astres=True):
    """le coup de trop : il décolle, tombe sur le dos, rebondit un peu, ne bouge plus (k : images depuis le coup ; s : de quel côté il tombe)"""
    d, h, c = CHUTE[min(k, len(CHUTE)-1)]; X = round(x+s*d)
    im.alpha_composite(A.ombre().resize((26, A.ombre().height), 0) if c else A.ombre(), (X-(13 if c else 9), y-2-3*c))
    if c: im.alpha_composite(couche(qui, s), (X-16, y-22-h))
    else: im.alpha_composite(G.yeux_fermes(corps(qui, vue, 0)), (X-16, y-36-h))
    if k in (6, 7): [im.putpixel((X+i, y-1), (200, 188, 160, 255)) for i in (-15, -13, 14, 16)]
    if k > 12 and astres: etoiles(im, X+s*8, y-20, k)
BAS_ = 8      # de combien le porté descend sur les épaules
def porte(im, x, y, qui, autre, t, s=1, marche=True):
    """porter quelqu'un au cachot : couché en travers des épaules, sous la tête de celui qui le porte ; il pend un peu, au rythme des pas ; les deux visages se voient"""
    pas = (t//2) % 8 if marche else None; vue = 'E' if s > 0 else 'O'; ombre(im, x, y); h = (0, 1, 1, 0)[(t//2) % 4] if marche else 0; X = round(x)-(15 if s < 0 else 16)
    c = corps(qui, vue, pas); im.alpha_composite(c, (X, y-36)); im.alpha_composite(couche(autre, -s), (round(x)-16-s*3, y-36+BAS_-h)); a = np.array(c); a[21:] = 0; im.alpha_composite(Image.fromarray(a), (X, y-36)); P = main(qui); [colle(im, round(x)+u, y-17+BAS_-h, P) for u in ((-4, 9) if s > 0 else (-10, 3))]
# ─── donner, ramasser, crocheter, voler ───
def tend(im, x, y, qui, vue, t, objet, recoit=False, d=2):
    """tendre la main (t : 0 au repos, 1 tendue) ; l'objet est dedans, ou y arrive"""
    s = SENS[vue]; X = round(x+s*d*t); pose_(im, X, y, qui, vue, 4 if t > .6 else None); u, h = round(7+5*t), round(11+4*t); mx, my = X+s*u-(s < 0), y-h; objet and colle(im, mx+(s > 0), my+1, objet); colle(im, mx, my, main(qui)); return mx, my
PIECE = [M.grille(g, dict(a=M.OR[1], b=M.OR[2], c=M.OR[3], d=M.OR[4])) for g in (('.kkkk.', 'kbccdk', 'kbcdck', 'kabcck', 'kabbbk', '.kkkk.'), ('.kkk.', 'kbcdk', 'kbcdk', 'kabck', 'kabbk', '.kkk.'), ('kkk', 'kdk', 'kck', 'kck', 'kbk', 'kkk'))]
def piece_(im, x, y, t): colle(im, round(x), round(y), PIECE[(0, 1, 2, 1)[t % 4]])
BOURSE = M.grille(('..kk.kk..', '.kddkddk.', '..kyyyk..', '.kcddddk.', 'kbcdddedk', 'kbccddddk', 'kabbccdck', '.kaabbbk.', '..kkkkk..'), dict(zip('abcde', M.CUIR), y=M.OR[3]))
CROCHET = M.grille(('kkkkkkk..', 'kddcccckk', 'kkkkkkkck', '......kck', '.......k.'), dict(c=M.FER[2], d=M.FER[3]))
def accroupi(im, x, y, qui, vue, b=6, d=0): ombre(im, x, y); G.siege(im, round(x)+d, y, qui, vue, b=b)
# la poule : elle picore, elle marche, elle se débat
def poule(im, x, y, nom, s=1):
    o = M.POULE[nom]; b = A.ombre().resize((14, 6), 0) if nom != 'nid' else None; b is not None and im.alpha_composite(b, (round(x)-7, y-3)); colle(im, round(x), y, o if s > 0 else {(-i, j): c for (i, j), c in o.items()})
def plumes(im, x, y, t, g=3):
    """trois plumes d'or qui volent, puis retombent en se balançant"""
    r = random.Random(g)
    for k in range(4):
        a, b, n = r.uniform(-1.3, 1.3), r.uniform(1.2, 2), r.randint(18, 26)
        if 0 <= t < n: X = round(x+a*min(t, 9)*1.4+math.sin(t*.5+k)*2); Y = round(y-b*min(t, 6)*1.7+max(0, t-6)*.75); [0 <= X+i < im.width and 0 <= Y+j < im.height and im.putpixel((X+i, Y+j), c) for i, j, c in ((0, 0, M.POULE_[4]), (1, 0, M.POULE_[3]), (1, -1, M.POULE_[4]), (0, 1, M.POULE_[1]))]
if __name__ == '__main__': import vie_scenes; vie_scenes.tout()
