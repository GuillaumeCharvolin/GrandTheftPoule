"""Les tenues choisies, pixel par pixel, dans les 8 directions et les 9 poses, comparées au corps nu : python3 scripts/dessin/verif_tenues.py
sans trait : une couleur touche le vide ; noir seul : un point noir au milieu du tissu, qui n'est pas sur le corps nu ; trou : un point vide fermé, au-dessus des jambes."""
import sys; sys.dont_write_bytecode = True
import json
import tenues8 as T8, lambda_ as L, ile_tetes as I
N = (0, 0, 0, 255)
def bilan(im):
    p = im.load(); r = {'sans trait': set(), 'trou': set(), 'noir seul': set()}
    for y in range(21, 38):
        for x in range(2, 30):
            v = [p[x+a, y+b] for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))]
            if p[x, y][3] and p[x, y] != N and any(not c[3] for c in v): r['sans trait'].add((x-16, y))
            if not p[x, y][3] and all(c[3] for c in v) and y < 31: r['trou'].add((x-16, y))
            if p[x, y] == N and all(c[3] and c != N for c in v) and y > 25: r['noir seul'].add((x-16, y))
    return r
if __name__ == '__main__':
    tt = json.load(open(I.FIC)); g = I.gens(); mal = 0
    for me, n in [(me, n) for me in T8.CHOIX for n in ([T8.RETENUES[me]] if me in T8.RETENUES else range(len(T8.VARIANTES[me])))]:      # toutes les propositions, tant que rien n'est choisi
        x = next(k for k in g if k['id'] == T8.QUI[me]); k = I.dessin(x, tt[x['id']])
        for d in L.DIRS:
            for i in range(9):
                po = (0, None) if i == 0 else (i-1, 'V1'); L.rendu('A'); nu = bilan(L.perso('2', d, *po, nu=True)); b = bilan(T8.habille(me, n, x['royaume'], d, *po, tete=k))
                for c, l in b.items():
                    l = l if c == 'trou' else l-nu[c]
                    if l: mal += 1; print(me, n, d, i, c, sorted(l))
    print('défauts :', mal)
