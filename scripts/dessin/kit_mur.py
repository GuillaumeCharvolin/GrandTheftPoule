"""La planche des murailles : chaque pièce est dessinée une fois, droite, à la taille du jeu ; une place forte n'est que leur assemblage. Jamais de mur en biais.
De grandes formes, quatre ou cinq tons, des briques suggérées par petits groupes ; un seul trait noir là où deux formes se touchent. python3 kit_mur.py → art/kit/muraille.png"""
import sys; sys.dont_write_bytecode = True
import os, random, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw
from arbres import gam
N = (0, 0, 0, 255)
P = gam('2c2430 4b404c 6e6166 948679 bcae92 e4d8b6')      # la pierre des plaines : l'ombre tire vers le violet, le jour vers le crème
OR = gam('5a3408 9c5c10 d09024 f0c048 fff0a0'); VERT = gam('0c2c18 14542c 1f7a3c 3aa454'); FER = gam('14161e 2c3240 4c566c 8490a8 c4ccd8'); TROU = gam('0c0a10')[0]
class Toile:
    def __init__(s, w, h): s.im = Image.new('RGBA', (w, h)); s.px = s.im.load(); s.w, s.h = w, h
    def p(s, x, y, c):
        if 0 <= x < s.w and 0 <= y < s.h: s.px[x, y] = c
    def r(s, x0, y0, x1, y1, c):      # bornes comprises
        for y in range(y0, y1+1):
            for x in range(x0, x1+1): s.p(x, y, c)
def groupe(t, x0, y0, x1, y1, ton, graine, combien, L=13, H=7, tons=P, plan=None):
    """des briques suggérées : quelques groupes de trois ou quatre, chacun d'un ton voisin, un filet de jour en haut, un joint dessous ; ailleurs la pierre reste unie. plan(x, y) : le ton de l'endroit"""
    r = random.Random(graine); plan = plan or (lambda x, y: ton); rangs = (y1-y0+1)//H; faits = set()
    for _ in range(combien):
        k, i = r.randrange(rangs), r.randrange(-1, (x1-x0)//L+1)
        for dk, di in r.sample(((0, 0), (0, 1), (1, 0), (1, 1), (-1, 0)), 3):
            if not 0 <= k+dk < rangs or (k+dk, i+di) in faits: continue
            faits.add((k+dk, i+di)); a = x0+(i+di)*L+((k+dk) % 2)*(L//2); b = y0+(k+dk)*H; d = r.choice((-1, 0, 0, 1))
            for y in range(b, b+H):
                for x in range(a, a+L):
                    if not (x0 <= x <= x1 and y <= y1): continue
                    c = plan(x, y); t.p(x, y, tons[max(0, c-1)] if y == b+H-1 or x == a else tons[min(len(tons)-1, c+1)] if (y == b and x > a+1) else tons[max(1, min(len(tons)-2, c+d))])
def merlon(t, x, y, w=18, h=13):
    """un merlon : le dessus au jour, la face plus sombre ; il sort du mur, donc pas de trait en bas"""
    t.r(x, y, x+w-1, y+h-1, N); t.r(x+1, y+1, x+w-2, y+5, P[4]); t.r(x+w//2, y+1, x+w-2, y+2, P[5]); t.r(x+w-4, y+3, x+w-2, y+4, P[5]); t.r(x+1, y+5, x+5, y+5, P[3]); t.r(x+1, y+6, x+w-2, y+h-1, P[3]); t.r(x+1, y+6, x+w-2, y+6, P[2]); t.r(x+1, y+7, x+3, y+h-1, P[2]); t.r(x+w-3, y+7, x+w-2, y+h-2, P[4])
def chemin_de_ronde(t, x0, x1, y0, y1, g=1):
    """le dessus du mur : de grandes dalles presque unies, l'ombre du parapet au fond"""
    t.r(x0, y0, x1, y1, P[4]); t.r(x0, y0, x1, y0+2, P[2]); t.r(x0, y0+3, x1, y0+3, P[3]); m = (y0+y1)//2+2
    for x in range(x0, x1+1):
        if (x*7+g*5) % 53 > 9: t.p(x, m, P[3])
    for i, x in enumerate(range(x0+10, x1, 32)): t.r(x, y0+4, x, m-1, P[3]); t.r(x+17, m+1, x+17, y1, P[3]); t.r(x+1, y0+5, x+9, y0+5, P[5]) if i % 2 == 0 else t.r(x+18, m+1, x+25, m+1, P[5])
HAUT_FACE = 58      # la face, des merlons au sol
def face(t, x0, x1, y0, h, g, pied=True, n=None):
    """la face du mur : le cordon clair, son ombre qui descend, la pierre unie et ses groupes de briques, le pied plus sombre"""
    t.r(x0, y0, x1, y0+3, P[4]); t.r(x0, y0+3, x1, y0+3, P[3]); t.r(x0, y0+4, x1, y0+4, P[0]); b = y0+h-1; t.r(x0, y0+5, x1, b, P[3]); plan = lambda x, y: 1 if y < y0+9 else 2 if y < y0+13+(x//9*5 % 4) else 3
    for y in range(y0+5, b+1):
        for x in range(x0, x1+1): t.p(x, y, P[plan(x, y)])
    groupe(t, x0, y0+13, x1, b-11, 3, g, n or max(2, (x1-x0)//17), plan=plan)
    if pied:
        t.r(x0, b-9, x1, b, P[2]); t.r(x0, b-9, x1, b-9, P[4]); t.r(x0, b-2, x1, b-1, P[1]); t.r(x0, b, x1, b, N)
        for i, x in enumerate(range(x0+7, x1, 21)): t.r(x, b-8, x, b-1, P[1]); t.r(x+1, b-8, x+7, b-8, P[3])
def mur(g, fente=False, w=64, n=2):
    """64 px de mur, qui se suivent sans couture : deux merlons devant, deux derrière, le chemin de ronde entre les deux"""
    t = Toile(w, 104)
    for x in range(7, w, 32): t.r(x, 0, x+17, 8, N); t.r(x+1, 1, x+16, 4, P[4]); t.r(x+9, 1, x+16, 2, P[5]); t.r(x+1, 5, x+16, 8, P[2])
    for x in range(w):
        if t.px[x, 5][3] == 0: t.p(x, 5, N); t.r(x, 6, x, 8, P[3])
    chemin_de_ronde(t, 0, w-1, 9, 34, g); t.r(0, 34, w-1, 34, P[3]); [merlon(t, x, 25) for x in range(7, w, 32)]
    for x in range(w):
        if t.px[x, 35] != N and not any(a <= x < a+18 for a in range(7, w, 32)): t.r(x, 35, x, 35, N); t.r(x, 36, x, 37, P[3])
    face(t, 0, w-1, 38, 66, g, n=n)
    if fente:
        x = w//2-1; t.r(x-4, 58, x+5, 76, P[4]); t.r(x-4, 58, x-4, 76, P[3]); t.r(x-4, 76, x+5, 76, P[2]); t.r(x-1, 60, x+2, 74, P[2]); t.r(x, 60, x+1, 74, TROU); t.r(x-2, 65, x+3, 66, TROU); t.r(x+5, 58, x+5, 74, P[5])
    return t.im
def cote():
    """32 px de mur vu d'en haut, qui part vers le fond : un merlon de chaque côté, les dalles au milieu"""
    t = Toile(46, 32); t.r(0, 0, 45, 31, N); t.r(1, 0, 44, 31, P[4]); t.r(8, 0, 9, 31, P[2]); t.r(10, 0, 11, 31, P[3])
    t.r(12, 15, 36, 15, P[3]); t.r(24, 0, 24, 14, P[3]); t.r(30, 16, 30, 31, P[3]); t.r(25, 1, 32, 1, P[5]); t.r(14, 16, 20, 16, P[5])
    for x in (0, 36):      # les merlons, vus d'en haut : le dessus clair, un peu de face vers nous
        t.r(x, 6, x+9, 25, N); t.r(x+1, 7, x+8, 20, P[4]); t.r(x+5, 7, x+8, 11, P[5]); t.r(x+8, 12, x+8, 15, P[5]); t.r(x+1, 17, x+3, 20, P[3]); t.r(x+1, 21, x+8, 24, P[2]); t.r(x+6, 21, x+8, 23, P[3])
        t.r(x+1, 0, x+8, 5, P[3]); t.r(x+1, 26, x+8, 31, P[3])
    t.r(0, 0, 0, 31, N); t.r(45, 0, 45, 31, N); t.r(9, 0, 9, 5, N); t.r(9, 26, 9, 31, N); t.r(36, 0, 36, 5, N); t.r(36, 26, 36, 31, N); return t.im
def toit(t, cx, y, r, h, tons=OR):
    """un toit pointu : quatre pans de lumière qui tournent, des rangs de tuiles marqués par un feston d'ombre ; rien d'autre"""
    larg_ = lambda u: r*(u**.86*.94+.06*u)
    for x in range(cx-r-2, cx+r+3):
        for yy in range(y, y+h+6):
            j = float(yy-y)
            for _ in range(4): u = min(1, max(0, j/(h-1))); l = max(1, larg_(u)); d = (x-cx)/l; j = yy-y-5*u*math.sqrt(max(0, 1-min(1, abs(d))**2))
            if j < 0 or j > h-1 or abs(d) > 1: continue
            k = int(j+4); rang = k//13; bas = k % 13; larg = max(5, 6+rang*1.7); feston = abs(((x-cx)/larg+rang*.5) % 1-.5)*4; v = 1 if d < -.52 else 2 if d < .02 else 3 if d < .62 else 2
            if bas >= 12-feston*1.2 and j < h-3: v -= 1
            elif bas < 2 and v == 3 and d < .45: v = 4
            t.p(x, yy, tons[max(0, v)])
    for x in range(t.w):      # le trait autour, une seule fois
        col = [q for q in range(y-2, y+h+8) if t.px[x, q][3] and t.px[x, q] in tons]
        if col: t.p(x, min(col)-1, N) if t.px[x, min(col)-1][3] == 0 else 0; t.p(x, max(col)+1, N)
    for q in range(y-2, y+h+6):
        row = [x for x in range(t.w) if t.px[x, q] in tons]
        if row: t.px[min(row)-1, q][3] == 0 and t.p(min(row)-1, q, N); t.px[max(row)+1, q][3] == 0 and t.p(max(row)+1, q, N)
    t.r(cx-2, y-7, cx+2, y+1, N); t.r(cx-1, y-6, cx+1, y, OR[3]); t.r(cx+1, y-6, cx+1, y-4, OR[4]); t.r(cx-1, y-2, cx-1, y, OR[1])
def tour(porte=False, w=74, corps=104):
    """la tour : ronde, la lumière tourne par bandes qui suivent les briques ; un collier, une fente, un pied"""
    H = 74; t = Toile(w+20, H+corps+16); cx = (w+20)//2; r = w//2-3; y0 = H-4; b = y0+corps
    def ton(x, y): d = (x-cx)/r; k = (y//8 % 2)*.09; return 1 if d < -.72+k else 2 if d < -.2+k else 3 if d < .42+k else 4 if d < .8 else 3
    def bas(x, e=6): return round(e*math.sqrt(max(0, 1-((x-cx)/(r+1))**2)))
    for x in range(cx-r-1, cx+r+2):
        for y in range(y0, b+bas(x)+1): t.p(x, y, N if abs(x-cx) > r or y == b+bas(x) else P[ton(x, y)])
    rr = random.Random(5)
    for k, i in ((3, 1), (3, 2), (4, 1), (6, 3), (7, 3), (7, 2), (9, 0), (9, 1), (10, 1), (5, 4), (8, 4), (4, 3)):      # des briques, par groupes, courbées avec la tour
        for x in range(cx-r+2+i*14+(k % 2)*7, cx-r+15+i*14+(k % 2)*7):
            if abs(x-cx) > r-2: continue
            yy = y0+k*8+bas(x, 4); v = ton(x, yy)
            t.p(x, yy, P[min(5, v+1)]); t.p(x, yy+7, P[v-1])
            if x == cx-r+2+i*14+(k % 2)*7: t.r(x, yy, x, yy+6, P[v-1])
    for x in range(cx-r-4, cx+r+5):      # le collier sous le toit, et son ombre ; puis le pied
        e = bas(x, 6) if abs(x-cx) <= r else 0; d = (x-cx)/r; v = 2 if d < -.5 else 3 if d < 0 else 4 if d < .75 else 3; Y = y0+8+e
        t.r(x, Y-9, x, Y+5, P[v]); t.p(x, Y+5, N); t.p(x, Y-1, P[max(0, v-1)]); t.p(x, Y, P[min(5, v+1)])
        if abs(x-cx) <= r: [t.p(x, Y+6+q, P[max(0, ton(x, Y)-(2 if q < 4 else 1))]) for q in range(7)]
        if abs(x-cx) in (r+4,): t.r(x, Y-9, x, Y+5, N)
        if abs(x-cx) <= r+3: Z = b-12+bas(x); k = 2 if d < -.4 else 3 if d < .35 else 4 if d < .8 else 3; t.p(x, Z-1, N if abs(x-cx) > r+1 else P[1]); [t.p(x, Z+q, P[max(0, k-(q > 7)-(q > 1 and (x-cx) % 15 == 0))]) for q in range(13)]; t.p(x, Z, P[min(5, k+1)]); t.p(x, Z+13, N)
        if abs(x-cx) == r+3: t.r(x, b-12, x, b+1, N)
    if not porte: x = cx+2; Y = y0+44; t.r(x-4, Y, x+5, Y+22, P[4]); t.r(x-4, Y, x-4, Y+22, P[2]); t.r(x-4, Y+22, x+5, Y+22, P[1]); t.r(x+5, Y, x+5, Y+21, P[5]); t.r(x-1, Y+3, x+2, Y+19, P[2]); t.r(x, Y+3, x+1, Y+19, TROU); t.r(x-2, Y+9, x+3, Y+10, TROU)
    toit(t, cx, 9, w//2+5, H-14); return t.im, cx, b+4
def banniere(t, x, y, w=15, h=44):
    """le drap du royaume, sa bande d'or, la tête du renard ; le pli prend la lumière"""
    t.r(x-3, y-3, x+w+2, y+1, N); t.r(x-2, y-2, x+w+1, y, OR[3]); t.r(x-2, y, x+w+1, y, OR[1])
    for j in range(h):
        for i in range(-1, w+1):
            pointe = j > h-8 and abs(i-(w-1)/2) < (j-h+8)*.9; hors = i in (-1, w)
            if pointe and not (j <= h-8): continue
            t.p(x+i, y+2+j, N if hors else OR[2 if i < 2 else 3] if i in (1, w-2) else VERT[1 if i < 4 else 2 if i < 9 else 3 if i < 12 else 2])
    for i in range(w):
        q = max([j for j in range(h+4) if 0 <= y+j < t.h and t.px[x+i, y+j] in VERT+OR] or [0]); t.p(x+i, y+q+1, N)
    F = ('o.......o', 'oo.....oo', 'ooo...ooo', 'ooooooooo', 'ocoooooco', 'okcoooocko'[:9], '.occkcco.', '..ockco..', '...ooo...')
    for j, l in enumerate(F):
        for i, c in enumerate(l): c != '.' and t.p(x+(w-9)//2+i, y+12+j, {'o': OR[3] if i > 3 else OR[2], 'c': OR[4], 'k': N}[c])
def porte(w=228, ouv=184):
    """la porte : un arc bas, la herse relevée dans son ombre, le chemin de ronde plus haut que le mur ; le passage reste vide, la route passe dessous"""
    H = 132; t = Toile(w, H); n = 7; x_ = lambda i: 9+i*32
    for i in range(n): x = x_(i); t.r(x, 0, x+17, 8, N); t.r(x+1, 1, x+16, 4, P[4]); t.r(x+9, 1, x+16, 2, P[5]); t.r(x+1, 5, x+16, 8, P[2])
    for x in range(w):
        if t.px[x, 5][3] == 0: t.p(x, 5, N); t.r(x, 6, x, 8, P[3])
    chemin_de_ronde(t, 0, w-1, 9, 34, 3); [merlon(t, x_(i), 25) for i in range(n)]
    for x in range(w):
        if not any(x_(i) <= x < x_(i)+18 for i in range(n)): t.p(x, 35, N); t.r(x, 36, x, 37, P[3])
    face(t, 0, w-1, 38, H-38, 7, n=9); cx = w/2-.5; R = ouv/2; ay = 88; e = 30      # l'arc : une demi-ellipse
    arc = lambda x, d=0: ay-e*math.sqrt(max(0, 1-((x-cx)/(R+d))**2))-d*.6
    for x in range(w):
        for y in range(50, H):
            a = abs(x-cx); dedans = a <= R and y >= arc(x); anneau = a <= R+9 and y >= arc(x, 9) and not dedans
            if anneau:
                ang = math.atan2(ay-y, x-cx) if y < ay else (0 if x > cx else math.pi); k = int(ang*13/math.pi) if y < ay else (y-ay)//11; bord = (ang*13/math.pi % 1 < .09) if y < ay else (y-ay) % 11 == 0; v = 4 if (k % 2 == 0) else 3; v += (y < ay and .9 < ang < 1.7 and k % 2 == 0); t.p(x, y, P[1] if bord else P[min(5, v)])
            if dedans: t.px[x, y] = (0, 0, 0, 0)
    for x in range(w):      # un seul trait : autour du passage
        for y in range(50, H-1):
            if t.px[x, y][3] and any(0 <= x+i < w and y+j < H and t.px[x+i, y+j][3] == 0 for i, j in ((1, 0), (-1, 0), (0, 1))): t.p(x, y, N)
    for x in range(int(cx-R)+1, int(cx+R)+1):      # la herse : les barreaux et leurs pointes, dans le noir de l'arc
        y0 = math.ceil(arc(x)); f = min(80, ay+4)
        for y in range(y0, f):
            c = (x-int(cx-R)) % 12; b = c in (4, 5, 6) or (y-62) % 11 < 2; pointe = y > f-6
            if pointe: c in (4, 5, 6) and abs(c-5) <= (f-1-y)//3+0 and t.p(x, y, FER[3] if c == 5 else FER[2])
            else: t.p(x, y, (FER[3] if c == 6 else FER[2] if c == 5 else FER[1]) if b else TROU)
    banniere(t, int(cx)-7, 40, h=40); return t.im
def pieces():
    T, tx, ty = tour(); T2, _, _ = tour(True)
    return {'mur': mur(3), 'mur, autre': mur(8), 'mur, uni': mur(12, n=1), 'mur, uni 2': mur(21, n=2), 'mur, fente': mur(5, True, n=1), 'côté': cote(), 'tour': T, 'tour de porte': T2, 'porte': porte()}, (tx, ty)
def ombre(I, pts, f=.62):      # pts : une forme, ou plusieurs (une seule ombre, même là où elles se recouvrent)
    """l'ombre au sol : un seul ton, un bord net"""
    from PIL import ImageDraw
    m = Image.new('L', I.size); [ImageDraw.Draw(m).polygon([tuple(map(round, p)) for p in q], fill=255) for q in (pts if isinstance(pts[0], list) else [pts])]; I.paste(Image.eval(I.convert('RGB'), lambda v: int(v*f)).convert('RGBA'), (0, 0), m)
class Place:
    """une place forte : un tracé à angles droits (les coins, dans l'ordre), une tour à chaque coin et de chaque côté de la porte, un mur droit entre deux tours. portes : (x, y) sur un mur qui nous fait face"""
    def __init__(s, coins, portes=(), sans=()): s.c, s.p, s.sans = coins, portes, sans; s.L, (s.tx, s.ty) = pieces()
    def pose(s, c):
        L = s.L; pw = L['porte'].width; n = len(s.c); r = random.Random(3); M_ = [L[k] for k in ('mur', 'mur, autre', 'mur, uni', 'mur, uni 2')]; av = [None]
        sort = lambda i: (lambda p, q, z: (q[0]-p[0])*(z[1]-q[1])-(q[1]-p[1])*(z[0]-q[0]) > 0)(s.c[i-1], s.c[i], s.c[(i+1) % n]); S_ = {s.c[i]: sort(i) for i in range(n)}      # un angle qui sort porte une tour ; un angle rentrant, rien : les deux chemins de ronde se rejoignent
        def pan(y, a, b, dos, ga, dr):      # des pièces de 64 qui se suivent, jamais deux fois la même de suite ; ga, dr : ce bout se voit
            for i, x in enumerate(range(a, b, 64)):
                im = r.choice([q for q in M_ if q is not av[0]]); av[0] = im; im = (L['mur, fente'] if not dos and i % 3 == 1 and b-x > 90 else im).copy(); w = min(64, b-x); p = im.load()
                for k, oui in ((0, ga and x == a), (w-1, dr and x+w == b)):
                    if oui: [p.__setitem__((k, q), N) for q in range(8, 104)]
                c.mets(y, lambda I, im=im.crop((0, 0, w, 104)), x=x: I.alpha_composite(im, (x, y-104)))
        O_ = []; c.mets(-999, lambda I: ombre(I, O_))
        for i in range(n):
            (xa, ya), (xb, yb) = s.c[i], s.c[(i+1) % n]
            if ya == yb:
                (a, ta), (b, tb) = sorted(((xa, S_[xa, ya]), (xb, S_[xb, yb]))); a -= 0 if ta else 23; b += 0 if tb else 23; P = sorted(x for x, y in s.p if y == ya and a < x < b); ga = not ta
                for x in P: pan(ya, a, x-pw//2, False, ga, False); a = x+pw//2; ga = False; c.mets(ya+1, lambda I, x=x, y=ya: I.alpha_composite(L['porte'], (x-pw//2, y-132))); c.mets(-998, lambda I, x=x, y=ya: ombre(I, [(x-92, y-58), (x+92, y-58), (x+92, y-14), (x-92, y+4)]))
                pan(ya, a, b, xb > xa, ga, not tb)
            else:
                # le chemin de ronde arrive à sa hauteur : il passe devant le bas de la tour du fond
                a, b = sorted((ya, yb)); h = a-(54 if S_[xa, a] else 80); K = a+9 if S_[xa, a] else a+1; O_.append([(xa-23, a-20), (xa-23, b), (xa-62, b-36), (xa-62, a-20)])
                for y in range(h, b-66, 32): im = L['côté'].crop((0, 0, 46, min(32, b-66-y))); c.mets(K, lambda I, im=im, x=xa, y=y: I.alpha_composite(im, (x-23, y)))
                if S_[xa, a]: c.mets(K+.1, lambda I, x=xa, y=h: (ombre(I, [(x-22, y), (x+22, y), (x+22, y+3), (x-22, y+3)]), ImageDraw.Draw(I).line((x-23, y-1, x+22, y-1), fill=N)))
                if not S_[xa, b]: c.mets(b+.5, lambda I, x=xa, b=b: I.alpha_composite(L['côté'].crop((9, 2, 37, 30)), (x-14, b-110)))
        for x, y in s.c:
            if S_[x, y]: O_.append([(x+6, y+11), (x-30, y+11), (x-74, y-16), (x-74, y-48), (x-34, y-56)]); c.mets(y+8, lambda I, x=x, y=y+8: I.alpha_composite(L['tour'], (x-s.tx, y-s.ty)))
        for x, y in s.p:
            for X in (x-pw//2-16, x+pw//2+16): c.mets(y+12, lambda I, X=X, y=y+12: (I.alpha_composite(L['tour de porte'], (X-s.tx, y-s.ty)), drap(I, X, y-88)))
def drap(I, x, y): t = Toile(24, 56); banniere(t, 4, 4, h=42); I.alpha_composite(t.im, (x-11, y))
def planche():
    L, _ = pieces(); W = 700; o = Image.new('RGBA', (W, 460), (60, 130, 44, 255)); x = y = 12; h = 0; ou = {}
    for n, im in L.items():
        if x+im.width > W-8: x = 12; y += h+14; h = 0
        o.alpha_composite(im, (x, y)); ou[n] = (x, y, im.width, im.height); x += im.width+14; h = max(h, im.height)
    return o.crop((0, 0, W, y+h+12)), ou
if __name__ == '__main__': o, ou = planche(); d = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'art', 'kit'); os.makedirs(d, exist_ok=True); o.save(os.path.join(d, 'muraille.png')); print(o.size, ou)
