"""L'eau dormante : un lac n'est pas un œuf vide (R, 28/12 : « ronds et naturels »). Sa rive a des anses et des pointes (`plan.rive_nat`), son bord est moins profond, par endroits large, et les nénuphars se serrent dans les anses."""
import functools, math, random
import numpy as np
from PIL import Image
FEUILLE = [(16, 44, 34), (30, 84, 44), (52, 120, 48), (92, 160, 60), (146, 196, 84)]; FLEUR = [(92, 44, 74), (206, 132, 168), (246, 206, 220), (255, 246, 240)]; COEUR = (244, 196, 72)
@functools.lru_cache(None)
def nenuphars(g):
    """une touffe : des feuilles rondes vues d'en haut, fendues, qui se chevauchent un peu ; le jour vient d'en haut à droite ; une fleur ou deux"""
    r = random.Random(g*31+5); W, H = 74, 50; a = np.zeros((H, W, 4), np.uint8); Y, X = np.mgrid[:H, :W]; F = []
    for _ in range(90):
        if len(F) >= 4+g % 5: break
        l = r.choice((5.5, 6.5, 7.5, 8.5)); x, y = r.gauss(W/2, 15), r.gauss(H/2, 8)
        if l+3 < x < W-l-3 and 8 < y < H-8 and all(math.hypot(x-c, (y-d)*1.7) > (l+m)*.86 for c, d, m, _ in F): F.append((x, y, l, r.uniform(0, 6.28)))
    F.sort(key=lambda q: q[1])
    for x, y, l, t in F:
        u, v = (X-x)/l, (Y-y)/(l*.6); d = np.hypot(u, v); ang = np.abs((np.arctan2(v, u)-t+math.pi) % (2*math.pi)-math.pi); plein = (d <= 1) & ~((ang < .34) & (d > .22)); o = np.zeros_like(plein)
        for i, j in ((0, 1), (0, -1), (1, 0), (-1, 0)): o |= np.roll(plein, (i, j), (0, 1))
        s_ = np.roll(plein | o, 2, 0) & ~(plein | o) & (a[..., 3] == 0); a[s_] = (10, 40, 62, 120); c = u*.6-v*.8; k = np.where(c > .45, 3, np.where(c < -.5, 1, 2)); nerf = plein & (np.abs(np.sin(ang*2.5)) < .16) & (d > .3) & (d < .85); k = np.where(nerf, k-1, k); k = np.where((d > .72) & (c > .62), 4, k)
        a[o & ~plein] = (*FEUILLE[0], 255); a[plein] = np.concatenate([np.array(FEUILLE)[np.clip(k, 1, 4)], np.full((H, W, 1), 255)], -1)[plein].astype(np.uint8)
    for x, y, l, _ in r.sample(F, min(len(F), (g % 3 > 0)+(g % 7 == 0))):      # la fleur : des pétales en couronne, le cœur jaune
        x, y = round(x), round(y)-3
        for j, q in enumerate((' ..#.. ', '.#3#3#.', '#23332#', '#2oo32#', '.#122#.', '  ###  ')):
            for i, c in enumerate(q):
                if c in '#123o': a[y+j-3, x+i-3] = (*(COEUR if c == 'o' else FLEUR[{'#': 0, '1': 1, '2': 2, '3': 3}[c]]), 255)
    return Image.fromarray(a), W//2, H//2
def hauts_fonds(s):
    """le bord d'un lac est moins profond : une bande claire, large de presque rien à une longueur d'homme ; on y devine le sable"""
    import plan as PL
    C = s.C; lac = C.lac & s.eau
    if not lac.any(): return
    f = PL.bruit(C.X, C.Y, 2.3, 401)*.62+PL.bruit(C.X, C.Y, .9, 402)*.38; fin = PL.bruit(C.X, C.Y, .16, 403); from pave import ecart
    d = ecart((C.lac | C.riv) & s.eau, 90); w = np.clip((f-.36)*190, 7, 74)+(fin-.5)*13; m1, m2 = lac & (d < w), lac & (d < w*.48-2); a = s.im[..., :3]
    a[m1] = (a[m1]*.72+np.array([70, 158, 168])*.28).astype(np.uint8); a[m2] = (a[m2]*.74+np.array([140, 178, 142])*.26).astype(np.uint8)
def plantes(s):
    """les nénuphars : dans les anses, là où la rive entoure l'eau"""
    import plan as PL
    from PIL import ImageFilter
    C = s.C; lac = C.lac & s.eau
    if not lac.any(): return
    from pave import ecart
    d = ecart(lac, 120); k = 8; pt = Image.fromarray(((~s.eau)*255).astype(np.uint8)).resize((s.w//k, s.h//k), Image.BOX).filter(ImageFilter.GaussianBlur(9)).resize((s.w, s.h), Image.BILINEAR); terre = np.asarray(pt)/255.
    non = PL.elargi(s.tab | C.quai, 40)
    for r, x, y in s.semis(42, 9):
        cour = 43 < C.x0+x/C.e < 57 and 9 < C.y0+y/C.e < 15.6      # le lac de la cathédrale en a un peu plus, même au large (R, 30/12)
        baie = cour and np.hypot((C.x0+x/C.e-48.35)/1.1, (C.y0+y/C.e-14.72)/.42) < 1      # au bas du lac, à gauche : « quelques nénuphars ici aussi »
        i, j = int(y), int(x)
        if not (0 <= i < s.h and 0 <= j < s.w) or not lac[i, j] or non[i, j] or not 26 < d[i, j] < (400 if baie else 118 if cour else 88): continue
        if (baie and r.random() < .6) or terre[i, j] > (.12 if cour else .34) and PL.bruit(C.X[i:i+1, j:j+1], C.Y[i:i+1, j:j+1], 1.5, 404)[0, 0] > (.5 if cour else .4): q = nenuphars(r.randint(0, 20)); s.mets(-900, lambda I, q=q, x=round(x), y=round(y): I.alpha_composite(q[0], (x-q[1], y-q[2])) if x >= q[1] and y >= q[2] else None)
if __name__ == '__main__':
    import sys
    o = Image.new('RGB', (74*7, 150), (36, 110, 146)); [o.paste(nenuphars(g)[0], (g % 7*74, g//7*50), nenuphars(g)[0]) for g in range(21)]; o.resize((o.width*2, o.height*2), 0).save(sys.argv[1])
