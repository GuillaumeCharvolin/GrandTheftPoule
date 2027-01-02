"""L'herboristerie du port, palier 3 (R, 2/1/2027 : « trop de jonctions un peu naze, le lien entre les supports des arbres et le bateau, la perspective pas cohérente »).
Un bateau au pont plat, d'un seul niveau. Tout est posé sur le pont, trié par son pied, et le bord avant du bateau passe devant. Repris : arbres en bac, alambic, séchoir, porte, jardinières et fleurs (`facades`), arbres, buissons. Neuf : la serre, les lianes. python3 port_herbo.py <png>"""
import sys; sys.dont_write_bytecode = True
from port_taverne import *
class Pont:
    """un bateau vu de flanc : pose(piece, x, y) met le pied d'une pièce sur le pont (y de -l, le fond, à 0, le bord du quai) ; fini() trie par le pied et remet le bord avant par-dessus"""
    def __init__(s, r, L, l, H, rail=13):
        s.im, s.ox, s.oy = r; s.H = H; s.L_ = []; s.base = s.im.copy(); P = F.contour(L, l, 1.0, .3); xs = np.arange(s.im.width)-s.ox; yf = np.full(len(xs), -1e9)
        for (x0, y0), (x1, y1) in zip(P, P[1:]+P[:1]):
            x0, x1 = -x0, -x1
            if x0 == x1: continue
            a, b = min(x0, x1), max(x0, x1); m = (xs >= a) & (xs <= b); yf[m] = np.maximum(yf[m], y0+(xs[m]-x0)*(y1-y0)/(x1-x0))
        s.yf = yf; Y = np.mgrid[:s.im.height, :s.im.width][0]; s.avant = Y >= np.where(yf > -1e8, s.oy+yf-H-rail, 1e9)[None, :]
    def pose(s, q, x, y, ombre=0, w=None, dy=0, dessus=0):
        """ombre : sa longueur, à gauche, sur le pont ; dy : ce qui dépasse sous le pied"""
        r = q if isinstance(q, tuple) else (q, q.width/2, q.height-dy); s.L_.append((y+dessus, r, x, y, ombre, w or (r[0].width)))
    def fini(s):
        for _, r, x, y, o, w in sorted(s.L_, key=lambda t: t[0]):
            X0, Y0 = s.ox+x, s.oy+y-s.H
            if o: ombre_(s.im, max(0, X0-w/2-o), X0+w/2-2, Y0-8, Y0+3)
            im = Image.new('RGBA', s.im.size); im.alpha_composite(r[0], (round(X0-r[1]), round(Y0-r[2]))); s.im.alpha_composite(im)
        a, b = np.array(s.im), np.array(s.base); m = s.avant & (b[..., 3] > 0); a[m] = b[m]; s.im = Image.fromarray(a); return s.im
MET = t3('3c2412 704820 a87838 d8ac58 f4dc98'); FV = t3('0c2c2c 12403c 1c584c 2c7460 50a080')
def serre4(w, h, D, g=0, n=6, trou=0):
    """une serre : un muret de briques de bois, le mur de verre, le toit de verre en pente vers nous ; derrière, de vraies plantes. trou : la largeur de l'ouverture du toit, pour l'arbre"""
    s = Toile(w+20, h+D+30, 4); X, Z = s.X+.5, s.Z.astype(float); r = w/2; m = (np.abs(X) < r) & (Z >= 0) & (Z < h+D); s.met(m, FV, np.where(Z < h*.45, 0, np.where(Z < h, 1, 2))); im = s.image(); R = np.random.RandomState(g); yy = s.sol-14
    for k, x in enumerate(np.linspace(-r+26, r-26, max(2, round(w/44)))): colle(im, P_(('7B', '1C', '3F', '6F')[(k+g) % 4]) if k % 2 == g % 2 else P_('le buisson'), s.cx+x, yy+3)
    haie(im, s.cx-r+16, s.cx+r-16, yy, g, 11, 0); a = np.array(im); a[~m] = 0; V = np.array((120, 214, 214)); a[m, :3] = (a[m, :3]*.82+V*.18).astype(np.uint8)
    for lo, hi, f in ((0, 10, .42), (15, 18, .36)): d = (X*.9+Z+g*17) % 86; b = m & (d >= lo) & (d < hi) & (Z > 14); a[b, :3] = (a[b, :3]*(1-f)+np.array((214, 250, 246))*f).astype(np.uint8)
    o = m & (Z >= h) & (Z < h+D); a[o, :3] = np.minimum(255, a[o, :3]*1.1+6).astype(np.uint8); s.a = a; p = w/n; nv = m & (np.abs((X+r+p/2) % p-p/2) < 1.5); s.met(nv, MET, 3); s.met(m & (np.abs(Z-h*.58) < 1.3), MET, 2); s.met(m & (np.abs(Z-h-D*.5) < 1.3), MET, 2)
    for z0, e, T in ((h-3, 8, VI), (h+D-2, 7, MET)): c = (np.abs(X) < r+3) & (Z >= z0) & (Z < z0+e); s.met(c, T, np.where(Z > z0+e-3, 4, np.where(Z < z0+2, 1, 2))); s.noir(autour(c))
    b = (np.abs(X) < r) & (Z >= 0) & (Z < 14); bordage(s, b, Z+1, 0, BO, 7, 40, g+2); s.noir(autour(b) & m)
    for u in (-1, 1): c = (np.abs(X-u*(r-2.5)) < 3) & (Z >= 0) & (Z < h+D); s.met(c, MET, np.where(X-u*(r-2.5) > 0, 3, 2)); s.noir(autour(c) & m)
    s.noir(autour(m) & (s.a[..., 3] == 0))
    if trou: zc = h+D*.52; c = (np.abs(X) < trou/2) & (np.abs(Z-zc) < 12); s.met(c, MET, np.where(Z > zc, 3, 2)); s.noir(autour(c)); d = (np.abs(X) < trou/2-4) & (np.abs(Z-zc) < 8); s.met(d, FV, np.where(Z > zc+3, 0, 1)); s.noir(autour(d))
    return s.image(), s.cx, s.sol
def jardiniere_(w, g=0, l=(10, 24)):
    """un bac de bois accroché au bord, ses fleurs, ses lianes"""
    im = Image.new('RGBA', (w+50, 90)); x, y = (w+50)//2, 44; s = Toile(w+8, 24, 3); m = s.rect(-w//2, w//2, 0, 13); bordage(s, m, s.Z.astype(float)+1, 0, BO, 6, 34, g); e = m & (np.abs(np.abs(s.X)-w//2+9) < 2); s.met(e, [c[:3] for c in M.FER], 2); s.noir(autour(m)); R = np.random.RandomState(g); colle(im, s.image(), x, y+16)
    for k in range(max(2, w//26)): im.alpha_composite(liane(R.randint(*l), g*9+k*7, 7+R.randint(0, 3), k % 3 if k % 2 else None), (round(x-w/2+12+k*(w-24)/max(1, w//26-1))-25, y-7))
    haie(im, x-w/2+9, x+w/2-9, y, g+3, 7, g % 3, pas=11); return im, x, y+14
def plate(L, l, H, bois=None):
    """une coque au pont d'un seul niveau : sans la cloison de la dunette"""
    v = G.pave; G.pave = lambda x0, x1, *a, **k: v(0, .2, -l/2, -l/2+.2, H/2, H/2+.2, *a[4:], **k) if k.get('axe') == 'y' and abs(x1-x0-3) < .01 else v(x0, x1, *a, **k)
    try: return coque(L, l, H, etage=(1, 4), avant=(1, 4), bois=bois)
    finally: G.pave = v
def herbo4():
    L, l, H = 800, 200, 56; r = plate(L, l, H); p = Pont(r, L, l, H); ys = -66
    for x, w, h, D, g, t in ((-148, 170, 60, 46, 3, 0), (172, 170, 60, 46, 8, 0)): p.pose(serre4(w, h, D, g, 6), x, ys, 10, w)
    p.pose(serre4(160, 84, 62, 5, 6, 56), 12, ys+8, 12, 160, dessus=1)
    ch = P_('1B'); ch = ch.crop((0, 0, ch.width, ch.height-13)); p.pose((ch, ch.width/2, ch.height+84+62*.52-5), 12, ys+8, dessus=2); s = Toile(70, 30, 15); c = (np.abs(s.X) < 28) & (s.Z >= -12) & (s.Z < -5); s.met(c, MET, np.where(s.Z > -8, 4, 2)); s.noir(autour(c)); p.pose((s.image(), s.cx, s.sol+84+62*.52), 12, ys+8, dessus=3)
    d = P_('la porte double'); p.pose(d, 12, ys+10, dessus=4)
    q = Image.new('RGBA', (60, 60)); CM.accroche(q, 30, 50, 'feuille'); q = q.crop(q.getbbox()); p.pose((q, q.width/2, q.height+16), 56, ys+10, dessus=4)
    for n, x, y in (('le chêne en bac', -286, -62), ('le pin en bac', 312, -60), ('le chêne en bac', -196, -146), ('le sapin en bac', -108, -150), ('le chêne en bac', 222, -146), ('le pin en bac', 126, -148)): p.pose(P_(n), x, y, 8, 54)
    p.pose(P_("l'alambic"), 204, -32, 6); p.pose(P_("des marchandises : l'ail des ours"), -152, -28, 4); p.pose(P_('le tonneau'), 118, -26, 4); p.pose(P_('le tonneau'), -92, -30, 4); p.pose(P_('le tonneau'), -76, -24, 4)
    gens(Image.new('RGBA', (40, 60)), [(20, 50)]); p.pose(_G[1], 62, -34, 3); p.pose(_G[0], -30, -26, 3)
    m = net(rends(F.mat(0, 0, 0, 176, TOILE, 62, 2), 160, 220, bas=14)[0]); im = p.fini(); ox, oy = p.ox, p.oy
    for k, x in enumerate((-196, -106, 130, 220)): pose3(im, jardiniere_(82, k+2), ox+x, oy-H-1)
    planche_(im, ox+12, oy-H-12, oy+12, 36); colle(im, _G[2], ox+12, oy-20); return fin(im, ox, oy)
from navires_port import _G
TOUT['herboristerie'] = herbo4
if __name__ == '__main__': montre('herboristerie', sys.argv[1])
