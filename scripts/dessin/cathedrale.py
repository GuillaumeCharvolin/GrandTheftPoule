"""La cathédrale des montagnes, ESQUISSE (30/12, à juger) : le trésor dans la nef, l'armurerie dans la grosse tour, la poule dans le cloître ; la rivière l'entoure et passe devant (R : « la rivière passe devant ? »).
Repère : x = 0 au milieu, y = 0 au pied de la façade ; l'île est à ZI au-dessus de l'eau. python3 cathedrale.py <png> (son pied est dans le texte `pied`)"""
import sys; sys.dont_write_bytecode = True
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import trone as T
from trone import *
import sols as SO, copies_mur as CM
class RPm: __getattr__ = lambda s, n: getattr(RP, n); arche = staticmethod(lambda w, h, f='planches', herse=None, pays='montagnes', **k: RP.arche(w, h, f, herse, 'montagnes', **k))      # les arcs de la muraille, en pierre de neige
TR = module('tresor', 'montagnes', S_=SOMBRE, C_=CREME, RP=RPm(), cone=lambda x, y, r, z, h, k=.62: CH.cone_royal(x, y, r, z, h, k), CREPI=CHENE); ZI = 24
def rosace(R=50):
    """la grande rosace : un anneau de pierre, douze pétales de verre, l'ours au cœur"""
    n = 2*R+1; a = np.zeros((n, n, 4), np.uint8); Y, X = np.mgrid[:n, :n]; u, v = X-R, Y-R; d = np.hypot(u, v); t = np.degrees(np.arctan2(v, u)) % 360; P = [np.array(q)[:3] for q in CREME]
    def f(m, c): a[m] = (*[int(q) for q in c], 255)
    f(d <= R, (0, 0, 0)); f(d <= R-1, P[-2]); f((d <= R-1) & (u+v > R*.5), P[1]); f((d <= R-1) & (np.abs(t % 20-10) > 9.2), P[0]); f(d <= R-8, (0, 0, 0)); s = (t+15) % 30-15; k = np.floor((t+15)/30).astype(int) % 12
    V_ = ((206, 52, 44), (58, 104, 196), (250, 186, 66)); C2 = ((250, 120, 84), (120, 176, 240), (255, 232, 150))
    for c in range(3): m = (k % 3 == c) & (d <= R-9) & (d >= R*.42) & (np.abs(s) < 15-70/np.maximum(d, 1)); f(m, V_[c]); f(m & (d > R*.55) & (d < R*.74) & (np.abs(s) < 6), C2[c])
    for i in range(12): w = math.radians(i*30+15); m = np.hypot(u-math.cos(w)*(R-14), v-math.sin(w)*(R-14)); f(m < 5, (0, 0, 0)); f(m < 3.6, (255, 236, 160))
    f(d < R*.42, (0, 0, 0)); f(d < R*.42-1, P[-2]); f(d < R*.42-4, (0, 0, 0)); f(d < R*.42-5, (250, 190, 80)); f(d < R*.42-9, (255, 240, 190)); return a
def pinacle(x, y, z, r=6, h=22): return [pave(x-r, x+r, y-r*.7, y+r*.7, z, z+10, CREME, 'uni', g=groupe(), dt=1)]+CH.cone_royal(x, y, r+1, z+10, h, .62, mat=False)
def clocher(x, w=46, h=286):
    """une tour carrée de la façade : ses contreforts, ses étages, ses grandes baies, sa flèche et ses quatre pinacles"""
    D = 88; a, b = x-w, x+w; L = [mur(a, b, -D, 6, 0, h), pave(a-3, b+3, -D, 10, 0, 16, CREME, 'maconne', h=8, l=25, g=groupe(), dt=0)]+chaine(a, b, 6, 16, h)
    for z in (112, 204): L += [pave(a-2, b+2, -D, 9, z, z+7, CREME, 'maconne', h=7, l=23, g=groupe(), dt=1), pave(a-2, b+2, 8, 10, z+7, z+9, OR, 'uni', g=groupe(), dt=1)]
    L += [q for u in (-15, 15) for q in pose_tampon(verriere(17, 56, 5), x+u, 218, 6)]+pose_tampon(verriere(21, 60, 5), x, 128, 6)+pose_tampon(verriere(17, 44, 5), x, 44, 6)
    L += [pave(a-4, b+4, -D-4, 10, h, h+8, CREME, 'maconne', h=8, l=23, g=groupe(), dt=1)]+CH.cone_royal(x, -D/2+3, w-5, h+8, 150, .62, mat=False)
    for u, v in ((a+4, -D+6), (b-4, -D+6), (a+4, 2), (b-4, 2)): L += pinacle(u, v, h+8)
    return L
def nef(w=78, h=226, D=172):
    p = 1.1; s = h+p*w; g_ = groupe(); L = [mur(-w, w, -D, 0, 0, h, g=g_), pave(-w, w, 0, 3, 0, 16, CREME, 'maconne', h=8, l=25, g=groupe(), dt=0)]
    L += [taille([(p, 0, 1, s), (-p, 0, 1, s), (0, 1, 0, 0), (0, -1, 0, 4), (0, 0, -1, -h)], SOMBRE, 'maconne', g_, dt=1, h=7, l=19, x0=-w)]+CH.dorer(pignon(-w, w, D, h, 'roi_m', 0, p=p, e=8, dx=4, mur=False, stade=3))+CH.boule(0, 4, s+14)
    return L+pose_tampon(RP.arche(84, 104, 'vantaux', 'haute', 'montagnes', ep=16, k=1.1), 0, 0, 0, 5)+pose_tampon(rosace(), 0, 134, 0, 4)+pose_tampon(CH.sceau(), 0, 246, 0, 5)
def bas_cote(s):
    """le bas-côté, ses piles à pinacles et ses arcs-boutants"""
    a, b = sorted((s*78, s*150)); L = [mur(a, b, -196, -70, 0, 96)]+[pan_(s)]
    for y in (-104, -150, -196): L += [pave(s*170-9, s*170+9, y-9, y+9, 0, 150, CREME, 'maconne', h=9, l=18, g=groupe(), dt=1)]+pinacle(s*170, y, 150, 7, 24)+[taille([(s*.75, 0, 1, 146+.75*170), (-s*.75, 0, -1, -(134+.75*170)), (0, 1, 0, y+4), (0, -1, 0, -y+4), (s, 0, 0, 164), (-s, 0, 0, -78)], CREME, 'uni', groupe(), dt=1)]
    return L
def pan_(s): k = .55; return taille([(s*k, 0, 1, 96+k*152), (0, 1, 0, -66), (0, -1, 0, 196), (0, 0, -1, -96), (s, 0, 0, 154), (-s, 0, 0, -78)], TUILE, 'ecaille', groupe(), dt=1)
def cloitre(x0=172, x1=392, y0=-196, y1=-14):
    """le cloître : un jardin carré à ciel ouvert, une galerie d'arcades tout autour ; la poule vit au milieu"""
    h = 50; L = [mur(x0, x1, y0-34, y0-4, 0, h+22)]+CH.dorer(toit(x0, x1, 40, h+22, 'roi_m', y0-2, p=.7, stade=3)); n = 6; l = (x1-x0)/n
    A = lambda: RP.arche(24, 36, 'ombre', None, 'montagnes', ep=5, k=.9)
    for i in range(n): L += pose_tampon(A(), x0+l*(i+.5), 4, y0-4, 3)
    a, b, c, d = x0+16, x1-16, y0+4, y1-16; L += [pave(x0, x1, y0-4, y1, 0, 3, CREME, 'maconne', h=99, l=25, g=groupe(), dt=1), pave(a, b, c, d, 3, 3.4, TR.HERBE_, 'uni', g=groupe(), dt=-1)]
    L += [pave(x0, x1, y1-12, y1, 0, 34, SOMBRE, 'maconne', g=groupe(), dt=1, h=7, l=19)]+[q for i in range(n) for q in pose_tampon(RP.arche(24, 24, 'ombre', None, 'montagnes', ep=4, k=.9), x0+l*(i+.5), 0, y1, 2)]+[pave(x0-2, x1+2, y1-14, y1+2, 34, 39, CREME, 'maconne', h=5, l=23, g=groupe(), dt=1)]
    for x in (x1,): L += pinacle(x-6, y1-6, 34, 8, 26)
    mx = (a+b)/2
    def f(im, ox, oy): TR.jardin(im, round(ox+mx), oy, a-mx, b-mx, c, d-36, 3, True, banc=52)
    return L, f
def ile():      # son quai de pierre : dessiné à partir de l'eau, il est posé ZI plus bas
    return [pave(-440, 446, -226, 34, 0, ZI, CREME, 'maconne', h=8, l=27, g=groupe(), dt=1), pave(-444, 450, 28, 38, ZI-6, ZI, CREME, 'maconne', h=6, l=27, g=groupe(), dt=1)]
W, H = 1240, 860; OX, OY = 620, 740
def dessine():
    I = Image.new('RGBA', (W, H))
    def b(L, x=0, y=0, peint=(), l=1240, h=700): im, ox, oy = rend(L, l, h, peint=list(peint)); im = ombre_nue(im); x, y = round(OX+x-ox), round(OY+y-oy); I.alpha_composite(im.crop((max(0, -x), max(0, -y), im.width, im.height)).crop((0, 0, min(im.width, W-max(0, x)), min(im.height, H-max(0, y)))), (max(0, x), max(0, y)))
    b(ile(), 0, ZI); L, f = cloitre(); b(ronde_(36, 296, 84), 0, -168, [etages(36, 296, 0)]); [b(bas_cote(s)) for s in (-1, 1)]; b(nef(), 0, -6); b(L, 0, 0, [f])
    A_, p = TR.armurerie_(-318, -92); TR.drapeau = lambda im, ox, oy, x, y, z: CH.gonfanon(im, round(ox+x), round(oy+y-z)); b(MR.pont_(-240, -160, -60, 24, 92, n=1)+MR.galerie_(-240, -160, -60, 24, 92, vu=(-232, -170))); b(A_, 0, 0, [p]); b(clocher(-126)+clocher(126))
    B = I.getbbox(); return I.crop(B), OX-B[0], OY-B[1]
if __name__ == '__main__':
    from PIL import PngImagePlugin as PP
    im, x, y = dessine(); t = PP.PngInfo(); t.add_text('pied', f'{x},{y}'); im.save(sys.argv[1], pnginfo=t)
    if sys.argv[2:]: J = Image.new('RGBA', im.size, (35, 110, 140, 255)); J.alpha_composite(im); J.convert('RGB').save(sys.argv[2])
