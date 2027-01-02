"""Donner un peu de vie aux endroits vides de l'île : sept décors validés (2/1/2027), posés par `monde.py` (`decors`), et les dix-neuf butins cachés (`BUTINS`, places validées).
    python3 vie_ile.py <butin> <png>   ·   vie_ile.py carte <png>   ·   vie_ile.py places (rien dans l'eau, sur une route ou une paroi)
Tout vient de la réserve (`reserve.prends`) et de `village_abandonne.piece`."""
import sys; sys.dont_write_bytecode = True
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
_a = sys.argv; sys.argv = _a[:1]
import monde as M, village_abandonne as VA, debris as DB, reserve as RE
sys.argv = _a
import functools
@functools.lru_cache(None)
def objet(n): return RE.prends(n).convert('RGBA')
# lieu : (le cadre montré, ce qu'on y pose) ; r : une ruine, o : une pièce de la réserve (le milieu de son pied), e : une épée plantée, d : un éboulis
ILE = {
 'lac': ((52.2, 36, 58.2, 40.6), [('r', 'tour', 55.05, 38.72), ('d', ('pierre', 'petit', 21, None, -1), 54.62, 38.98), ('o', 'la barque, vers le sud', 55.78, 40.08)]),
 'arrivee': ((79, 67.9, 85, 72.5), [('r', 'renard', 81.68, 70.35), ('o', 'le puits, palier 1', 82.44, 71.05)]),
 'lande': ((36.4, 48.9, 42.9, 53.5), [('r', 'h3', 38.55, 50.75), ('r', 'h2', 39.55, 51.1), ('d', ('bois', 'petit', 11, None, 1), 39.1, 51.35)]),
 'colline': ((34.2, 28.3, 40.2, 32.9), [('o', "des marchandises : le bois", 36.9, 30.2)]+[('o', 'la souche', x, y) for x, y in ((36.1, 30.7), (36.45, 31.0), (37.85, 30.3), (37.45, 29.65), (37.95, 30.95))]+[('o', 'le rondin', 37.0, 30.38), ('o', 'le rondin', 37.07, 30.45), ('o', 'la bûche', 36.45, 30.45), ('o', 'la branche', 37.45, 31.0)]),
 'ferme': ((70.2, 38.4, 76.2, 43), [('r', 'ours', 74.25, 41.0), ('r', 'remise', 73.35, 41.35), ('d', ('bois', 'petit', 17, None, -1), 74.0, 41.65)]),
 'halte': ((63.2, 49.6, 69.2, 54.2), [('o', 'la charrette et ses sacs', 65.3, 51.75), ('b', 'feu', 65.85, 52.2), ('o', 'la bûche', 65.55, 52.2), ('o', 'la bûche', 66.15, 52.2), ('o', 'des marchandises : la farine', 64.72, 52.0)]),
 'cote': ((50.4, 81.6, 56.4, 86.2), [('o', 'la barque, vers le sud', 54.35, 86.02), ('o', 'des marchandises : le poisson qui sèche', 53.4, 84.95), ('b', 'feu', 52.32, 85.06), ('o', 'la bûche', 51.98, 85.14), ('o', 'des marchandises : le poisson', 52.84, 84.97)]),
}
def pose(s, L):
    Q = lambda a, b: tuple(map(round, s.P(a, b))); R = s.pied_roc
    def vide(x0, y0, x1, y1): R[max(0, y0):max(0, y1), max(0, x0):max(0, x1)] = True
    for t, n, a, b in L:
        x, y = Q(a, b)
        if t == 'r': p = VA.piece(n); s.image(p[0], x, y, *p[1:]); l = 110 if n == 'renard' else 95; vide(x-l, y-195, x+l, y+120)
        elif t == 'b': s.bat(n, x, y, 1, 'hors'); vide(x-44, y-40, x+44, y+50)
        elif t in 'ot': i = objet(n) if t == 'o' else __import__('dehors').tombe(1, n)[0]; i = i.crop(i.getbbox()); s.image(i, x, y, i.width//2, i.height-4); vide(x-i.width//2-14, y-i.height-6, x+i.width//2+14, y+70)
        elif t == 'a': [s.mets(-8000, lambda I, k=k, q=q, x=x, y=y: VA.vieille_dalle(I, x-19+q*20, y+k*13, 18, 11, k*2+q)) for k in range(n) for q in (0, 1) if VA.hache(k, q, 9) > .22]; vide(x-30, y, x+30, y+n*13+20)
        elif t == 'd': i = DB.eboulis(*n[:3], n[3] or 'plaines', n[4]); s.image(i[0], x, y, *i[1:]); vide(x-60, y-50, x+60, y+60)
        else: s.mets(y, lambda I, x=x, y=y: VA.epee(I, x, y)); vide(x-16, y-34, x+16, y+50)
# les butins cachés : lieu : (la cachette, x, y) ; les deux cloches sont déjà posées par `village_abandonne`. Jamais une tombe, ni un coffre (ils servent au jeu) ; jamais sur une route, ni dans l'eau
BUTINS = {
 'village': ('cloche', 62.92, 37.92), 'hameau': ('cloche', 95.42, 31.38),
 'maison': ('ruine', 80.88, 69.8, 'cheminée'), 'lande': ('ruine', 37.95, 51.6, 'ruine'),
 'ferme': ('epouvantail', 74.95, 41.85), 'champs': ('epouvantail', 76.6, 53.6),
 'arrivee': ('barrique', 84.9, 78.6), 'ouest': ('barrique', 17.62, 44.0), 'gorges': ('barrique', 77.2, 25.65), 'phare': ('barrique', 34.35, 81.4),
 'lac': ('barque', 50.28, 39.75), 'etang': ('barque', 23.35, 46.45), 'marais': ('tronc', 43.12, 60.32),
 'bois': ('tronc', 66.8, 60.6), 'noire': ('tronc', 41.7, 78.75), 'colline': ('tronc', 33.0, 31.0),
 'carriere': ('wagonnet', 69.0, 8.5), 'dun': ('wagonnet', 57.35, 31.42), 'alpages': ('wagonnet', 26.6, 13.2),
}
CAMPS = dict(lac=(43.2, 38.7), massif=(61.8, 31.6), foret=(55.2, 76.4))      # le feu de chaque camp (`plan.OBJETS`)
def bande(a, b):
    """la marque d'une cachette : celle du camp de bandits le plus proche (R, 2/1/2027)"""
    return min(CAMPS, key=lambda c: (CAMPS[c][0]-a)**2+(CAMPS[c][1]-b)**2)
def butin(s, n, etat=0):
    import tresors as TR; k, a, b, *mur = BUTINS[n]; x, y = map(round, s.P(a, b))
    if k == 'cloche' or not (-120 < x < s.w+120 and -40 < y < s.h+120): return
    t = TR.cache_de(k, etat, bande(a, b), **(dict(pays=mur[0]) if mur else {})); s.image(t[0], x, y, *t[1:]); s.pied_roc[max(0, y-84):max(0, y+115), max(0, x-62):max(0, x+62)] = True
def decors(s):
    """les sept décors et les butins, validés, dans ce coin de l'île (`monde.guets` l'appelle)"""
    x0, y0, x1, y1 = s.cadre
    for c, L in ILE.values():
        if c[0] < x1+1 and c[2] > x0-1 and c[1] < y1+1 and c[3] > y0-1: pose(s, L)
    for n in BUTINS: butin(s, n)
def rend(n, r=(1.7, 1.45)):
    """un butin dans son lieu"""
    a, b = BUTINS[n][1:3]; return M.lieu(a-r[0], b-r[1]-.2, a+r[0], b+r[1]-.2).rend().convert('RGB')
if __name__ == '__main__':
    n, *F = sys.argv[1:]
    if n == 'carte':      # le plan de l'île et un numéro par butin ; bleu : le lac, gris : le Pays de Dun, vert : la forêt
        from PIL import Image, ImageDraw, ImageFont; im = Image.open(os.path.join(RE.ART, 'plan/ile.png')).convert('RGB'); d = ImageDraw.Draw(im); f = ImageFont.load_default(30)
        for k, (_, a, b, *_) in enumerate(BUTINS.values()):
            x, y = (a-10)*20, (b+5)*20; r = 23; d.ellipse((x-r, y-r, x+r, y+r), fill=(20, 16, 24)); d.ellipse((x-r+4, y-r+4, x+r-4, y+r-4), fill=dict(lac=(120, 190, 255), massif=(214, 206, 196), foret=(140, 220, 110))[bande(a, b)]); d.text((x, y), str(k+1), (20, 16, 24), font=f, anchor='mm')
        im.save(F[0])
    elif n == 'places':
        C = M.PL.Champ(10, -5, 111, 87, 20); [print(k, t, a, b, bande(a, b), [q for q in ('eau', 'lac', 'riv', 'paroi', 'toutes', 'place') if getattr(C, q)[int((b+5)*20)-2:int((b+5)*20)+3, int((a-10)*20)-5:int((a-10)*20)+6].any()]) for k, (t, a, b, *_) in BUTINS.items()]
    else: rend(n).save(F[0])
