"""Le marché (essai, en attente du choix de l'utilisateur : comment se limite le nombre de marchands). Un étal par marchand, sur sa place : ouvert (sa toile, la tête de son royaume brodée dessus), fermé (la toile roulée : le marchand est en voyage, ou il dort), libre (l'armature nue : une place à prendre).
python3 marche.py out.png -> la maquette"""
import sys; sys.dont_write_bytecode = True
import functools, math, random
import numpy as np
from PIL import Image
import copies as CO, meubles as M, dehors as DH, briques as BR, facades as F
from dehors import vide, rgb, autour, mets, grille, rect, ell, colle, piece, sol, lettres, fini, planche, trace, parure, sigle, rends, groupe, T_, BOIS, FER, CORDE, LAINE, PLANCHE, PAYS, BALANCE
from meubles import gam, pave, tour
LIVRE = ('.kkkkk.kkkkk.', 'kDDDDDkDDDDDk', 'kDBBBDkDBBBDk', 'kDDDDDkDDDDDk', 'kDBBDDkDBBBDk', 'kCDDDDkDDDDCk', '.kkkkkkkkkkk.')
@functools.lru_cache(None)
def stand(pays='plaines', etat='ouvert', w=60):
    """l'étal d'un marchand : la toile rayée sur ses poteaux, au milieu un grand pan uni où est brodée la tête du royaume ; dessous, son comptoir"""
    a = vide(190, 150); cx, y0 = 95, 136; h0, h1 = 16, 58; T, A_ = PAYS[pays]['tissu'], PAYS[pays]['accent']; Y, X = grille(a); U = X-cx; ouvert = etat == 'ouvert'
    for s in (-1, 1): mets(a, rect(a, cx+s*(w-5)-2, h0, cx+s*(w-5)+2, y0-14), BOIS, np.where(U == s*(w-5)+2, 2, 1))      # les poteaux du fond, à l'ombre
    r = random.Random(3); x = cx-w+4; k = 0; fin = cx+w-4
    while x < fin: l = min((8, 10, 9, 11)[k % 4], fin-x); planche(a, x, y0-19, x+l-1, y0-1, g=k, ton=(2, 1, 2, 3, 1, 2, 2)[k % 7], debout=True); x += l+1; k += 1
    m = rect(a, cx-w+4, y0-19, cx+w-4, y0-16) & (a[..., 3] == 255) & (a[..., :3].sum(-1) > 0); a[m, :3] = (a[m, :3]*.62).astype(int)
    planche(a, cx-w+1, y0-22, cx+w-1, y0-20, g=5, ton=1); [planche(a, cx-w+1, y0-29+j*4, cx+w-1, y0-27+j*4, g=j, ton=(3, 2)[j], trait=j == 0) for j in range(2)]; a[y0-26, cx-w+1:cx+w, :3] = rgb(PLANCHE)[1]
    for u in (-w+6, 0, w-6): a[y0-21, cx+u, :3] = rgb(FER)[4]
    if ouvert:
        lettres(a, cx-w+18, y0-25, BALANCE, T_('CDE', FER, 3)); lettres(a, cx+26, y0-25, LIVRE, T_('BCD', gam('a08a60 d8c89c f6ecd0')))
        if pays in ('plaines', 'port'): [parure(a, cx+s*29, y0, pays) for s in (-1, 1)]
        else: [parure(a, cx+c, y0, pays) for c in ((-30, 30) if pays == 'montagnes' else (0,))]
    elif etat == 'ferme':      # une housse sur le comptoir, liée
        b_ = y0-12+np.round(1.5*np.sin(U*.22)+.8*np.sin(U*.6)).astype(int); m = (np.abs(U) <= w-6) & (Y >= y0-31) & (Y <= b_); mets(a, m, T, np.where(Y < y0-27, 3, np.where((U*3+Y) % 23 < 4, 1, 2))); a[m & (Y >= b_-1), :3] = rgb(A_)[2]
        for u in (-34, 0, 34): c = rect(a, cx+u-1, y0-32, cx+u+1, y0-13); mets(a, c, CORDE, np.where(Y % 3 == 0, 1, 3))
    for s in (-1, 1): piece(a, CO.poteau(y0-h1+3, 8), cx+s*w, y0, True)
    if not ouvert:      # l'armature : les deux chevrons, la perche de devant
        for s in (-1, 1): trace(a, [((cx+s*(w-5), h0, 2), (cx+s*w, h1-3, 2))], CO.POTEAU, cx, h0)
        planche(a, cx-w-4, h1-6, cx+w+4, h1-2, g=2, T=BOIS, ton=3)
        for s in (-1, 1): DH.ligature(a, cx+s*w, h1-4, 4, 3)
    if ouvert:
        q, qx, qy = CO.lanterne(); colle(a, q, cx+w-14-qx, y0-50-qy)
        demi = lambda y: w-1+(y-h0)*5/(h1-h0); f = U/demi(Y); p = np.abs(f)*(w+4); c = 14.5; l = (w+4-c)/6; b = np.where(p <= c, 0, 1+np.floor((p-c)/l)).clip(0, 6).astype(int); u = np.where(b == 0, (f*(w+4)+c)/(2*c), np.where(U > 0, (p-c)/l-(b-1), b-(p-c)/l)); i_ = b*np.sign(U).astype(int)
        creux = np.where(b == 0, 1, np.round(2*np.cos(p*.2))).astype(int); bas = h1+creux; m = (np.abs(f) <= 1) & (Y >= h0) & (Y <= bas); v = (Y-h0)/(h1-h0); onde = .62+.09*np.sin(i_*2.3+1)+.1*(np.abs(u-.5)*2)**2; k = np.where(v < .08, 4, np.where(v < onde, 3, 2)); e = np.where(b == 0, .1, .2)
        k = np.where((u < e) & (v > .08), k-1, k); k = np.where((u > 1-e*1.2) & (v > .14) & (v < onde-.1), 4, k); T1 = b % 2 == 0
        a[autour(m) & ~m] = (0, 0, 0, 255); mets(a, m & T1, T, k, False); mets(a, m & ~T1, LAINE, k, False); g = m & (b == 0) & ((p >= c-2.4) & (p < c-1.2)); a[g, :3] = rgb(A_)[3 if len(A_) > 3 else -1]; sigle(a, cx, h0+14, pays)
        # le feston, et sous l'emblème un pan plus long, en pointe
        d = Y-bas; tour_ = np.abs(u-.5)*np.where(b == 0, 2*c, l); long = np.where(b == 0, 15-np.floor(np.abs(U)*.55).astype(int), 9-np.where(tour_ > l/2-1.5, 3, np.where(tour_ > l/2-2.7, 1, 0))); g = (np.abs(U) <= w+4) & (d > 0) & (d <= long); a[autour(g) & ~g & (d > 0)] = (0, 0, 0, 255); mets(a, g & T1, T, np.where(d == 1, 1, 2), False); mets(a, g & ~T1, LAINE, np.where(d == 1, 0, 1), False); mets(a, g & (d >= long-1), A_, np.where(d == long, 2, 3), False)
        s_ = g & (np.roll(i_, 1, 1) != i_) & (np.abs(U) > 2); a[s_, :3] = 0
        v_ = (a[..., 3] == 0) & (Y >= h1+8) & (Y < y0-24) & (np.abs(U) <= w-3); a[v_] = (0, 0, 0, 84)
    planche(a, cx-w, h0-4, cx+w, h0-1, g=9, T=BOIS, ton=3)
    if etat == 'ferme':      # la toile roulée sur sa perche, trois liens
        m = (np.abs(U) <= w-4) & (Y >= h0-7) & (Y <= h0+5); b = np.floor((np.abs(U)+4)/8.5).astype(int) % 2 == 0; k = np.where(Y < h0-5, 3, np.where(Y < h0-2, 4, np.where(Y < h0+2, 3, np.where(Y < h0+4, 2, 1)))); mets(a, m, T, k); a[m & ~b, :3] = rgb(LAINE)[k][m & ~b]
        for u in (-36, 0, 36): mets(a, rect(a, cx+u-1, h0-8, cx+u+1, h0+6), CORDE, np.where(Y % 3 == 0, 1, 3)); a[h0+7:h0+13, cx+u+1] = (*CORDE[2][:3], 255)
    for s in (-1, 1): mets(a, rect(a, cx+s*(w+2)-1, h0-5, cx+s*(w+2)+1, h0), BOIS, 2)
    sol(a, rect(a, cx-w-9, y0-6, cx+w-4, y0+3)); return fini(a, cx, y0)
@functools.lru_cache(None)
def natte(pays='plaines'):
    """loin de chez lui, un marchand déballe par terre : son tapis, sa malle, son baluchon"""
    a = vide(110, 90); cx, y0 = 55, 70; Y, X = grille(a); T, A_ = PAYS[pays]['tissu'], PAYS[pays]['accent']; q = np.array(M.couverture(74, 34, T, A_, 2)).astype(int); z = rect(a, cx-37, y0-34, cx+36, y0-1); a[autour(z) & ~z] = (0, 0, 0, 255); a[y0-34:y0, cx-37:cx+37] = q
    for s, x in ((-1, cx-38), (1, cx+37)):      # les franges
        for y in range(y0-33, y0-2, 3): u, v = min(x, x+s*3), max(x, x+s*3); a[y-1:y+3, u-(s < 0):v+1+(s > 0)] = (0, 0, 0, 255); a[y:y+2, u:v+1] = (*A_[2][:3], 255)
    i, ox, oy = rends(M.coffre(0, 0), 80, 80); colle(a, i, cx-16-ox, y0-8-oy)
    B = gam('1c1420 3a2434 5c3448 804c5c a87078 d0a09c'); lettres(a, cx+18, y0-8, ('......kk..kk......', '.....kSDkkDSk.....', '......kDDDDk......', '......kccDSk......', '....kkcDDDDSkk....', '...kbcDDSDDDDSk...', '..kbccDDDSSDDDSk..', '..kbccDDDDDSDDDk..', '.kabbccDDDDDDDDDk.', '.kabbcccDDDDDDDck.', '.kaabbbccccccccbk.', '..kaaabbbbbbbbbk..', '...kkkkkkkkkkkk...'), dict(zip('abcdDS', (B[0], B[1], B[2], B[3], B[3], B[4]))))
    sol(a, rect(a, cx-44, y0-8, cx+34, y0+3)); return fini(a, cx, y0)
@functools.lru_cache(None)
def comptoir(part='tout', w=62):
    """l'étal de la guilde, en dur : des piliers et un comptoir de brique, un toit, au fond un mur de petits tiroirs à boutons de cuivre ; l'abeille sur le lambrequin. part : 'fond' (derrière le marchand), 'devant', ou 'tout'"""
    a = vide(200, 170); cx, y0 = 100, 150; Y, X = grille(a); U = X-cx; B, C = BR.cinq('guilde'); T, A_ = PAYS['hors']['tissu'], PAYS['hors']['accent']; O = gam('5a2a10 8a4a1c c07c34 eab45c ffe6a4'); h = 76
    if part != 'devant':
        z0 = y0-30-10; m = rect(a, cx-w+4, y0-30-56, cx+w-4, y0-24); mets(a, m, M.FONCE, 1); r = random.Random(5); y = y0-30-53
        for j in range(6):      # les tiroirs : jamais tout à fait les mêmes, un bouton ou deux
            x = cx-w+7; k = 0
            while x < cx+w-7:
                l = min(r.choice((9, 11, 13, 17)), cx+w-7-x)
                if l < 6: break
                d = rect(a, x, y, x+l-1, y+7); t = r.choice((1, 2, 2, 3)); mets(a, d, PLANCHE, np.where(Y == y, min(4, t+1), np.where(Y == y+7, max(0, t-1), t)), False)
                for u in ((x+l//2,) if l < 15 else (x+4, x+l-5)): a[y+3:y+5, u:u+2, :3] = rgb(O)[3]; a[y+3, u+1, :3] = rgb(O)[4]; a[y+5, u:u+2, :3] = rgb(PLANCHE)[0]
                x += l+1
            y += 9
        a[m & (Y < y0-30-42), :3] = (a[m & (Y < y0-30-42), :3]*.62).astype(int); a[m & (np.abs(U) > w-12), :3] = (a[m & (np.abs(U) > w-12), :3]*.8).astype(int)      # l'ombre du toit
    if part != 'fond':
        L = [pave(-w+6, w-6, -13, -1, 0, 7, C, 'maconne', h=7, l=17, g=(g := groupe()), dt=0), pave(-w+6, w-6, -13, -1.6, 7, 21, B, 'maconne', h=7, l=15, g=g, dt=1, graine=4), pave(-w+4, w-4, -9, 1, 21, 26, C, 'uni', g=groupe(), dt=1)]
        for s in (-1, 1): x = s*w; q = groupe(); L += [pave(x-8, x+8, -3, 2.6, 0, 9, C, 'uni', g=q, dt=1), pave(x-6.5, x+6.5, -11, 1, 9, h-6, B, 'maconne', h=7, l=13, g=q, dt=1, graine=9+s), pave(x-8, x+8, -3, 2.6, h-6, h, C, 'uni', g=q, dt=1)]
        i, ox, oy = rends(L, 190, 160); colle(a, i, cx-ox, y0-oy)
        i, ox, oy = rends(F.toit(-w-6, w+6, 34, h, 'hors', y=0, stade=2, p=.62, e=5, dx=4), 190, 170); colle(a, i, cx-ox, y0-oy)
        yb = y0-h-1+3; long = np.where(np.abs(U) <= 17, 40-np.floor(np.abs(U)*.5).astype(int), 0)
        for c_, l_ in ((-41, 17), (41, 17)):      # deux lambrequins courts, à languettes
            f = np.abs(U-c_) <= l_; d = Y-yb; b_ = np.floor((U-c_+l_)/7.).astype(int); lg = 11-np.where(np.abs((U-c_+l_) % 7-3) > 2, 2, 0); g = f & (d >= 0) & (d <= lg); a[autour(g) & ~g & (d >= 0)] = (0, 0, 0, 255); pr = b_ % 2 == 0; mets(a, g & pr, T, np.where(d < 3, 1, 2), False); mets(a, g & ~pr, LAINE, np.where(d < 3, 1, 2), False); mets(a, g & (d >= lg-1), A_, np.where(d == lg, 2, 3), False)
        lettres(a, cx-w+24, y0-26, BALANCE, T_('CDE', O, 2)); lettres(a, cx+31, y0-25, LIVRE, T_('BCD', gam('a08a60 d8c89c f6ecd0')))
        parure(a, cx, y0-2, 'hors')
        for s in (-1, 1): q, qx, qy = CO.lanterne(); colle(a, q, cx+s*(w)-qx, y0-32-qy)
        i = Image.new('RGBA', (60, 60)); ox, oy = 30, 30
        ec = ((U/14.5)**2+((Y-(y0-h-20))/14.5)**2) <= 1; mets(a, ec, O, np.where(U*.5-(Y-(y0-h-20)) > 3, 2, 1)); ec2 = ((U/12.3)**2+((Y-(y0-h-20))/12.3)**2) <= 1; mets(a, ec2, T, np.where(U*.5-(Y-(y0-h-20)) > 2, 2, 1)); sigle(a, cx, y0-h-20-11, 'guilde')
        sol(a, rect(a, cx-w-16, y0-8, cx+w, y0+3))
    return fini(a, cx, y0)
# ─── ce qui habite une place : ce qui sert au marché ───
@functools.lru_cache(None)
def mat(pays='plaines'):
    """un mât de place : le poteau de l'île, une traverse, la bannière du royaume"""
    import fort as FO
    a = vide(80, 150); cx, y0 = 40, 136; Y, X = grille(a); planche(a, cx-14, y0-104, cx+14, y0-101, g=4, T=BOIS, ton=3); piece(a, CO.poteau(112, 8), cx, y0, True); e = FO.etendard(pays, 58); colle(a, e, cx-e.width//2, y0-101)
    mets(a, rect(a, cx-8, y0-5, cx+7, y0-1), M.PIERRE, np.where(Y == y0-5, 4, np.where(X > cx+3, 3, 2))); sol(a, rect(a, cx-17, y0-4, cx+5, y0+2)); return fini(a, cx, y0)
@functools.lru_cache(None)
def tas(var=0):
    """ce qu'un marchand décharge à côté de son étal : des caisses clouées, un tonneau, des sacs, un panier"""
    a = vide(100, 90); cx, y0 = 50, 72
    if var == 0:
        for x, y, l, h in ((-15, 0, 28, 17), (-17, -17, 21, 13)):      # des caisses clouées : le corps, un cadre plus clair, une écharpe
            g = groupe(); L = [pave(x-l/2, x+l/2, -14, 0, 0, h, PLANCHE, lame=5, g=g, dt=1)]+[pave(x-l/2, x+l/2, 0, 1.4, z, z+3, M.CHENE, g=(q := groupe()), dt=1) for z in (0, h-3)]+[pave(u, u+3.4, 0, 1.6, 0, h, M.CHENE, axe='z', g=groupe(), dt=1) for u in (x-l/2, x+l/2-3.4)]
            i, ox, oy = rends(L, 90, 80, bas=6); colle(a, i, cx-ox, y0+y-oy)
        i, ox, oy = rends(M.tonneau(16, -2), 90, 80, bas=6); colle(a, i, cx-ox, y0-oy); sol(a, rect(a, cx-36, y0-5, cx+20, y0+2))
    else:
        im = Image.fromarray(a.astype(np.uint8)).copy(); [M.colle_(im, cx+u, y0+v, M.SAC) for u, v in ((-12, -12), (10, -12), (-1, -2))]; a = np.array(im).astype(int); sol(a, ell(a, cx-6, y0-3, 30, 7))
    return fini(a, cx, y0)
def scene(coin, objets, gens, poses, out, e=2, m=140):
    """la vraie place, avec ce qu'on y pose : la maquette ne touche pas au plan de l'île. poses : (image, x, y) en pixels"""
    import plan as PL, monde as MO
    garde = PL.OBJETS; PL.OBJETS = objets
    try: c = MO.lieu(*coin)
    finally: PL.OBJETS = garde
    for f, x, y in poses:
        x += m; y += m; c.mets(y, f if f.__code__.co_argcount else (lambda I, f=f, x=x, y=y: DH.dans(I, f(), x, y)))
    for i, x, y, v in gens: c.qui(i, x+m, y+m, v)
    a = c.rend().convert('RGB'); a.resize((a.width*e, a.height*e), 0).save(out)
def plaines(out):
    P = lambda f, *k: (lambda: f(*k))
    scene((91.4, 58.2, 95.9, 62.7), [('puits', 93.75, 61.1), ('reverbere', 92.3, 62.35), ('reverbere', 95.1, 61.6)], [('perrine_troquet', 200, 196, 'S'), ('ysengrin_bonmarche', 372, 566, 'S'), ('mahiet_bourse', 262, 300, 'NO'), ('mordrec_sombrelame', 214, 262, 'N'), ('fulk_ronce', 420, 628, 'NO'), ('odilon_fourre', 440, 360, 'E')],
        [(P(stand, 'plaines', 'ouvert'), 200, 218), (P(stand, 'plaines', 'ferme'), 430, 218), (P(stand, 'plaines', 'libre'), 200, 520), (P(natte, 'montagnes'), 372, 610), (P(tas, 0), 312, 212), (P(tas, 1), 540, 222), (P(mat, 'plaines'), 590, 330), (P(mat, 'plaines'), 118, 330)], out)
def melange(out):
    """l'idée du 28/12 au soir (« une étale genre bleu au royaume des plaines ») : l'armature est à la place, la toile est au marchand et porte les couleurs de chez lui"""
    P = lambda f, *k: (lambda: f(*k))
    scene((91.4, 58.2, 95.9, 62.7), [('puits', 93.55, 60.7), ('reverbere', 92.3, 62.35), ('reverbere', 95.1, 60.7)], [('perrine_troquet', 200, 196, 'S'), ('alan_comptoir', 430, 196, 'S'), ('mahiet_bourse', 476, 508, 'S'), ('mordrec_sombrelame', 214, 262, 'N'), ('fulk_ronce', 440, 268, 'N'), ('odilon_fourre', 300, 440, 'O'), ('agnes_rudebrise', 500, 578, 'NO')],
        [(P(stand, 'plaines'), 200, 218), (P(stand, 'port'), 430, 218), (P(stand, 'plaines', 'libre'), 200, 520), (P(stand, 'montagnes'), 476, 530), (P(tas, 0), 312, 212), (P(tas, 1), 540, 222), (P(tas, 0), 592, 526), (P(mat, 'plaines'), 590, 330), (P(mat, 'plaines'), 118, 330)], out)
def guilde(out):
    P = lambda f, *k: (lambda: f(*k)); q = []
    for x in (220, 470): q += [(lambda I, x=x: DH.dans(I, comptoir('fond'), x+140, 420), x, 240), (P(comptoir, 'devant'), x, 280)]
    scene((51, 55.6, 55.8, 58.8), [], [('ysengrin_bonmarche', 220, 246, 'S'), ('pacome_batier', 470, 246, 'S'), ('alan_comptoir', 250, 330, 'N'), ('rosalie_ablette', 420, 390, 'NE')], q+[(P(tas, 0), 348, 272), (P(tas, 1), 580, 280), (P(mat, 'guilde'), 640, 330), (P(mat, 'guilde'), 104, 330)], out)
if __name__ == '__main__': (guilde if 'guilde' in sys.argv else melange if 'melange' in sys.argv else plaines)(sys.argv[1])
