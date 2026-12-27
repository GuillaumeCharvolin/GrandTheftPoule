"""Le tissage, l'atelier du tisserand (montagnes), sur le modèle des autres (`salle.py`). Ce qui dit où l'on est : les grands métiers à tisser debout, et le coin de la teinture, le rouge et le bleu du royaume.
Un seul poste, un seul outil (l'aiguille et son fil), un seul geste : des petits points, l'étoffe monte à peine ; il lève l'aiguille au-dessus de sa tête, boum, elle se tisse d'un coup jusqu'en haut, le rouleau saute dans sa main. C'est toujours la même étoffe : une armure ou un sac, l'inventaire le dit (l'utilisateur, 27/12).
Les meubles sont contre les murs, l'allée de droite reste vide.
python3 tissage.py -> tisserand.gif ; `cycle` -> tisserand.png ; `vue <png> <t>` ; `geste <png> <t,...>`"""
import sys; sys.dont_write_bytecode = True
import functools, math, os, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from salle import *
from volumes import ROUGE, BLEU, TOILE, rondin
import berger as BE
W_, H_ = 440, 330; PORTE = (196, 236); PAS = 42      # de ses pieds au milieu de son métier
_o = lambda x, y, id_, n, t: ((x, y), ('tisserand', 'montagnes', id_), n, t)      # ses pieds, qui, le niveau de son aiguille, son décalage
TISSERANDS = (_o(82, 168, 'berthilde_fuseau', 3, 0), _o(178, 168, 'evrard_rabot', 2, 78), _o(274, 168, 'gisele_toison', 1, 104), _o(82, 240, 'eudes_grattepapier', 1, 130), _o(178, 240, 'isembard_crouton', 3, 26), _o(274, 240, 'oriane_truelle', 2, 52))
VENDEUR = ('tisserand', 'montagnes', 'hersent_martelot'); COMPTOIR = (312, 432, 292); COFFRE = (411, 261); CUVES = ((158, 94, ROUGE), (192, 94, BLEU))
LAINE = [BE.LAINE[0], *BE.LAINE]
# ─── les fils et l'étoffe ───
LARGE, BAS, HAUTE = 13, 13, 24      # la moitié de sa largeur ; du pied du métier au premier rang ; combien de rangs
def motif(u, v):
    """la couleur de l'étoffe, au fil u (0 : le milieu), au rang v depuis le bas : des bandes bleues à losanges clairs sur le rouge"""
    z, a = v % 12, abs(u); l = 1 if u > 7 else -1 if u < -8 else 0
    if z in (0, 6): return TOILE[3+l]
    if z < 6: return TOILE[4] if abs(a % 6-3)+abs(z-3) == 1 else BLEU[2+l]
    return ROUGE[4] if abs((a+3) % 6-3)+abs(z-9) < 1 else ROUGE[1] if abs((a+3) % 6-3)+abs(z-9) == 2 else ROUGE[3+min(0, l)]
def fils(im, x, y, h, impairs=False):
    """les fils tendus au-dessus du rang h ; impairs : seulement ceux qui passent devant l'aiguille"""
    px = im.load()
    for u in range(-LARGE, LARGE+1):
        for v in range(h, HAUTE+1):
            if impairs and u % 4: continue
            px[x+u, y-BAS-v] = N if abs(u) == LARGE else (TOILE[4] if u > 4 else TOILE[3]) if u % 2 == 0 else TOILE[0]
def etoffe(im, x, y, h):
    px = im.load()
    for v in range(h):
        for u in range(-LARGE, LARGE+1): px[x+u, y-BAS-v] = N if abs(u) == LARGE else motif(u, v)
# ─── la pièce ───
def rouet(im, x, y):
    """le rouet : la laine y devient du fil ; la roue, son banc, la quenouille"""
    k = Image.new('RGBA', (64, 56)); d = ImageDraw.Draw(k); X, Y = 40, 26; a = np.array(k)
    for p, q, r in (((14, 40), (56, 46), 4), ((18, 42), (14, 53), 2), ((50, 46), (54, 54), 2), ((36, 44), (36, 54), 2), ((37, 42), (39, 26), 2), ((17, 40), (15, 18), 2)): d.line((*p, *q), fill=FONCE[3], width=r)
    d.line((14, 39, 56, 45), fill=CHENE[3]); a = np.array(k); yy, xx = np.mgrid[0:56, 0:64]; D = np.hypot(xx-X, yy-Y); roue = np.abs(D-13) < 1.6; L = (xx-X)*.5-(yy-Y)*.8
    for i, c in enumerate(CHENE[1:5]): a[roue & (L > (-99, -7, 1, 8)[i])] = c
    k = Image.fromarray(a); px = k.load(); S = {(i, j): px[i, j] for i in range(64) for j in range(56) if px[i, j][3]}
    for i, j in list(S):
        for v in A.voisins((i, j)): v in S or S.__setitem__(v, N)
    for n in range(8):      # les rayons, le moyeu
        for r in range(2, 11): u, v = X+round(r*math.cos(n*math.pi/4+.4)), Y+round(r*math.sin(n*math.pi/4+.4)); S[u, v] = CHENE[3 if n in (6, 7, 5) else 2]
    for i in range(-2, 3):
        for j in range(-2, 3): abs(i)+abs(j) < 4 and S.__setitem__((X+i, Y+j), N if abs(i) == 2 or abs(j) == 2 else CHENE[4] if i+j < 1 and i >= 0 else CHENE[2])
    for i, c in enumerate(range(18, 40)): S[c, 20-round(i*.33)] = ROUGE[3]      # le fil, de la quenouille à la roue
    colle(im, x-32, y-54, S); laine(im, x-32+15, y-54+16, ((0, 0, 5), (1, -5, 4)))
def laine(im, x, y, B_):
    """de la laine brute : des boules, la lumière en haut à droite"""
    S = {}
    for a, b, r in B_:
        for i in range(-r, r+1):
            for j in range(-r, r+1):
                if i*i+j*j <= r*r+1: l = (.55*i-.8*j)/r; S[a+i, b+j] = LAINE[4 if l > .35 else 3 if l > -.35 else 2 if l > -.8 else 1]
    for q in list(S):
        for v in A.voisins(q): v in S or S.__setitem__(v, N)
    colle(im, x, y, S)
@functools.lru_cache(None)
def piece():
    S = Salle(W_, H_, PORTE, (64, 300), (11, 112, 238, 362, 429), tissu=ROUGE, accent=BLEU)
    # au fond, la teinture : le bain rouge, le bain bleu, les étoffes qui sèchent au-dessus
    for x, y, T in CUVES: S.pose(y, M.cuve(x, y, T))
    S.pose(0, M.barre_au_mur(134, 216, FOND, 47)); [S.peint(lambda im, _, x=x, T=T, h=h: colle(im, x, FOND-46, M.drap(T, h, h))) for x, T, h in ((150, ROUGE, 18), (175, LAINE, 15), (200, BLEU, 19))]; [S.pose(0, M.lanterne(a, FOND+3, 30)) for a in (112, 238)]
    # contre le mur de droite, le rouet ; en bas à gauche, ce qu'on livre : la laine et le lin ; à droite, le comptoir et le coffre
    S.peint(lambda im, _: rouet(im, 402, 172), 172)
    S.pose(314, M.panier(26, 314)); S.peint(lambda im, _: laine(im, 26, 314-19, ((-5, 0, 4), (5, 0, 4), (0, 1, 5), (-2, -4, 4), (3, -5, 4))), 314)
    S.peint(lambda im, _: (im.alpha_composite(Image.new('RGBA', (32, 5), (0, 0, 0, 80)), (46, 311)), tas(im, 63, 314, [botte(g, 'lin') for g in range(3)], (2, 1))), 314)
    a, b, c = COMPTOIR; S.pose(c, M.comptoir(a, b, c, tissu=ROUGE, accent=BLEU)); S.pose(COFFRE[1], M.coffre(*COFFRE)); S.tapis()
    for (x, y), *_ in TISSERANDS: S.pose(y-1, M.metier(x+PAS, y)); S.peint(lambda im, _, x=x, y=y: fils(im, x+PAS, y, 0), y-1)
    return S
def image(t): return piece().image([(y, lambda im, a=((x, y), qui, n, dec), g=g: etape(im, *a[0], a[1], a[2], (t+a[3]) % L_, g)) for g, ((x, y), qui, n, dec) in enumerate(TISSERANDS)]+[(COMPTOIR[2]-21, lambda im: debout(im, 362, COMPTOIR[2]-21, VENDEUR))])
# ─── le geste ───
# la vue du corps, son pas, son avancée ; l'aiguille : la main qui la tient (x, hauteur), son angle ; l'autre main
POSES = {'repos': ('E', None, 0, (9, 11, 22.5), (-1, 11)), 'pose': ('E', 4, 2, (7, 10, 22.5), (17, 14)), 'prêt': ('E', None, 0, (14, 15, 90), (-2, 11)), 'lève': ('E', None, -1, (14, 17, 67.5), (-2, 11)), 'tape': ('E', 4, 3, (18, 15, 90), (-3, 11)), 'rebond': ('E', None, 1, (15, 15, 90), (-2, 11)),
         'élan': ('E', 0, -2, (13, 27, 0), (-2, 11)), 'haut': ('SE', 0, -4, (7, 32, -45), (-9, 11)), 'descend': ('E', None, 1, (15, 28, 45), (-2, 11)), 'boum': ('E', 4, 6, (18, 17, 90), (-3, 11)), 'recul': ('E', None, 0, (15, 18, 45), (-2, 11)), 'attrape': ('SE', 0, -1, (-9, 10, -22.5), (16, 19)), 'montre': ('SE', None, -2, (-9, 10, -22.5), (17, 17)), 'range': ('E', None, -1, (9, 11, 22.5), (6, 11))}
RANGS = (3, 4, 4, 5, 5, 6, 6)      # l'étoffe, point après point : elle monte à peine
ROULEAU, PELOTE = M.etoffe(ROUGE, BLEU), M.pelote(ROUGE)
def etape(im, X, Y, qui, niveau, t, g=0):
    """un tisserand et son métier (X, Y : ses pieds), à l'instant t de son travail (après la fin : il souffle)"""
    nom, q, i, c = moment(t); vue, pas, d, (sx, sz, an), (ax, az) = POSES[nom]; x = X+d; me, ou, id_ = qui; P = O.dessin_main(O.main_de(me, ou, 0, id_)); loin = nom in ('attrape', 'montre'); B_ = X+PAS
    h = 0 if t < 9 or t >= PART else 3 if t < ARRIVE else RANGS[min(q+(i >= 3), 6)] if c < 0 else min(HAUTE+1, 6+(c+1)*5)
    travaille = nom in ('prêt', 'lève', 'tape', 'rebond', 'élan', 'haut', 'descend', 'boum', 'recul')
    main = lambda m: colle(im, round(x+m[0])-1, round(Y-m[1])-1, P); aiguille = lambda: colle(im, x+sx-1, Y-sz-1, dessin('aiguille au métier' if travaille else 'aiguille', niveau, 1 if an >= 0 else -1, abs(an)))
    h and etoffe(im, B_, Y, h); im.alpha_composite(A.ombre(), (x-9, Y-2))
    if nom == 'haut' or loin: aiguille(); main((sx, sz))
    if nom == 'repos' or travaille: main((ax, az))
    im.alpha_composite(B.corps(me, ou, vue, pas, qui=id_), (x-16, Y-36))
    if 3 <= t < 9: colle(im, *(round(v) for v in arc((x+17, Y-15), (B_-6, Y-BAS+2), (t-2)/6, 9)), PELOTE)      # la pelote part dans les fils
    if nom == 'montre': colle(im, x+ax+4, Y-az-2, ROULEAU)
    if not loin and nom != 'haut': aiguille(); nom in ('tape', 'boum', 'rebond') and h <= HAUTE and fils(im, B_, Y, h, True); main((sx, sz))
    if not (nom == 'repos' or travaille): main((ax, az))
    T = [ROUGE[4], TOILE[4], ROUGE[3]]
    for k in range(COUPS): eclats(im, B_-LARGE-4, Y-BAS-4, Y+4, t-(ARRIVE+len(TOC)*k+3), 2, .5, k+g*9, T)
    for s in (-1, 1): eclats(im, B_+s*19, Y-BAS-18, Y+6, c, 6, 1, 40+g+s, T)      # de chaque côté : rien sur l'étoffe
    if 0 <= c < 3: eclair(im, B_, Y-BAS-10, c)
    if PART <= t < ATTRAPE: colle(im, *(round(v) for v in arc((B_, Y-BAS-6), (X+17, Y-20), (t-PART+1)/VOL, 24)), ROULEAU)
    if 0 <= t-ATTRAPE < 4: brille(im, x+ax+9, Y-az-9, t-ATTRAPE)
def cadre(k): (x, y), _, _, dec = TISSERANDS[k]; return lambda t: image((t-dec) % L_), x-28, y-74      # ce qu'on découpe pour montrer un geste
def cycle(): planche('tisserand.png', [cadre(k) for k in (2, 1, 0)], [('le fil', 6), ('les premiers rangs', 14), ('des petits points', ARRIVE+len(TOC)+3), ('il prend son élan', FORT_+7), ('boum', FORT_+CHOC+2), ('ça saute', PART+6), ("l'étoffe", ATTRAPE+5)])
if __name__ == '__main__' and 'geste' in sys.argv:
    T = [int(q) for q in sys.argv[3].split(',')]; f, a, b = cadre(0); w, h = 100, 92; W = Image.new('RGBA', (w*5, h*((len(T)+4)//5))); [W.alpha_composite(f(t).crop((a, b-4, a+w, b-4+h)), (j % 5*w, j//5*h)) for j, t in enumerate(T)]; W.resize((W.width*3, W.height*3), 0).convert('RGB').save(sys.argv[2])
elif __name__ == '__main__' and 'vue' in sys.argv: image(int(sys.argv[3])).resize((W_*4, H_*4), 0).convert('RGB').save(sys.argv[2])
elif __name__ == '__main__' and 'cycle' in sys.argv: cycle()
elif __name__ == '__main__': O.gif('tisserand.gif', [image(t).resize((W_*2, H_*2), 0) for t in range(L_)], 50, 18)
