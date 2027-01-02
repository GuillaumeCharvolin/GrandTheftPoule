# REFUSÉ PAR GUILLAUME, NE PAS REPRENDRE : toutes ses scènes (embuscade, mariage, barque, veillée) (2/1/2027 ; `reserve.md`). Gardé seulement parce que d'autres programmes ou le plan s'en servent encore, ou pour mémoire.
"""Les moments qu'on n'a pas tous les jours : l'embuscade (la bande surgit des buissons, le marchand paie), prendre sa part au coffre, le mariage, aller pêcher en barque. Le rythme de tous les gestes : des petits mouvements qui n'avancent presque pas, puis boum.
python3 moments.py -> embuscade.gif, part.gif, mariage.gif, barque.gif ; python3 moments.py vue <png> <scène> <t,t,…>"""
import sys; sys.dont_write_bytecode = True
import functools, math, os, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paysages import *
import peche as PE
from vie_scenes import va, marche, ramasse
def saute(im, x, y, qui, vue, h, pas=4): o = A.ombre(); o = o.resize((max(8, 18-h//3), o.height), 0) if h > 5 else o; im.alpha_composite(o, (round(x)-o.width//2, y-2)); im.alpha_composite(corps(qui, vue, pas), (round(x)-(15 if vue == 'O' else 16), y-36-h))
def feuilles(im, x, y, t, g, n=14, T=A.VERT):
    """les feuilles qui sautent quand on surgit d'un buisson, puis retombent en se balançant"""
    r = random.Random(g)
    for k in range(n):
        a, b, d = r.uniform(-2, 2), r.uniform(1.4, 3.2), r.randint(14, 30)
        if 0 <= t < d:
            X = round(x+a*min(t, 8)*1.6+math.sin(t*.5+k)*1.5); Y = round(y-b*min(t, 6)*1.8+max(0, t-6)*1.5); c = (T[-1], T[-2], T[-2])[k % 3]
            for i, j, z in ((0, 0, c), (1, 0, c), (0, 1, T[1]), (1, 1, T[1])): 0 <= X+i < im.width and 0 <= Y+j < im.height and im.putpixel((X+i, Y+j), tuple(z)[:3]+(255,))
B.PORTE = V.equipe
SURSAUT = M.SURSAUT
# ─── l'embuscade ───
@functools.lru_cache(None)
def route():
    s = Lieu(28, 13); s.zone('bois', [(0, 0), (28, 0), (28, 3), (20, 4), (12, 3), (0, 4)]); s.trait('chemin', [(-1, 8), (8, 8), (16, 8), (29, 8)], 3); s.arbres(('4A', 34, 66), ('1B', 118, 54), ('4C', 214, 58), ('1C', 300, 60), ('4B', 398, 66)); s.fleurs(60, 190, 5, 3); s.fleurs(356, 184, 5, 6); return s
CACHES = ((188, 98), (262, 178))      # les deux buissons, de part et d'autre du chemin
YEUX = M.grille(('..kkkkkkkkk..', '.kssssssssk.', 'kswwksswwksk', 'kswwksswwksk', '.kssssssssk.', '..kkkkkkkk..'), dict(w=(255, 255, 255, 255), s=gam('0c2c14')[0]))
def buisson_(im, x, y, d=0, yeux=0):
    b, ox, oy = DE.buisson(var=0); im.alpha_composite(b, (x-ox+d, y-oy)); yeux and colle(im, x-6+d, y-16, YEUX)
def embuscade(t):
    """il passe ; un buisson remue, deux fois, trois fois ; boum, ils surgissent des deux côtés ; il donne sa bourse, ils filent"""
    s = route(); im = SO.terrain(np.array(s.carte)).copy(); L = list(s.L); proie, a, b = Q('ermeline_colporte'), Q('mordrec_sombrelame'), Q('fulk_ronce'); y = 138; BOUM = 84; STOP = 222; c = t-BOUM; X = -24+t*(STOP+24)/BOUM
    fuite = va(t, 206, 268); parti = va(t, 226, 300); xa, ya, xb, yb = STOP+34, y-4, STOP-36, y+6
    # les buissons : ils tremblent un peu, par à-coups ; puis ils sont vides
    for k, (x, v) in enumerate(CACHES):
        u = t-(30, 41)[k]; d = (0, 1, 0, -1)[u % 4] if 0 <= u < 50 and u % 17 < 6 else (0, 2, 0, -2, 1, -1)[c] if 0 <= c < 6 else 0; oeil = 36 <= t < BOUM and (t-36) % 26 > 2
        L.append((v, 90+k, lambda I, x=x, v=v, d=d, oeil=oeil: buisson_(I, x, v, d, oeil)))
    def vers(q, D, k, vue): u = va(c, k, k+9); x0, y0 = CACHES[q]; y0 -= 3; x1, y1 = D; return round(x0+(x1-x0)*u), round(y0+(y1-y0)*u), round(4*26*u*(1-u))
    if c >= 0:
        for q, (qui, D, k, vue) in enumerate(((b, (xb, yb), 0, 'E'), (a, (xa, ya), 2, 'O'))):
            x, v, h = vers(q, D, k, vue); av = c >= k+9
            if c < k: continue
            if fuite > 0: x, v = x+fuite*(96 if q else -84), v-round(fuite*150); L.append((v, 95, lambda I, x=x, v=v, qui=qui, vue='NE' if q else 'NO': v > 0 and marche(I, x, v, qui, vue, round(t*1.4))))
            elif q and 128 <= t < 196 and av:      # il tend la main ; la bourse y arrive
                u = va(t, 132, 138)-va(t, 184, 190); L.append((v, 95, lambda I, x=x, v=v, u=u: tend(I, x-6, v, qui, 'O', u, BOURSE if 166 <= t < 190 else None)))
            elif av: j = 1 if 100 <= t < 200 and (t-100+q*9) % 26 < 3 else 0; L.append((v, 95, lambda I, x=x, v=v, qui=qui, vue=vue, j=j, s=1 if vue == 'E' else -1: frappe(I, x+j*2*s, v, qui, vue, 0, 'outil')))
            else: L.append((v, 89 if v <= CACHES[q][1] else 95, lambda I, x=x, v=v, h=h, qui=qui, vue=vue: saute(I, x, v, qui, vue, h)))
    def lui(I):
        if c < 0: marche(I, X, y, proie, 'E', t)
        elif c < 12: saute(I, STOP, y, proie, 'E', (0, 3, 5, 6, 5, 3, 0, 0, 0, 0, 0, 0)[c], 0)
        elif c < 36: pose_(I, STOP, y, proie, ('O', 'E', 'O', 'E')[(c-12)//6])
        elif t < 196: u = va(t, 148, 158)-va(t, 172, 180); tend(I, STOP, y, proie, 'E', u, BOURSE if 144 <= t < 166 else None) if t >= 140 else pose_(I, STOP, y, proie, 'E')
        elif parti <= 0: pose_(I, STOP, y, proie, 'O' if t < 216 else 'E')
        else: x = STOP+parti*250; marche(I, x, y, proie, 'E', t)
        if 2 <= c < 20: colle(I, STOP, y-40-(2 if c < 5 else 0), SURSAUT)
    L.append((y, 94, lui)); [f(im) for _, _, f in sorted(L, key=lambda q: q[:2])]
    for (x, v), k in zip(CACHES, (0, 2)): feuilles(im, x, v-20, c-k, 5+k); [feuilles(im, x, v-26, t-e, e, 3) for e in ((34, 51, 68) if k == 0 else (45, 62, 79))]
    return im.crop((0, 30, 448, 208))
# ─── prendre sa part ───
@functools.lru_cache(None)
def coin():
    """le coin du camp où est le coffre : devant la tente, près du feu"""
    s = Lieu(17, 11, 'noire'); s.zone('herbe', [(1.2, 1.5), (15.6, 1), (17, 5), (15.8, 10), (8, 10.8), (1, 9.6), (.2, 5)]); s.arbres(('8A', 12, 66), ('8E', 262, 70)); s.bat('tente', 196, 84)
    s.mets(104, lambda I: M.feu(I, 74, 104)); s.fais(118, lambda I, x, y: I.alpha_composite(M.rends(M.souche(x, y, 8, 8), (I.width, I.height, 0, 0)), (0, 0)), 26, 118); s.fais(121, lambda I: (ombre(I, 29, 121), G.siege(I, 29, 121, Q('bertrade_houx'), 'E', b=5))); return s      # un autre attend son tour, assis
def part(t):
    """le soir, au coffre : il lève le couvercle, y prend trois poignées, compte, le referme d'un coup"""
    s = coin(); im = s.rend(); x, y, q = 132, 132, Q('garin_houlette'); ouvert = 34 <= t < 150; c = t-44; k, u = divmod(c, 30) if 0 <= c < 90 else (-1, 0); saut = {34: 2, 35: 1, 150: 2, 151: 1}.get(t, 0)
    im.alpha_composite(M.rends(M.coffre(30, 60, ouvert=int(ouvert)), (60, 70, 0, 0)), (x, y-60-saut)); ouvert and colle(im, x+30, y-13, M.PIECES_OR)
    if t < 22: marche(im, x-60+t*60/22, y, q, 'E', t)
    elif t >= 164: marche(im, x-(t-164)*2.4, y, q, 'O', t)
    else:
        bas = 5 if k >= 0 and 5 <= u < 16 else 2 if t < 36 or 144 <= t < 154 else 0; accroupi(im, x+2, y, q, 'E', b=bas) if bas else pose_(im, x+2, y, q, 'E')
        if t < 40: mx, my = x+15, y-13-(4 if t >= 34 else (0, 1)[(t//2) % 2])
        elif k >= 0:      # la main plonge, tâte, remonte pleine, la bourse avale
            mx, my = (x+21+(u//2) % 2, y-13) if 5 <= u < 13 else (x+18, y-16) if u < 18 else (x+7, y-13); plein = 13 <= u < 20
            if plein: [colle(im, mx+i, my-3+j, PIECE[0]) for i, j in ((-2, 0), (3, -1), (0, -4))]
            if 20 <= u < 23: brille(im, x+8, y-12, u-20)
        elif 134 <= t < 146: mx, my = x+13, y-18; brille(im, x+8, y-11, t-134) if t < 137 else None
        else: mx, my = (x+15, y-23) if t < 150 else (x+15, y-15)
        t >= 44 and colle(im, x+7, y-5, BOURSE); colle(im, mx, my, main(q)); 150 <= t < 153 and eclair(im, x+28, y-20, t-150)
    import nuit as NU
    return NU.nuit(im, [(74, 94, 112)], .6, lueur=False).convert('RGBA').crop((0, 8, 272, 176))
# ─── le mariage ───
PETALES = [gam(c)[0] for c in ('f4f0e4', 'f0a0b4', 'e85068', 'f8d060')]
def petales(im, x, y, cx, sol, t, g, n=9):
    """une poignée de pétales, lancée de (x, y) vers cx : elle monte, puis tombe en se balançant et reste dans l'herbe"""
    r = random.Random(g)
    for k in range(n):
        X, T_ = cx+r.uniform(-26, 26), r.uniform(9, 14); z = r.uniform(18, 30); fin = sol+r.randint(-6, 8); u = t-r.randint(0, 2)
        if u < 0: continue
        haut = y-z
        if u < T_: p = u/T_; a, b = x+(X-x)*p, y+(haut-y)*(1-(1-p)**2)
        else: v = u-T_; b = min(fin, haut+v*.95); a = X+(math.sin(v*.24+k)*4 if b < fin else math.sin((fin-haut)/.95*.24+k)*4)
        au_sol = u >= T_ and b >= fin; c = PETALES[k % 4]; o = tuple(int(e*.72) for e in c[:3])+(255,); a, b = round(a), round(b)
        for i, j, z_ in ((0, 0, c), (1, 0, c), (0, 1, o), (1, 1, o)) if not au_sol and (u//4+k) % 3 else ((0, 0, c), (1, 0, c)): 0 <= a+i < im.width and 0 <= b+j < im.height and im.putpixel((a+i, b+j), z_)
@functools.lru_cache(None)
def pre():
    """devant leur maison, au milieu des fleurs"""
    s = Lieu(17, 14); s.arbres(('1C', 26, 128), ('4A', 250, 120)); s.bat('maison', 136, 146, 1, 'plaines', 1); [s.fleurs(x, y, n, g) for x, y, n, g in ((30, 156, 6, 3), (240, 154, 6, 5), (26, 206, 5, 8), (247, 208, 5, 9))]; return s.rend()
def mariage(t):
    """il offre des fleurs, une fois, deux fois ; elle les prend, ils se donnent la main, boum, les pétales"""
    im = pre().copy(); a, b = Q('hugo_ferrand'), Q('isaure_plainval'); x, y = 117, 188; d = 38; u = va(t, 0, 30); BOUM = 96
    offre = lambda X, v, q, e: (tend(im, X, y, q, v, e, None), (lambda s, u: (colle(im, X+round(2*e)*s+s*u, y-u+5, FLEURS_), colle(im, X+round(2*e)*s+s*u-(s < 0), y-u, main(q))))(1 if v == 'E' else -1, round(9+4*e)))
    if t < 30: marche(im, x-50+50*u, y, a, 'E', t); pose_(im, x+d, y, b, 'O')
    elif t < 78:
        c = t-30; e = va(c % 16, 1, 5)-(va(c % 16, 9, 13) if c < 32 else 0); offre(x, 'E', a, e); pose_(im, x+d, y, b, 'O')
    elif t < BOUM: e = 1-va(t, 84, 90); tend(im, x, y, a, 'E', e, None); offre(x+d, 'O', b, va(t, 78, 82)-va(t, 84, 90))
    else:
        e = va(t, BOUM-4, BOUM); r = 6; X, Z = x+r, x+d-r; h = (0, 2, 3, 3, 2, 0)[t-BOUM] if t-BOUM < 6 else 0
        for q, v, z in ((X, 'E', a), (Z, 'O', b)): ombre(im, q, y); im.alpha_composite(corps(z, v), (q-(15 if v == 'O' else 16), y-36-h))
        colle(im, Z+7, y-3-h, FLEURS_); colle(im, Z+7, y-8-h, main(b)); m = (X+Z)//2; colle(im, m-2, y-11-h, main(a)); colle(im, m+1, y-11-h, main(b)); BOUM <= t < BOUM+3 and brille(im, m, y-24, t-BOUM)
    for k, (i, X_, v) in enumerate((('raoul_gerbier', 59, 'E'), ('odon_farinier', 215, 'O'))):      # deux amis jettent les pétales, par poignées
        z = Q(i); c = t-BOUM; s = 1 if v == 'E' else -1; g = (c+k*5) % 20 if 0 <= c < 90 else -1; pose_(im, X_, y+4, z, v)
        if g >= 0: mx, my = X_+s*(9 if g < 6 else 11), y+4-(12 if g < 6 else 22); colle(im, mx-(s < 0), my, main(z))
    for k, X_, s in ((0, 59, 1), (1, 215, -1)): [petales(im, X_+s*11, y-20, 136, y+4, t-BOUM+k*5-20*e-6, 10*k+e) for e in range(5)]
    return im
FLEURS_ = M.grille(('...krk.kwk...', '..krrrkwywk..', '.kbkrkykwk...', 'kbybkrrrkkrk.', '.kbkkgrgkrrrk', '..kgkgggkkrk.', '...kgggggkk..', '....kgggk....', '....kccck....', '.....kgk.....', '.....kkk.....'), dict(r=gam('d8384c')[0], w=gam('f4f0e4')[0], y=gam('f0b838')[0], b=gam('5878d8')[0], g=gam('4c8c34')[0], c=gam('e8dcb8')[0]))
# ─── la barque ───
def pagaie(x, y, an, L=31, haut=5):
    """la pagaie, de la main du bas (x, y) : an, son angle (0 : la pale en bas) ; la pale au bout"""
    a = math.radians(an); dx, dy = math.sin(a), math.cos(a); S = {}
    for i in range(-40, 41):
        for j in range(-40, 41):
            u, v = i*dx+j*dy, abs(i*dy-j*dx)
            if -haut-4 <= u <= L-13 and v <= .9: S[x+i, y+j] = CHENE[3 if (i*dy-j*dx) < 0 else 2]
            elif L-13 < u <= L-2 and v <= min(2.6, 1+(u-L+13)*.6): S[x+i, y+j] = CHENE[4 if (i*dy-j*dx) < 0 else 3]
    O_ = {(i+p, j+q): N for i, j in S for p, q in ((1, 0), (-1, 0), (0, 1), (0, -1)) if (i+p, j+q) not in S}; return {**O_, **S}, (round(x-dx*haut), round(y-dy*haut))
COUPS = 26      # un coup de pagaie, en images
def barque(t):
    """trois coups de pagaie, elle glisse ; il lance sa ligne : deux touches pour rien, puis boum"""
    w, h, m = 250, 112, 50; im = eau_(w+2*m, h+2*m).copy(); q = Q('jopic_ecaille'); n = 3; T0 = COUPS*3+12; R = 86; y = m+78
    def av(t): return sum(R/3*(va(t-k*COUPS, 8, 30)**.6 if t > k*COUPS+8 else 0) for k in range(3))
    bx = m+46+round(av(t)); fin = T0+PE.duree(n); p = t >= T0; b, ox, oy = coque_(); px, py = bx-9, y-19
    if p: PE.SOL_ = (-10, 1); PE.dessous(im, px, py, 1, min(t, fin-1)-T0, n)
    else: PE.banc(im, m+46+R-9+PE.PAS, py+3, 2, 1)
    v = av(t)-av(t-1)
    if v > .3: [im.putpixel((round(bx-34-k*7-(t*3+k*5) % 9), y-10+j+(k % 2)*3), PE.EAU[4 if k < 2 else 3]) for k in range(4) for j in (-8, 6)]
    im.alpha_composite(b, (bx-ox, y-oy))
    def a_bord(f):      # son ombre reste au fond de la barque
        o = Image.new('RGBA', im.size); f(o); a = np.array(o); a[py+1:][(a[py+1:, :, 3] > 0) & (a[py+1:, :, 3] < 255)] = 0; im.alpha_composite(Image.fromarray(a))
    if p: a_bord(lambda o: PE.geste(o, px, py, 1, t-T0, n, q)); return im.crop((m, m, m+w, m+h))
    c = t % COUPS if t < COUPS*3 else 0; an = (-36 if c < 6 else -36+(c-6)*7 if c < 14 else 20 if c < 16 else 20-(c-16)*5.6); lev = 0 if 5 <= c < 15 else 7 if c > 17 or c < 3 else 4; av_ = (0, 1)[6 <= c < 14]
    a_bord(lambda o: (ombre(o, px, py), o.alpha_composite(corps(q, 'E', 4 if c < 8 else None), (px-16+(2 if c < 8 else 0 if c < 14 else -1), py-36+(1 if 6 <= c < 12 else 0))))); hx_, hy_ = px+12+round(-an*.08), py-6-lev; P_, haut = pagaie(hx_, hy_, -an); mouil = y-2
    if t < COUPS*3:
        for (i, j), z in P_.items():
            if j <= mouil: im.putpixel((i, j), z)
        colle(im, hx_, hy_, main(q)); colle(im, haut[0], haut[1], main(q))
        bout = (round(hx_+math.sin(math.radians(-an))*24), y-1); 5 <= c < 15 and PE.rond(im, *bout, 3+(c % 4)); PE.gouttes(im, bout[0], y-3, c-5, 7, 1.5, t//COUPS); PE.gouttes(im, bout[0]-2, y-3, c-14, 6, 1.7, 4+t//COUPS)
    return im.crop((m, m, m+w, m+h))
# ─── la veillée ───
RONDIN = gam('2c1a10 5a3418 7e4c24 a46c38 cc9858'); FX, FY, CX = 136, 116, 80
@functools.lru_cache(None)
def camp():
    s = Lieu(17, 13, 'noire'); s.zone('herbe', [(1.5, 1), (15.5, .6), (17, 5), (16, 11.6), (9, 12.6), (1.6, 11.8), (.4, 6)]); s.arbres(('8A', 14, 58), ('8F', 258, 54), ('8E', 8, 128), ('8B', 266, 142)); s.bat('tente', 56, 66); s.bat('tente', 216, 62)
    bois = lambda x0, x1, y: (lambda I: I.alpha_composite(M.rends([M.rondin(x0, x1, y-4, 4, 4.4, RONDIN, 'bois', g=1)], (I.width, I.height, 0, 0)), (0, 0)))
    for x, y in ((CX-5, FY+2), (189, FY+2)): s.fais(y-3, lambda I, x, y: I.alpha_composite(M.rends(M.souche(x, y+1, 8, 8), (I.width, I.height, 0, 0)), (0, 0)), x, y)
    s.mets(FY-25, bois(100, 172, FY-25)); s.mets(FY+38, bois(108, 164, FY+38)); s.mets(FY, lambda I: M.feu(I, FX, FY)); return s
BROCHE = {k: M.grille(('.kkk..kkk..kkk.......', 'kaaakkaaakkaaak.....k' if k else 'kbbbkkbbbkkbbbk.....k', 'kbbbwkbbbwkbbbwwwwwww' if k else 'kaaawkaaawkaaawwwwwww', 'kccckkccckkccck.....k', '.kkk..kkk..kkk.......'), dict(a=gam('f0a860')[0], b=gam('b8683c')[0], c=gam('7c3c24')[0], w=gam('d8b070')[0])) for k in (0, 1)}
def chope(im, x, y, qui, s, pose, d=0, e=0):
    a, z, vide = {'genou': (10, 5, 0), 'boit': (10, 9, 0), 'haut': (10, 20, 0), 'sec': (12, 14, 1), 'vide': (10, 5, 2)}[pose]; o = (M.CHOPE, M.CHOPE_PENCHEE, M.CHOPE_VIDE)[vide]; X, Y = x+s*(a+e), y-z+d; r = -s if e else s      # e : de profil ; l'anse est de son côté, et sa main avec
    colle(im, X, Y, {(r*p, q): c for (p, q), c in o.items()}); m, n = (0, -4) if vide == 1 else (3, -4); colle(im, X+(m if r > 0 else -m-1), Y+n, main(qui))
TRINQUE = 196
def veillee(t):
    """le soir au camp : le chef raconte (la poule aux œufs d'or), on boit à petites gorgées, un autre tourne sa brochette ; boum, on trinque tous ensemble, cul sec"""
    s = camp(); im = SO.terrain(np.array(s.carte)).copy(); L = list(s.L); chef, a, b, c, d = Q('renaud_brisebois'), Q('mordrec_sombrelame'), Q('bertrade_houx'), Q('fulk_ronce'), Q('odilon_fourre'); u = t-TRINQUE
    def boit(k):      # deux fois trois petites gorgées, puis tous ensemble
        v = (t-k) % 88
        if u < -12+k//9: return ('boit', (v//5) % 2) if 14 <= v < 44 and t < TRINQUE-30 else ('genou', 0)
        return ('haut', 5) if u < -2 else ('haut', -3) if u < 6 else ('haut', 0) if u < 12 else ('sec', (u//5) % 2) if u < 40 else ('vide', 1 if u < 42 else 0)
    def assis(x, y, qui, vue, sens, k): 
        def f(I):
            h = 1 if -2 <= u < 4 else 0; p, j = boit(k); G.assis(I, x, y, qui, 'N', 6+h) if vue == 'N' else (ombre(I, x, y), G.siege(I, x, y-h, qui, vue, b=5)); chope(I, x, y-(5 if vue == 'N' else 0), qui, sens, p, j)      # de dos, le rondin est sous lui
        return f
    L += [(FY-21, 90, assis(114, FY-21, a, 'S', -1, 6)), (FY-21, 91, assis(160, FY-21, b, 'S', 1, 30)), (FY+39, 90, assis(FX-4, FY+38, d, 'N', 1, 18))]
    def raconte(I):      # sa main libre ponctue ce qu'il dit, à petits coups ; l'autre tient sa chope
        ombre(I, CX, FY+2); G.siege(I, CX, FY+2-(1 if -2 <= u < 4 else 0), chef, 'E', b=5); p, j = boit(0) if u >= -12 else ('genou', 0); chope(I, CX, FY+2, chef, 1, p, j, 2)
        if 10 <= t < TRINQUE-24: colle(I, CX+13, FY-17-(0, 2, 0, 0, 3, 0, 0, 0)[(t//5) % 8], main(chef))
    def grille_(I):      # il tourne sa brochette au-dessus du feu ; il la goûte, trois petits coups de dent
        x, y = 184, FY+2; ombre(I, x, y); G.siege(I, x, y-(1 if -2 <= u < 4 else 0), c, 'O', b=5); g = va(t, 118, 126)-va(t, 158, 166)
        if u >= -12: p, j = boit(12); chope(I, x, y, c, -1, p, j, 2); return
        X, Y = round(x-32+g*12), round(y-14+g*2); colle(I, X, Y+(1 if 130 <= t < 156 and (t//4) % 2 else 0), BROCHE[(t//18) % 2]); colle(I, X+10, Y, main(c))
        for e in (131, 139, 147): G.eclats(I, x-13, y-12, y, t-e, 4, .6, e, gam('f0a860 b8683c d8b070'))
    L += [(FY+2, 90, raconte), (FY+2, 91, grille_)]; [f(im) for _, _, f in sorted(L, key=lambda q: q[:2])]
    for x, y, k in ((114-10, FY-21, 0), (160+10, FY-21, 1), (CX+12, FY+2, 2), (184-12, FY+2, 3), (FX+6, FY+34, 4)): G.eclats(im, x, y-28, y, u+2, 9, .9, k, (M.MOUSSE[3], M.MOUSSE[2], M.MOUSSE[4]))
    import nuit as NU, ecran as EC
    im = NU.nuit(im, [(FX, FY-10, 118)], .95, lueur=False).convert('RGBA')
    if 14 <= t < TRINQUE-26: EC.bulle(im, CX, FY-27, '', poule_())
    return im.crop((0, 14, 272, 182))
@functools.lru_cache(None)
def poule_(): p = M.POULE['nid']; x0, y0 = min(a for a, _ in p), min(b for _, b in p); i = Image.new('RGBA', (max(a for a, _ in p)-x0+1, max(b for _, b in p)-y0+1)); [i.putpixel((a-x0, b-y0), tuple(q)) for (a, b), q in p.items()]; return i
@functools.lru_cache(None)
def eau_(w, h): return PE.eau(w, h, 4)
@functools.lru_cache(None)
def coque_(): return FL.barque(1, var=0)
SCENES = {'embuscade': (embuscade, 306), 'part': (part, 196), 'mariage': (mariage, 200), 'barque': (barque, 0), 'veillee': (veillee, 270)}
def duree(nom): return SCENES[nom][1] or COUPS*3+12+PE.duree(3)
def tout(noms, K=3):
    for nom in noms: f = SCENES[nom][0]; O.gif(nom+'.gif', [(lambda a: a.resize((a.width*K, a.height*K), 0))(f(t)) for t in range(duree(nom))], 50)
if __name__ == '__main__':
    v = sys.argv[1:]
    if v[:1] == ['vue']: f = SCENES[v[2]][0]; I = [f(int(t)) for t in v[3].split(',')]; k = int(v[4]) if len(v) > 4 else 3; c = int(v[5]) if len(v) > 5 else 2; W = Image.new('RGB', ((I[0].width*k+6)*c, (I[0].height*k+6)*((len(I)+c-1)//c))); [W.paste(a.resize((a.width*k, a.height*k), 0).convert('RGB'), (i % c*(a.width*k+6), i//c*(a.height*k+6))) for i, a in enumerate(I)]; W.save(v[1])
    else: tout(v or SCENES)
