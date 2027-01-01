"""La recette de la planche 4, pour toutes : une gamme serrée de tons, une lumière dans l'image, des bords qui l'accrochent, des plans dans la brume ; pas de trait noir."""
import functools, math
import numpy as np
from PIL import Image
from planche4 import W, HI, XX, YY, c, bruit, plages, peint
import batiments as B
T_ = lambda s: [c(x) for x in s.split()]
crans = lambda v, a, b, n=1: plages(np.clip(np.round(v), a, b).astype(int), n)
LUM = {c('c07030'): 0, c('f4b450'): 1, c('ffe490'): 2}
def gamme(a, tons, lo=0., hi=None, lx=None, bord=None, x=0, allume=None, haut=True, bas=0):
    """Repeint un dessin dans la gamme du lieu. lo..hi : les tons qu'il a le droit de prendre ; lx : d'où vient la lumière (à l'écran) ; bord : la couleur du liseré qui la regarde ; bas : la brume monte de ses pieds."""
    hi = len(tons) - 1 if hi is None else hi; A = np.array(a).astype(int); m = A[..., 3] > 0; L = (A[..., 0] * .3 + A[..., 1] * .59 + A[..., 2] * .11) / 255; i = lo + (hi - lo) * np.clip((L - .1) / .78, 0, 1)
    if bas: y = np.arange(A.shape[0])[:, None]; i = i + np.clip(1 - (A.shape[0] - y) / bas, 0, 1) * 1.2
    O = np.zeros(A.shape, np.uint8); O[..., :3] = np.array(tons, np.uint8)[np.clip(np.round(i), 0, len(tons) - 1).astype(int)]; O[..., 3] = m * 255
    for k, q in LUM.items():
        z = m & (A[..., :3] == k).all(-1)
        if z.any(): O[z, :3] = allume[q] if allume else O[z, :3]
    if bord is not None:
        s = 0 if lx is None else np.sign(lx - x); v = lambda dx, dy: ~np.roll(np.pad(m, 1)[1:-1, 1:-1], (dy, dx), (0, 1)) ; R = m & (v(0, 1) if haut else False); 
        if s: R |= m & v(-int(s), 0)
        O[R, :3] = bord
    return Image.fromarray(O, 'RGBA')
def pose(im, a, x, y): im.paste(a, (round(x) - a.width // 2, round(y) - a.height + 2), a)
def feuillage(im, boules, tons, lx, ly, n, n2, clair=2.6, bord=None, force=3.2):
    """Des masses de feuilles : chaque boule tourne sa face claire vers la lumière (lx, ly)."""
    M = np.zeros((HI, W), bool); V = np.zeros((HI, W))
    for x, y, a, b in boules:
        q = np.hypot((XX - x) / a, (YY - y) / b) + (n - .5) * .5 + (n2 - .5) * .3; u = q < 1; M |= u; d = math.hypot(lx - x, ly - y) + 1; V = np.where(u, clair + ((XX - x) / a * (lx - x) + (YY - y) / b * (ly - y)) / d * 1.7 + np.clip(1.4 - d / 130, -.6, 1.2), V)
    I = crans(V + (n2 - .5) * force, 0, len(tons) - 1); peint(im, I, tons, M)
    if bord is not None: dx, dy = np.sign(lx - XX), np.sign(ly - YY); E = M & ((~np.roll(M, -1, 1) & (dx > 0)) | (~np.roll(M, 1, 1) & (dx < 0)) | (~np.roll(M, 1, 0) & (dy < 0)) | (~np.roll(M, -1, 0) & (dy > 0))); A = np.array(im); A[E & (np.hypot(XX - lx, YY - ly) < 190)] = bord; im.paste(Image.fromarray(A))
    return M
def rayons(im, lx, ly, teinte, force=.10, n=13, a0=0., portee=260, t=0.):
    A = np.array(im).astype(float); a = np.arctan2(YY - ly, XX - lx); r = np.hypot(XX - lx, YY - ly); k = (np.sin(a * n + a0) + .5 * np.sin(a * n * 1.7 + 2 + a0) > .55) * np.clip(1 - r / portee, 0, 1); k = np.round(k * 4) / 4 * force; A = A * (1 - k[..., None]) + np.array(teinte) * k[..., None]; im.paste(Image.fromarray(np.clip(A, 0, 255).astype(np.uint8)))
def montagnes(im, sommets, tons, lx, graine=5, bas=150, brume=None, neige=.42, n=260, clair=0.):
    """La roche de la planche 4 : des éclats hauts et étroits, à facettes ; la neige en haut, la brume en bas, un liseré sur la crête du côté de la lumière."""
    r = np.random.RandomState(graine); X = XX[0]; C = np.full(W, 1e9); P_ = np.zeros(W)
    for x, y, p in sommets: k = y + np.abs(X - x) * p; u = k < C; C = np.where(u, k, C); P_ = np.where(u, X - x, P_)
    C = C + np.interp(X, np.arange(0, W + 7, 7), r.uniform(-6, 6, len(np.arange(0, W + 7, 7)))) + np.interp(X, np.arange(0, W + 3, 3), r.uniform(-1.6, 1.6, len(np.arange(0, W + 3, 3)))); M = (YY >= C[None]) & (YY < bas); z = np.full((HI, W), -1e9); fx = np.zeros((HI, W)); fy = np.zeros((HI, W))
    for _ in range(n):
        px, py = r.uniform(-10, W + 10), r.uniform(C.min(), bas); h = r.uniform(0, 12); sx, sy, inc = r.uniform(.8, 1.5), r.uniform(.28, .5), r.uniform(-.4, .4); u = (XX - px) + inc * (YY - py); w = YY - py; a, b = np.abs(u) * sx, np.abs(w) * sy + np.abs(u) * .35; zz = h - np.maximum(a, b); g = zz > z; z[g] = zz[g]; k = a > b; fx[g] = np.where(k, np.sign(u), np.sign(u) * .3)[g]; fy[g] = np.where(k, 0, np.sign(w))[g]
    s = np.sign(lx - XX); pr = (YY - C[None]) / np.maximum(bas - C[None], 20); m = len(tons) - 1; v = m * .42 + clair + fx * s * 1.1 - fy * .6 + np.sign(P_)[None] * s * .8; H = pr < neige + .12 * np.sin(XX / 7) + fx * .1; v = np.where(H, v + m * .32, v); v = np.where(YY - C[None] < 2.4, m - .4, v); v = v + np.clip((pr - .55) * 2.2, 0, 1) * (m * .5 - v) * .8; I = crans(v, 0, m, 2); peint(im, I, tons, M)
    if brume is not None: A = np.array(im).astype(float); q = np.round(np.clip((pr - .45) * 1.7, 0, 1) * 5) / 5 * .8 * M; A = A * (1 - q[..., None]) + np.array(brume) * q[..., None]; im.paste(Image.fromarray(A.astype(np.uint8)))
def contrejour(im, f, lx, sombre, bord, teinte=(1, 1, 1), haut=True):
    """Dessine f à part, l'assombrit, et pose un liseré du côté de la lumière."""
    a = Image.new('RGBA', (W, HI)); f(a); A = np.array(a).astype(float); m = A[..., 3] > 0; A[..., :3] *= np.array(teinte) * sombre; s = XX < lx; E = m & ((~np.roll(m, -1, 1) & s) | (~np.roll(m, 1, 1) & ~s)); E |= m & ~np.roll(m, 1, 0) if haut else False; A[E, :3] = bord; im.paste(Image.fromarray(np.clip(A, 0, 255).astype(np.uint8)), (0, 0), Image.fromarray((m * 255).astype(np.uint8)))
def arbre_nu(im, x, y, k, tons, lx, graine=3, lo=0., etages=6):
    """L'arbre géant sans ses feuilles : un tronc noueux, des branches qui se divisent, le bois éclairé du côté de la lumière."""
    import random
    from PIL import ImageDraw
    r = random.Random(graine); m = Image.new('1', (W, HI)); d = ImageDraw.Draw(m); bouts = []
    d.polygon([(x + a * k, y + b * k) for a, b in ((-58, 6), (-32, -6), (-20, -28), (-20, -62), (-30, -92), (30, -92), (22, -62), (22, -30), (36, -8), (62, 6), (28, 1), (4, 7), (-26, 1))], fill=1)
    def br(px, py, a, L, w, n):
        for j in range(4): q = a + r.uniform(-.24, .24); nx, ny = px + math.cos(q) * L / 4, py + math.sin(q) * L / 4; d.line((px, py, nx, ny), fill=1, width=max(1, round(w * (1 - j * .1)))); w > 3 and d.ellipse((nx - w * .42, ny - w * .42, nx + w * .42, ny + w * .42), fill=1); px, py = nx, ny
        if n == 0: bouts.append((px, py)); return
        for s in ((-1, 1) if r.random() < .8 else (-1, 0, 1)): br(px, py, a + s * r.uniform(.28, .62), L * r.uniform(.66, .84), w * .62, n - 1)
    for a, L, w, ox in ((-2.55, 44, 17, -20), (-1.95, 48, 18, -8), (-1.25, 48, 18, 10), (-.62, 44, 16, 22)): br(x + ox * k, y - 84 * k, a, L * k, w * k, etages)
    M = np.array(m); s = np.sign(lx - x) or 1; e = bruit(17, 4, 30, 4); v = lo + 1.4 + (e - .5) * 4.4 + np.clip((XX - x) * s / (16 * k), -1.5, 1.8) * (YY > y - 92 * k); R = M & (~np.roll(M, -int(s), 1)); v = np.where(R, v + 1.6, v); peint(im, crans(v, 0, len(tons) - 1), tons, M); return bouts
def ruine(w, style, tons, lx, x, bord, graine, lo=0., hi=3., allume=None):
    """Une maison brûlée : le toit crevé, les poutres à nu."""
    import random
    a = B.petite(w, 'rouge', style, graine, 'lampe'); r = random.Random(graine); A = np.array(a); h = A.shape[0]; X = np.arange(A.shape[1]); z = np.interp(X, np.arange(0, A.shape[1] + 5, 5), [r.uniform(.0, .62) * h for _ in range(len(np.arange(0, A.shape[1] + 5, 5)))]); A[np.arange(h)[:, None] < z[None]] = 0; return gamme(Image.fromarray(A), tons, lo, hi, lx, bord, x, allume or (tons[0],) * 3)
def halo(im, x, y, r, teinte, force=.3, t=0.):
    """Une lueur en plages rongées, au lieu de disques nets."""
    n = bruit(61, 18, 14, 3); e = np.hypot(XX - x, YY - y) * (1 + (n - .5) * .5); k = np.round(np.clip(1 - e / r, 0, 1) * 5) / 5 * force; A = np.array(im).astype(float); im.paste(Image.fromarray(np.clip(A * (1 - k[..., None]) + np.array(teinte) * k[..., None], 0, 255).astype(np.uint8)))
def tour(d, x, y, w, h, toit, M_, T, lum, fen=(), cren=True):
    """Une tour ronde : quatre tons de pierre, des assises, un toit pointu ou des créneaux. lum = -1/1 : d'où vient le jour."""
    for i in range(-w, w + 1): q = i / w * lum; k = 3 if .35 < q < .8 else 2 if q > -.05 else 1 if q > -.6 else 0; d.line((x + i, y - h, x + i, y), fill=M_[k])
    for j in range(5, int(h), 6): [d.line((x + i, y - h + j, x + i + 2, y - h + j), fill=M_[max(0, (2 if i * lum > 0 else 1) - 1)]) for i in range(-w + 1 + j % 4, w - 2, 5)]
    d.rectangle((x - w - 1, y - h - 2, x + w + 1, y - h + 1), fill=M_[1]); d.line((x - w - 1, y - h - 2, x + w + 1, y - h - 2), fill=M_[3])
    if toit:
        for i in range(-w - 2, w + 3): q = i / w * lum; d.line((x, y - h - toit, x + i, y - h - 2), fill=T[3 if .5 < q < .95 else 2 if q > 0 else 1 if q > -.6 else 0])
        for j in range(5, toit, 5): u = (w + 2) * j / toit; d.line((x - u + 1, y - h - toit + j, x + u - 1, y - h - toit + j), fill=T[1])
        d.line((x, y - h - toit - 3, x, y - h - toit), fill=M_[3])
    elif cren: [d.rectangle((x + i, y - h - 5, x + i + 1, y - h - 2), fill=M_[2 if i * lum > 0 else 1]) for i in range(-w - 1, w + 1, 4)]
    for a, b in fen: d.rectangle((x + a - 1, y - h + b, x + a + 1, y - h + b + 4), fill=c('ffc860')); d.line((x + a, y - h + b - 1, x + a, y - h + b - 1), fill=c('ffc860')); d.point((x + a, y - h + b + 1), fill=c('fff0b0'))
