"""Le vieil outil (27/12) : chacun en a un, toujours le même ; il ne s'use plus, ne se vend pas et ne se vole pas. On le ressort quand le bon a cassé.
python3 vieil_outil.py -> art/gestes/vieil-outil.png (les quatre outils de chaque métier qui récolte), vieil-outil.gif (le même arbre, trois haches)"""
from base import art_
import sys; sys.dont_write_bytecode = True
import os
import outils as O, arbres as A, bucheron as B, chute as C
from PIL import Image
METIERS = (('bûcheron', 'plaines', 'hache', 'hache'), ('carrier', 'montagnes', 'pioche', 'pioche'), ('mineur', 'port', 'bêche', 'bêche'), ('fermier', 'plaines', 'faux', 'faux'), ('herboriste', 'port', 'serpe', 'serpe'), ('berger', 'montagnes', 'houlette', 'houlette'), ('pêcheur', 'port', 'canne', 'canne'))
PALIERS = ((0, 'vieil outil'), (1, 'bois'), (2, 'pierre'), (3, 'fer'))
COUPS = {0: 8, 1: 4, 3: 2}      # deux fois moins vite que le bois, quatre fois moins que le fer (`palier` dans reglages.ts : 0,5 1 1,5 2) ; à régler avec le métier
def planche():
    K = 4; l, h, g = 58, 62, 54; im = A.herbe(g+l*len(METIERS), 12+h*4); T = [(g+l*c+l//2, 1, m[3], 24) for c, m in enumerate(METIERS)]
    for r, (p, nom) in enumerate(PALIERS):
        T.append((g//2, 12+h*r+30, nom, 24))
        for c, (me, ou, objet, _) in enumerate(METIERS): t = O.tient(me, ou, objet, 'E', p); im.alpha_composite(A.ombre(), (g+l*c+15, 12+h*r+46)); im.alpha_composite(t.crop((18, 4, 18+l, 4+h)), (g+l*c, 12+h*r))
    im = im.resize((im.width*K, im.height*K), 0); A.ecrit(im, T, K); im.convert('RGB').save(art_('vieil-outil.png'))
def film():
    """le même chêne, le même geste : seul le nombre de coups change"""
    L = len(B.COUP); l = 190; larg = l*3; fond = A.herbe(larg, C.HAUT); F = []; n_max = max(COUPS.values()); total = 5+n_max*L+(C.BUCHES+18-C.DEBUT)
    for i in range(total):
        im = fond.copy(); T = []
        for k, (p, n) in enumerate(COUPS.items()):
            x, s, c = k*l+66, 1, '1A'; fin = 5+n*L-(L-B.IMPACT)+6; j = (i-5)//L; t = (i-5) % L if i >= 5 else 0; coups = max(0, min(n, (i-5-B.IMPACT)//L+1)); e = (i-5-B.IMPACT) % L if coups else 99
            if i < fin: a = C.image(c, s, entaille=round(coups*8/n), secoue=s*(2, -1.4, 1, -.6, 0)[e] if e < 5 and i >= 5+B.IMPACT else 0)
            else: a = C.etape(c, s, min(C.TOTAL-1, C.DEBUT+i-fin))
            nom = 'prêt' if i < 5 else B.COUP[t] if j < n else 'sort' if j == n and t < 3 else 'prêt'; ux = x+B.place(c, s)
            im.alpha_composite(a, (max(0, x-C.X0), 0), (max(0, C.X0-x), 0, min(C.LARGE, larg-x+C.X0), C.HAUT)); im.alpha_composite(A.ombre(), (ux-9, C.SOL-1)); im.alpha_composite(B.pose(nom, s, palier=p), (max(0, ux-B.X0), C.SOL+1-B.SOL), (max(0, B.X0-ux), 0))
            for m in range(n): B.copeaux(im, ux+s*(B.portee()-4), C.SOL-14, s, i-5-B.IMPACT-m*L, m)
            T.append((x+22, C.SOL+13, f"{dict(PALIERS)[p]} : {coups} coup{'s' if coups > 1 else ''}", 16))
        im = im.resize((larg*2, C.HAUT*2), 0); A.ecrit(im, T, 2); F.append(im)
    return F
if __name__ == '__main__': planche(); F = film(); print(len(F), F[0].size); O.gif('vieil-outil.gif', F, 50)
