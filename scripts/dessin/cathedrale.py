"""La cathédrale des montagnes, ESQUISSE (30/12, à juger) : le trésor dans la nef, l'armurerie dans la grosse tour, la poule dans le cloître ; la rivière l'entoure et passe devant (R : « la rivière passe devant ? »).
Repère : x = 0 au milieu, y = 0 au pied de la façade ; l'île est à ZI au-dessus de l'eau. python3 cathedrale.py <png> (son pied est dans le texte `pied`)"""
import sys; sys.dont_write_bytecode = True
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import trone as T
from trone import *
import sols as SO, copies_mur as CM
import maisons_du_roi as MR
class RPm: __getattr__ = lambda s, n: getattr(RP, n); arche = staticmethod(lambda w, h, f='vantaux', herse='haute', pays='montagnes', **k: RP.arche(w, h, f, herse, 'montagnes', **k))      # les arcs de la muraille, en pierre de neige
TR = module('tresor', 'montagnes', S_=SOMBRE, C_=CREME, RP=RPm(), cone=lambda x, y, r, z, h, k=.62: CH.cone_royal(x, y, r, z, h, k), CREPI=CHENE); ZI = 24
def rosace(R=50, b=5):
    """la grande rosace : un anneau de pierre, douze pétales de verre, l'ours au cœur"""
    n = 2*R+1; a = np.zeros((n, n, 4), np.uint8); Y, X = np.mgrid[:n, :n]; u, v = X-R, Y-R; d = np.hypot(u, v); t = np.degrees(np.arctan2(v, u)) % 360; P = [np.array(q)[:3] for q in CREME]
    def f(m, c): a[m] = (*[int(q) for q in c], 255)
    f(d <= R, (0, 0, 0)); f(d <= R-1, P[-2]); f((d <= R-1) & (u+v > R*.5), P[1]); f((d <= R-1) & (np.abs(t % 20-10) > 9.2), P[0]); f(d <= R-8, (0, 0, 0)); s = (t+15) % 30-15; k = np.floor((t+15)/30).astype(int) % 12
    V_ = ((206, 52, 44), (58, 104, 196), (250, 186, 66)); C2 = ((250, 120, 84), (120, 176, 240), (255, 232, 150))
    for c in range(3): m = (k % 3 == c) & (d <= R-9) & (d >= R*.42) & (np.abs(s) < 15-70/np.maximum(d, 1)); f(m, V_[c]); f(m & (d > R*.55) & (d < R*.74) & (np.abs(s) < 6), C2[c])
    for i in range(12): w = math.radians(i*30+15); m = np.hypot(u-math.cos(w)*(R-9-b), v-math.sin(w)*(R-9-b)); f(m < b, (0, 0, 0)); f(m < b-1.4, (255, 236, 160))
    f(d < R*.42, (0, 0, 0)); f(d < R*.42-1, P[-2]); f(d < R*.42-4, (0, 0, 0)); f(d < R*.42-5, (250, 190, 80)); f(d < R*.42-9, (255, 240, 190)); return a
def pinacle(x, y, z, r=6, h=22): return [pave(x-r, x+r, y-r*.7, y+r*.7, z, z+10, CREME, 'uni', g=groupe(), dt=1)]+CH.cone_royal(x, y, r+1, z+10, h, .62, mat=False)
def clocher(x, w=46, h=286):
    """une tour carrée de la façade : ses contreforts, ses étages, ses grandes baies, sa flèche et ses quatre pinacles"""
    D = 88; a, b = x-w, x+w; g_ = groupe(); L = [mur(a, b, -D, 6, 0, h, g=g_)]+([mur(b, b+4, -D, 6, 213, h, g=g_)] if x > 0 else [])+[pave(a-3, b+3, -D, 10, 0, 16, CREME, 'maconne', h=8, l=25, g=groupe(), dt=0)]+chaine(a, b, 6, 16, h if x < 0 else 204)
    if x > 0: L += chaine(a, b+90, 6, 213, h)[:len(chaine(a, b, 6, 213, h))//2]      # côté jardin, l'étage reste en brique nue : le contour des portes s'y lit
    for z in (112, 204): L += [pave(a-2, b+2, -D, 9, z, z+7, CREME, 'maconne', h=7, l=23, g=groupe(), dt=1), pave(a-2, b+2, 8, 10, z+7, z+9, OR, 'uni', g=groupe(), dt=1)]
    L += [q for u in (-15, 15) for q in pose_tampon(verriere(17, 56, 5), x+u, 218, 6)]+pose_tampon(verriere(21, 60, 5), x, 128, 6)+[q for u in (-16, 16) for q in pose_tampon(RP.fente(), x+u, 52, 6)]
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
    for y in (-104, -150, -196): L += [pave(s*157-9, s*157+9, y-9, y+9, 0, 150, CREME, 'maconne', h=9, l=18, g=groupe(), dt=1)]+pinacle(s*157, y, 150, 7, 24)+[taille([(s*.75, 0, 1, 146+.75*157), (-s*.75, 0, -1, -(134+.75*157)), (0, 1, 0, y+4), (0, -1, 0, -y+4), (s, 0, 0, 164), (-s, 0, 0, -78)], CREME, 'uni', groupe(), dt=1)]
    return L
def pan_(s): k = .55; return taille([(s*k, 0, 1, 96+k*152), (0, 1, 0, -66), (0, -1, 0, 196), (0, 0, -1, -96), (s, 0, 0, 154), (-s, 0, 0, -78)], TUILE, 'ecaille', groupe(), dt=1)
ZC = 162
def rambarde(u, ya, y_):
    return [pave(u, u+9, ya, y_, ZC, ZC+15, SOMBRE, 'maconne', h=7, l=19, g=groupe(), dt=1), pave(u-1, u+10, ya, y_, ZC+15, ZC+19, CREME, 'maconne', h=4, l=23, g=groupe(), dt=1)]+[pave(u-1, u+10, v, v+11, ZC+19, ZC+28, CREME, 'merlon', g=groupe(), dt=1) for v in range(round(ya)+10, round(y_)-8, 21)]
def chambre(x0=166, x1=424, y0=-206):
    """la chambre forte : un corps de la muraille, ses coffres derrière leurs barreaux, deux tours rondes ; sur son toit, à hauteur des vitraux, le jardin de la poule et sa galerie d'arcades"""
    L = TR.bloc(x0, x1, y0, 0, ZC, pied=20, merlons=((x0+6, x1-34),)); m = (x0+x1-30)/2; yb = y0+44
    for u in (-52, 52): L += pose_tampon(RP.arche(76, 74, 'coffres', 'basse', 'montagnes', rails=(77, 37, 7)), m+u, 26, 1, 4)+[q for v in (-24, 24) for q in pose_tampon(RP.fente(), m+u+v, 122, 0, 2)]
    yb = y0+12; L += [pave(x0, x1, y0, y0+9, ZC, ZC+20, SOMBRE, 'maconne', h=7, l=19, g=groupe(), dt=1)]+RP.crenele(x0, x1-26, y0+9, ZC+20, CREME)      # au fond, le bord crénelé de la chambre forte : derrière, on voit le lac
    L += rambarde(x0+4, yb-2, -92)+[pave(x0+3, x0+14, -92, -90, ZC, ZC+19, CREME, 'maconne', h=9, l=23, g=groupe(), dt=1)]      # la poule ne peut pas tomber ; celle de droite part de la petite tour (voir `dessine`)
    a, b, c, d = x0+16, x1-24, yb+6, -16; L += [pave(a-4, b+4, c-4, d+4, ZC, ZC+2.5, CREME, 'bord', g=groupe(), dt=1), pave(a, b, c, d, ZC+2.5, ZC+2.8, TR.HERBE_, 'uni', g=groupe(), dt=-1)]
    mx = (a+b)/2
    def f(im, ox, oy): TR.jardin(im, round(ox+mx), oy, a-mx, b-mx, c, d, ZC+3, True, banc=46); CM.accroche(im, round(ox+m), round(oy-112), 'coffre')
    return L, f
def arc_cote(s):
    """une porte qui donne sur le côté : l'encadrement de la muraille (`fort.cadre_`), posé contre la tour (R, 30/12 : « regarde comment elles sont faites sur les murailles, c'est beaucoup plus simple ») ; s : 1 s'il est à droite de la tour"""
    import fort; return np.array(fort.cadre_(s > 0, tuple(tuple(int(v) for v in k) for k in fort.style('montagnes')['bord'])).convert('RGBA'))
ENTREE = os.environ.get('ENTREE', '3')
def planche_poule(w, l):
    """l'échelle à poules, vue de face : une planche de chêne et ses tasseaux"""
    a = np.zeros((l, w, 4), np.uint8); a[..., 3] = 255; F, M, C, K = (92, 58, 34), (150, 98, 52), (196, 142, 84), (52, 30, 20); a[..., :3] = M; a[:, :w//2, :3] = C; a[:, w//2, :3] = F
    for y in range(3, l-2, 6): a[y:y+2, :, :3] = (228, 180, 116); a[y+2, :, :3] = K
    a[:, [0, w-1], :3] = 0; a[[0, l-1], :, :3] = 0; return a
def entree_poule(x, V=None):
    """trois façons d'entrer, à juger (R, 30/12) : A tout en pierre, l'escalier longe le mur et se voit de face ; B une dalle à ras de l'herbe et une échelle à poules ; C un petit porche dont la porte nous regarde"""
    V = V or ENTREE
    if V in '123456': import porte_cote as PO_; return PO_.config(int(V), x, ZC+3)
    z = ZC+3; q = arc_cote(1); w = q.shape[1]; q1 = np.vstack([q[:18], q[-18:]]); q2 = np.vstack([q[:14], q[-9:]]); st = lambda a, b, c, d, e, f, dt=1: pave(a, b, c, d, e, f, CREME, 'maconne', h=5, l=11, g=groupe(), dt=dt)
    if V == 'A':
        v = -27; L = [st(x+1, x+w+6, v-7, v+6, z, z+4)]+pose_tampon(q1, x+2+w/2, z+4, v, 0); n, h, p = 4, 4, 4; y = -69
        for i in range(n): L += [st(x+1, x+15, -90, y-i*p, z+i*h, z+i*h+h)]
        return L+pose_tampon(q2, x+2+w/2, z+n*h, -86, 0)
    if V == 'B':
        v = -27; k = 14; L = [st(x+1, x+w+6, v-7, v+6, z, z+2)]+pose_tampon(q1, x+2+w/2, z+2, v, 0)
        L += [pave(x+1, x+15, -88, -78, z+k-3, z+k, MR.CHENE, 'uni', g=groupe(), dt=1), pave(x+11, x+14, -81, -78, z, z+k-3, MR.FONCE, 'uni', g=groupe(), dt=1)]+pose_tampon(q2, x+2+w/2, z+k, -84, 0)
        return L+pose_tampon(planche_poule(10, k+11), x+9, z, -67, 0)
    a, b, y0, y1, h = x, x+50, -76, -62, 41; t = .4; tu = (TUILE[0], TUILE[0], *TUILE[1:-1]); ar = RP.arche(18, 30, 'ombre', None, 'montagnes', ep=5, k=1); d = ar[..., :3].max(-1) < 60; d[:, :6] = d[:, -6:] = False; d[:4] = False; Y, X = np.mgrid[:ar.shape[0], :ar.shape[1]]; ar[d, :3] = np.array([(150, 98, 52), (126, 80, 44), (92, 58, 34)])[np.where((X-6) % 4 == 3, 2, (X-6)//4 % 2)][d]
    for yy in (15, 28): k = d & (Y >= yy) & (Y < yy+3); ar[k, :3] = (72, 86, 106); ar[k & (Y == yy), :3] = (112, 128, 152)      # deux pentures
    ar[21:24, 19:21, :3] = (255, 216, 80)
    L = [pave(a, b, y0, y1, z, z+h, SOMBRE, 'maconne', h=7, l=19, g=groupe(), dt=1), pave(a, b, y1-3, y1+2, z, z+6, CREME, 'maconne', h=6, l=17, g=groupe(), dt=1)]
    L += [taille([(0, t, 1, z+h+t*(y1+4)+2), (0, -t, -1, -z-h-t*(y1+4)+3), (1, 0, 0, b+4), (-1, 0, 0, -x), (0, 1, 0, y1+4), (0, -1, 0, -y0)], tu, 'ecaille', groupe(), dt=1)]
    L += pose_tampon(ar, a+17, z+3, y1, 3)+pose_tampon(RP.arche(8, 11, 'ombre', None, 'montagnes', ep=3, k=1), a+40, z+9, y1, 3)
    return L+[st(a+4, a+30, y1, y1+9, z, z+3)]+[st(a+34, a+46, y1, y1+3+(2-i)*4, z+i*3, z+i*3+3) for i in range(3)]
def ile():      # son quai de pierre : dessiné à partir de l'eau, il est posé ZI plus bas
    return [pave(-440, 486, -226, 34, 0, ZI, CREME, 'maconne', h=8, l=27, g=groupe(), dt=1), pave(-444, 490, 28, 38, ZI-6, ZI, CREME, 'maconne', h=6, l=27, g=groupe(), dt=1)]
W, H = 1240, 860; OX, OY = 620, 740
def dessine(quai=True, arm=-508, lien=True):
    I = Image.new('RGBA', (W, H))
    def b(L, x=0, y=0, peint=(), l=1240, h=700): im, ox, oy = rend(L, l, h, peint=list(peint)); im = ombre_nue(im); x, y = round(OX+x-ox), round(OY+y-oy); I.alpha_composite(im.crop((max(0, -x), max(0, -y), im.width, im.height)).crop((0, 0, min(im.width, W-max(0, x)), min(im.height, H-max(0, y)))), (max(0, x), max(0, y)))
    if quai: b(ile(), 0, ZI)
    L, f = chambre(); [b(bas_cote(s)) for s in (-1, 1)]; b(nef(), 0, -6); b(L, 0, 0, [f]); b(ronde_(24, 84, 76), 412, -198-ZC, [etages(24, 84, 0)]); b(rambarde(408.5, -172, -26)); b(ronde_(30, 226, 86), 420, -6, [etages(30, 226, 46)])
    A_, p = TR.armurerie_(arm, -92); TR.drapeau = lambda im, ox, oy, x, y, z: CH.gonfanon(im, round(ox+x), round(oy+y-z)); lien and b(MR.pont_(-240, -160, -60, 24, 92, n=1)+MR.galerie_(-240, -160, -60, 24, 92, vu=(-232, -170))); b(A_, 0, 0, [p]); b(entree_poule(177)); b(clocher(-126)+clocher(126))
    B = I.getbbox(); return I.crop(B), OX-B[0], OY-B[1]
if __name__ == '__main__':
    from PIL import PngImagePlugin as PP
    im, x, y = dessine(); t = PP.PngInfo(); t.add_text('pied', f'{x},{y}'); im.save(sys.argv[1], pnginfo=t)
    if sys.argv[2:]: J = Image.new('RGBA', im.size, (35, 110, 140, 255)); J.alpha_composite(im); J.convert('RGB').save(sys.argv[2])
