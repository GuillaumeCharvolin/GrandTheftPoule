"""Une porte dans un mur qu'on voit par la tranche (R, 30/12 : « tu as du mal à gérer cet angle »). Bâtie en volume, jamais une image collée : le dessus du linteau, le montant de devant, et ce qui sort du mur (la marche, l'escalier de profil, le battant ouvert, l'auvent)."""
import numpy as np
from cathedrale import pave, taille, groupe, pose_tampon, CREME, SOMBRE, TUILE, MR
CH, FO = MR.CHENE, MR.FONCE
def pierre(*b, dt=1): return pave(*b, CREME, 'maconne', h=6, l=13, g=groupe(), dt=dt)
def bois(*b, m=None): return pave(*b, m or CH, 'uni', g=groupe(), dt=1)
def cadre(x, v, z, w=11, h=30, e=6, m=pierre, j=3, l=5, d=4):
    """les deux montants et le linteau, plus large qu'eux d'un bon débord (sinon le tout se lit comme un tuyau) ; w : la largeur de l'ouverture (elle s'enfonce dans l'image), e : ce qui dépasse du mur"""
    a, b = v-w/2, v+w/2; H = CREME if m is pierre else CH; return [m(x, x+e, a-j, a, z, z+h), m(x, x+e, b, b+j, z, z+h), pave(x, x+e+d, a-j-1, b+j+1, z+h, z+h+l, H, 'uni', g=groupe(), dt=2)]
def marche(x, v, z, w=13, s=17, h=4, m=pierre): return [m(x, x+s, v-w/2, v+w/2+2, z, z+h)]
def escalier(x, v, z, n=4, h=4, p=5, e=5, m=CREME):
    """plein, de profil : il descend en s'éloignant du mur"""
    g = groupe(); return [pave(x, x+(n-i)*p+3, v-e, v+e, z+i*h, z+(i+1)*h, m, 'uni', g=g, dt=1) for i in range(n)]
def echelle(x, v, z, n=4, h=4, p=5, e=5):
    """en bois : des planches sur un limon"""
    L = [bois(x+(i and 0)+(n-1-i)*p, x+(n-i)*p+2, v-e, v+e, z+(i+1)*h-2, z+(i+1)*h) for i in range(n)]
    return L+[taille([(h/p, 0, 1, z+n*h-2+h/p*(x+2)), (0, 1, 0, v+e-1), (0, -1, 0, -v-e+3), (-1, 0, 0, -x), (0, 0, -1, -z), (-h/p, 0, -1, -(z+n*h-8+h/p*(x+2)))], FO, 'uni', groupe(), dt=1)]
def battant(w, h):
    """ouvert à l'équerre, il nous fait face : ses planches, ses deux pentures, son anneau"""
    a = np.zeros((h, w, 4), np.uint8); a[..., 3] = 255; T = [(150, 98, 52), (126, 80, 44)]
    for x in range(w): a[:, x, :3] = (92, 58, 34) if x % 4 == 0 else T[x//4 % 2]
    a[1, :, :3] = (196, 142, 84)
    for y in (h//5, h-h//5-3) if h > 16 else (h//2-1,): a[y:y+3, :-3, :3] = (72, 86, 106); a[y, :-3, :3] = (128, 144, 168); a[y+2, :-3, :3] = (44, 52, 68)
    if h > 16: a[h//2:h//2+3, w-5:w-3, :3] = (255, 216, 80); a[h//2+2, w-5:w-3, :3] = (200, 130, 20)
    a[[0, -1]] = (0, 0, 0, 255); a[:, [0, -1]] = (0, 0, 0, 255); return a
def ouvert(x, v, z, w, h, larg, e=6): return pose_tampon(battant(larg, h), x+e+larg/2, z, v-w/2-1, 0)
def auvent(x, v, z, w, s=17, t=.55):
    """un petit toit en pente qui s'éloigne du mur, sur son corbeau de bois"""
    a, b = v-w/2, v+w/2; g = groupe(); tu = (TUILE[0], TUILE[0], *TUILE[1:-1]); return [taille([(t, 0, 1, z+t*(x+s)), (-t, 0, -1, -z-t*(x+s)+4), (0, 1, 0, b), (0, -1, 0, -a), (1, 0, 0, x+s), (-1, 0, 0, -x)], tu, 'ecaille', g, dt=1), taille([(1, 0, -.9, x+s-3-.9*z), (0, 1, 0, b-2), (0, -1, 0, -b+5), (-1, 0, 0, -x), (0, 0, 1, z-1)], FO, 'uni', groupe(), dt=1)]
def pignon(x, v, z, w, s=13, t=.8):
    """un petit toit à deux pans, son faîte sort du mur : on voit son pan de devant"""
    tu = (TUILE[0], TUILE[0], *TUILE[1:-1]); return [taille([(0, t, 1, z+t*(v+w/2)), (0, -t, 1, z-t*(v-w/2)), (0, 0, -1, -z+2), (1, 0, 0, x+s), (-1, 0, 0, -x)], tu, 'ecaille', groupe(), dt=1)]
def config(k, x, z):
    V, P = -57, -104      # le milieu de la porte des gens, celui de la chatière
    chat = lambda zs, m=pierre, e=5: cadre(x, P, zs, 6, 10, e, m, 2, 4, 3)
    if k == 1: return cadre(x, V, z+4)+marche(x, V, z)+chat(z+16)+escalier(x, P, z, 4)
    if k == 2: return cadre(x, V, z+3, m=bois)+marche(x, V, z, h=3, m=bois)+chat(z+16, bois)+echelle(x+1, P, z, 4)
    if k == 3: return cadre(x, V, z+4, h=25)+marche(x, V, z)+auvent(x, V, z+33, 21, 19, .4)+chat(z+16)+echelle(x+1, P, z, 4)
    if k == 4: return cadre(x, V, z+4)+marche(x, V, z, s=21)+ouvert(x, V, z+4, 11, 28, 15)+chat(z+16)+escalier(x, P, z, 4, p=6)+ouvert(x, P, z+16, 6, 11, 9, 5)
    if k == 5: return cadre(x, V, z+12, h=27)+escalier(x, V, z, 3, 4, 8, 8)+chat(z+15)+echelle(x+1, P, z, 5, 3, 4, 4)
    return cadre(x, V, z+4, h=25, d=1)+marche(x, V, z)+pignon(x, V, z+35, 20, 15, .7)+chat(z+16)+escalier(x, P, z, 4)
