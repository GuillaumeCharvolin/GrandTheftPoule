"""Donner un peu de vie aux endroits vides de l'île : des essais en place, à choisir avec l'utilisateur (2/1/2027). Le plan et `monde.py` ne changent pas.
    python3 vie_ile.py <lieu> <png avec> [<png sans>]      ·      python3 vie_ile.py carte <png>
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
 'bataille': ((83.2, 36.9, 89.2, 41.5), [('r', 'autel', 86.5, 39.0), ('a', 7, 86.5, 39.16)]+[('t', f, x, y) for f, x, y in (('montagnes', 85.72, 39.3), ('plaines', 86.06, 39.45), ('port', 85.72, 39.75), ('plaines', 86.94, 39.45), ('port', 87.28, 39.3), ('montagnes', 87.28, 39.75))]+[('e', '', x, y) for x, y in ((85.42, 39.02), (85.98, 38.78), (87.1, 38.62), (87.62, 39.08), (86.05, 40.02), (86.8, 39.86), (85.35, 39.95))]),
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
def rend(n, avec=True):
    c, L = ILE[n]; g = M.Lieu.__dict__.get('guets') or M.Coin.guets
    if avec: M.Coin.guets = lambda s, ok, at: (g(s, ok, at), pose(s, L))[0]
    try: return M.lieu(*c).rend().convert('RGB')
    finally: M.Coin.guets = g
if __name__ == '__main__':
    n, *F = sys.argv[1:]
    if n == 'carte':      # le plan de l'île, réduit, et un numéro par lieu
        from PIL import Image, ImageDraw, ImageFont; im = Image.open(os.path.join(RE.ART, 'plan/ile.png')).convert('RGB'); d = ImageDraw.Draw(im); f = ImageFont.load_default(34)
        for k, (c, L) in enumerate(ILE.values()):
            x, y = (sum(c[::2])/2-10)*20, (sum(c[1::2])/2+5)*20; r = 27; d.ellipse((x-r, y-r, x+r, y+r), fill=(20, 16, 24)); d.ellipse((x-r+4, y-r+4, x+r-4, y+r-4), fill=(255, 214, 64)); d.text((x, y), str(k+1), (20, 16, 24), font=f, anchor='mm')
        im.save(F[0]); raise SystemExit
    for f, a in zip(F, (True, False)): rend(n, a).save(f)
