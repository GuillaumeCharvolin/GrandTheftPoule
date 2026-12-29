"""La poule d'or en mouvement (R, 29/12 : « faire les animations dans toutes les directions de la paonne et l'oiseau de feu »). Quatre animations, huit directions : marcher, picorer, s'affoler (elle court en battant des ailes), pondre.
Chaque poule est faite de pièces dessinées à la main pour cinq vues (S, SE, E, NE, N) ; les trois autres se retournent, puis chaque rang reprend sa lumière de gauche à droite : le jour vient toujours d'en haut à droite.
Repère : (0, 0) le milieu de ses pattes, au sol ; y monte vers le négatif. Les lettres : celles de `poule_d_or.py` ; en plus, l : un trait d'ombre qui reste à sa place quand on retourne ; W : l'éclat de l'œil ; X : le noir.
python3 poule_anime.py <paonne|feu|promenade|petite|portee> <gif>"""
import sys, math, os, random; sys.dont_write_bytecode = True
import numpy as np
from PIL import Image, ImageDraw
from poule_d_or import T as TONS
ICI = os.path.dirname(os.path.abspath(__file__))
C = {**TONS, 'l': TONS['b'], 'W': (255, 255, 255), 'X': (0, 0, 0)}
OMBRE = {'e': 'd', 'd': 'c', 'c': 'b', 'G': 'g', 'w': 'e'}      # le dos des plumes : un ton plus sombre
sombre = lambda G: tuple(''.join(OMBRE.get(q, q) for q in l) for l in G)
DIRS = ('S', 'SE', 'E', 'NE', 'N', 'NO', 'O', 'SO'); MIROIR = dict(NO='NE', O='E', SO='SE')
VERS = dict(S=(0, 1), SE=(.8, .55), E=(1, 0), NE=(.8, -.55), N=(0, -1))
# ─── les pièces : (x, y du coin haut gauche, les rangs) ───
FACE = ('..cddde..', '.cddddde.', 'ckWdddkWe', 'ckkoOokke', 'ccddoddde', '.ccdRdde.', '...cdd...'); BIAIS = ('.ccddde.', 'cckWdkWe', 'cckkdkke', 'ccdddOOO', '.ccddoO.', '...cRR..'); PROFIL = ('.cddee..', 'cddkWe..', 'cddkkeOO', 'cdddeo..', '...RR...', '....R...')
FUITE = ('.cddee.', '.cdddk.', '.cdddkO', '.ccddd.', '.ccddd.', '.bccdd.', '.bccdd.'); NUQUE = ('.cddde.', '.cddde.', '.ccdde.', '.ccddd.')
CORPS = dict(
 S=(-4, -5, ('.cdddddde', 'lcdddddel', 'lbcddddel', '.bccddde.', '..bbccd..')),
 SE=(-6, -5, ('....cddddd..', '..ccdddddde.', '.bcdlllddddee', '.bbcccdlddde', '...bbcccdd..')),
 E=(-7, -5, ('......ccddd..', '.....cdddddd.', '.bbcdllldddee', '..bccddldddee', '...bbbcccdd..')),
 NE=(-5, -5, ('...ccddddd.', '..ccdddddde', '.bccdddddde', '.bbcccdddd.', '..bbbccc...')),
 N=(-4, -5, ('.cdddddde', 'ccdddddde', 'bccddddde', '.bccdddd.', '..bbccc..')))
def tetes(crete):
    """la même tête pour les deux, sous sa crête ; crete : par vue"""
    return {v: (x, y, crete[v]+t) for v, x, y, t in (('S', -4, -11, FACE), ('SE', -1, -10, BIAIS), ('E', 1, -10, PROFIL), ('NE', 0, -10, FUITE), ('N', -3, -11, NUQUE))}
R_ = ('..pRp..', '..RRR..'); Rs = ('...pRp...', '...RRR...'); Fs = ('..p.p.p..', '...RRR...'); Rb = ('..pRp..', '..RRRR.')
F_ = ('.p.p.p.', '..RRR..'); Fb = ('.p..p..', '..RRR..')
ROUE = ('....eee...eee....', '.ee.dGd...dGd.ee.', 'dGdd.dd...dd.ddGd', '.ddd.ddl.ldd.ddd.', 'ee.cdldlllldldc.ee'[:17], 'dGddlcllllllcddGd'[:17], '.cddllclllcllddc.', '..ccllllllllcc...', '....lll...lll....')
ROUE = ('....eee...eee....', '.ee.dGd...dGd.ee.', 'dGdd.dd...dd.ddGd', '.ddd.ddl.ldd.ddd.', 'ee.cdldl.ldldc.ee', 'dGddlclllllclddGd', '.cddllclllclldde.', '..ccllllllllldd..', '....llll.llll....')
ROUEB = ('....eee.eee......', '.ee.dGd.dGd.ee...', 'dGde.dd.dd.dGd...', '.dddl.dld.ddd....', 'ee.cdlcldlde.....', 'dGddlclcllde.....', '.cddllcllll......', '..ccllll.........')
ROUEP = ('....eee.eee.', '.ee.dGd.dGd.', 'dGde.dd.dd..', '.dddl.dld...', 'ee.cdlcld...', 'dGddlclcl...', '.cddllcll...', '..ccllll....')
DOS = ('....ddd...ddd....', '.dd.cgc...cgc.dd.', 'cgcc.cc...cc.ccgc', '.ccc.ccb.bcc.ccc.', 'dd.bccbc.cbccb.dd', 'cgcbbccbcbccbbcgc', '.bccbbcbcbcbbccc.', '..bbccbcccbccbb..', '....bbccbccbb....')
DOSB = ('....ddd.ddd.....', '.dd.cgc.cgc.dd..', 'cgcc.cc.cc.cgc..', '.ccc.ccb.b.cc...', 'dd.bccbc.cbc....', 'cgcbbccbcbcb....', '.bccbbcbcbc.....', '..bbccbccb......')
JET = ('..eeee.......eeee..', '.dd..eee...eee..de.', 'cd.ee..dd.dd..ee.de', 'c.dddd..d.d..dddd.d', 'c.d..dd.ddd.dd..d.d', 'c.c...ddddddd...d.c', 'b.c....ddddd....c.c', '..b.............c..')
JETP = ('...eeeee.....', '..dd...eee...', '.cd..ee..ddd.', '.c.dddeee.dde', '..cd...ddd.dd', '..c.ddd..cc..', '...cc.cdcc...', '...b...bcc...')
JETB = ('...eeeee..eee....', '..dd...eee..dd...', '.cd..ee..ddd.dd..', '.c.dddeee.ddd.d..', '..cd...ddd.dd.c..', '..c.ddd..ccd.....', '...cc.cdcc.......', '...b...bcc.......')
TRAINE = ('....eee.eee....', '..eeddd.dddee..', '.dd.cdd.ddc.de.', 'cd.cd.ddd.dd.dd', 'c.cd.cd.dd.dd.d', 'c.c..cd.dd..d.c', 'b.c..c...d..c.c', '..b..c...c..c..', '.....b...b.....')
TRAINEB = ('.....eeee......', '...eedd.dee....', '..dd..dd.dde...', '.cd.eed.ddd.d..', '.c.dd.dd.dd.c..', 'cd.d..d..d.....', 'c.cd.cd..c.....', 'b.c..c..c......', '..b..b.........')
POULES = dict(
 paonne=dict(tete=tetes(dict(S=Rs, SE=Rb, E=Rb, NE=Rb, N=R_)), queue=dict(S=(-8, -11, ROUE), SE=(-10, -11, ROUEB), E=(-9, -11, ROUEP), NE=(-11, -10, DOSB), N=(-8, -10, DOS))),
 feu=dict(tete=tetes(dict(S=Fs, SE=Fb, E=Fb, NE=Fb, N=F_)), queue=dict(S=(-9, -11, JET), SE=(-12, -11, JETB), E=(-12, -10, JETP), NE=(-12, -9, sombre(TRAINEB)), N=(-7, -9, sombre(TRAINE)))))
PIQUE = ('.cddd...', 'cddddRp.', '.cdkWRRp', '..dkkdR.', '..RdOo..', '....O...')      # de profil, la tête en bas
AILE = dict(haut=('ee.....', 'ddee...', 'cdddee.', '.cddddd', '..ccddd', '...lll.'), plat=('eeddd..', 'ccdddd.', '.llllll'), bas=('.llll..', '.cdddd.', 'cdddd..', 'cddd...', 'bcc....'))
FACE_AILE = dict(haut=('ee...', 'dee..', 'cdde.', '.cddd', '..ccd'), plat=('eeddd', 'ccddd', '.llll'), bas=('..ldd', '.cddd', '.cdd.', 'ccd..', 'bc...'))
OEUF = ('.de.', 'cdwe', 'cdde', 'bcdd', '.bc.')
TONS_ = 'bcdew'
def retourne(p):
    """la pièce retournée ; chaque rang garde ses tons dans le même ordre, de gauche à droite"""
    x, y, G = p; w = max(map(len, G)); S = []
    for l in G:
        l = l.ljust(w, '.'); m = list(l[::-1]); o = [q for q in l if q in TONS_]; i = iter(o); m = [next(i) if q in TONS_ else q for q in m]; S.append(''.join(m).replace('Wk', 'kW'))
    return (-(x+w-1), y, tuple(S))
def endormi(G): return tuple(l.replace('kW', 'dd') if 'kW' in l else l.replace('kk', 'aa') for l in G)
def image(nom, vue, anim, t, W=40, H=34):
    """une image : le nom, la vue, l'animation, le numéro de l'image ; (W/2, H-7) : ses pattes au sol"""
    mir = vue in MIROIR; v = MIROIR.get(vue, vue); ux, uy = VERS[v]; P = POULES[nom]; D = {}; dos = v in ('N', 'NE'); profil = v == 'E'
    Q_ = set()      # les pixels de la queue : la tête s'en détache par un trait noir, pas du corps
    def met(p, dx=0, dy=0, trait=False, seul=False):
        if mir: p = retourne(p); dx = -dx
        x, y, G = p; Q = {(x+i+dx, y+j+dy): q for j, l in enumerate(G) for i, q in enumerate(l) if q != '.'}
        if trait:
            for (a, b) in list(Q):
                for n in ((a+1, b), (a-1, b), (a, b+1), (a, b-1)):
                    if n not in Q and D.get(n, 'O') not in 'oO' and (not seul or n in Q_): D[n] = 'X'
        D.update(Q)
    def patte(x, avance, leve, bob, court=False):
        fx, fy = round(avance*ux), max(0, round(avance*uy*.45))-leve; X = x+fx
        for y in range(-2+bob, fy): a = x+round(fx*max(0, (y+2-bob))/max(1, fy+2-bob)); D[(-a if mir else a), y] = 'o'
        for i, q in ((0, 'o'), (1, 'O')): a = X+i; D[(-a if mir else a), fy] = ('O' if q == 'o' else 'o') if mir else q
    def cou(a, b, e=2):
        """le cou, quand la tête descend : un trait épais du corps à la tête"""
        n = max(abs(b[0]-a[0]), abs(b[1]-a[1]), 1)
        for i in range(n+1):
            x, y = a[0]+(b[0]-a[0])*i/n, a[1]+(b[1]-a[1])*i/n
            for j in range(-e, e+1): X = round(x)+j; D[(-X if mir else X), round(y)] = ('e' if j == e else 'c' if j == -e else 'd') if not mir else ('c' if j == e else 'e' if j == -e else 'd')
    bob = tq = 0; th = (0, 0); ailes = None; tete = P['tete'][v]; assis = 0; oeuf = None; saut = 0
    if anim == 'marcher':
        t %= 8; B = (0, -1, -1, -1, 0, -1, -1, -1); bob = B[t]; tq = B[t-1]; k = (1, 1, 0, 0)[t % 4]; th = (round(k*ux), round(k*uy)); f = 2*math.pi*t/8; pas = [(2.4*math.cos(f+q), round(max(0, -math.sin(f+q)))) for q in (0, math.pi)]
    elif anim == 'picorer':      # elle regarde, descend, deux coups de bec, elle remonte
        t %= 12; n = (0, 0, .5, 1, .8, 1, .8, 1, .5, 0, 0, 0)[t]; pas = [(0, 0)]*2; tq = -1 if n > .4 else 0
        if profil and n >= .8: tete = (3, -5 if n == 1 else -6, PIQUE); th = (0, 0)
        else: th = (round(n*(3 if ux else 0)), round(n*(4 if not dos else 3)))
        if t in (10, 11) and not dos: th = (0, -1)
    elif anim == 'affoler':
        t %= 8; f = 2*math.pi*t/4; saut = (0, -1, -2, -1)[t % 4]; bob = tq = saut; pas = [(3*math.cos(f+q), max(0, round(2*-math.sin(f+q)))-saut*0) for q in (0, math.pi)]; ailes = ('haut', 'plat', 'bas', 'plat')[t % 4]; th = (round(ux*(t % 2)), round(uy*(t % 2)))
    else:      # pondre : elle s'assoit, ferme l'œil, tremble, se relève : l'œuf
        t %= 20; pas = [(0, 0)]*2
        if t < 13: assis = 1 if 1 <= t else 0; bob = tq = assis; tete = (tete[0], tete[1], endormi(tete[2])) if 2 <= t < 12 else tete; saut = 0; th = (0, 1 if t in (4, 5) else 0) if t < 7 else ((1 if t % 2 else 0), 0) if t < 12 else (0, 0); tq += -1 if t in (8, 10) else 0
        else: ailes = 'plat' if t in (13, 14) else None; bob = tq = -1 if t == 13 else 0; oeuf = t; th = (0, -1) if t < 17 else (0, 0)
    O_ = dict(E=(-14, 0), SE=(-13, -1), S=(-11, 1), NE=(-10, 3), N=(8, 2))[v]
    def pond():
        if oeuf is not None: met((O_[0], O_[1]-4, OEUF), trait=True)
    if oeuf is not None and not dos and v != 'S': pond()
    q = P['queue'][v]; qx = -round(ux*(1 if anim == 'marcher' and t % 4 == 3 else 0))
    if not dos: met(q, qx, tq); Q_ |= set(D)
    if not assis: [patte(x, a, l, bob) for x, (a, l) in zip({'E': (-1, -1), 'SE': (-2, 0), 'NE': (-1, 1)}.get(v, (-2, 1)) if anim in ('marcher', 'affoler') else (-2, 1), pas)]
    C_ = CORPS[v]
    def corps_():
        x, y, G = retourne(C_) if mir else C_; return {(x+i, y+j+bob) for j, l in enumerate(G) for i, c in enumerate(l) if c != '.'}
    def aile(derriere):
        if not ailes: return
        dy = dict(haut=-10, plat=-6, bas=-5)[ailes]
        if v in ('S', 'N'):
            G = FACE_AILE[ailes]; met((-8, dy, G), 0, bob, True); r = retourne((0, 0, G)); D_ = {}; xs = max(map(len, G)); g2 = tuple(l.ljust(xs, '.') for l in r[2])
            met((4, dy, g2), 0, bob, True)
        elif not derriere: met((-6 if v != 'NE' else -4, dy, AILE[ailes]), 0, bob, True)
    if v in ('S', 'N'): aile(True)
    met(C_, 0, bob, True); Q_ -= corps_()
    if tete[2] is PIQUE: cou((4, -4), (5, -4+tete[1]+5))
    elif th[1] > 2 and profil: cou((3, -5), (3+th[0], -6+th[1]))
    if not dos: aile(False) if v not in ('S', 'N') else None
    met(tete, th[0], th[1]+(bob if tete[2] is not PIQUE else 0), not dos, True)
    if dos: met(q, qx, tq, True); aile(False) if v == 'NE' else None
    if oeuf is not None and (dos or v == 'S'): pond()
    a = np.zeros((H, W, 4), np.uint8); cx, cy = W//2, H-7
    for (x, y), c in D.items():
        if 0 <= cy+y < H and 0 <= cx+x < W: a[cy+y, cx+x] = C[c]+(255,)
    m = a[..., 3] > 0; p = np.pad(m, 1); n = ~m & (p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]); a[n] = (0, 0, 0, 255)
    if oeuf in (15, 16, 17):      # l'œuf brille : une petite étoile à son épaule droite, jamais plus large que lui
        ox = -(O_[0]+1) if mir else O_[0]+2; k = oeuf == 16
        for i, j in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)) if k else ((0, 0),): a[cy+O_[1]-3+j, cx+ox+i] = (255, 255, 240, 255)
    return a
DUREE = dict(marcher=8, picorer=12, affoler=8, pondre=20)
NOMS = dict(marcher='elle marche', picorer='elle picore', affoler="elle s'affole", pondre='elle pond')
VERT = (70, 130, 52)
def ombre(I, x, y, w=8):
    o = Image.new('RGBA', I.size); ImageDraw.Draw(o).ellipse((x-w, y-2, x+w-1, y+2), fill=(0, 0, 0, 80)); I.alpha_composite(o)
def pose(I, nom, vue, anim, t, x, y): I.alpha_composite(Image.fromarray(image(nom, vue, anim, t)), (x-20, y-27))
def ecrit(I, L, c=(255, 246, 226)):
    from PIL import ImageFont
    d = ImageDraw.Draw(I); p = ImageFont.truetype('DejaVuSans-Bold.ttf', 17)
    for x, y, q in L: w = d.textlength(q, font=p); d.rounded_rectangle((x-w/2-7, y-13, x+w/2+7, y+13), 6, fill=(26, 22, 28)); d.text((x-w/2, y-10), q, font=p, fill=c)
BRAS = {'S': ('E', -1, -5, 1, ((-6, -5), (5, -5))), 'SE': ('SE', 4, -5, 1, ((-2, -5), (8, -6))), 'E': ('E', 8, -6, 1, ((6, -5),)), 'NE': ('E', 7, -9, 0, ()), 'N': ('E', 3, -11, 0, ()), 'NO': ('O', -7, -9, 0, ()), 'O': ('O', -8, -6, 1, ((-7, -5),)), 'SO': ('SO', -4, -5, 1, ((-8, -6), (2, -5)))}      # la vue de la poule, sa place, devant le corps ou derrière, les mains sous elle
def portee(im, x, y, qui, vue, pas=None, nom='paonne', t=0, crie=False):
    """quelqu'un la porte, serrée contre lui, les deux mains sous elle ; de dos, seules sa queue et sa tête dépassent ; crie : elle se débat"""
    import vivre as W; x, y = round(x), round(y); c = W.corps(qui, vue, pas) if pas is not None else W.corps(qui, vue); v, a, b, devant, M_ = BRAS[vue]; h = -1 if pas is not None and pas % 4 in (1, 2) else 0
    p = Image.fromarray(image(nom, v, 'pondre', 1)); q = np.array(image(nom, v, 'affoler', t)) if crie else None
    if crie: q[24:] = 0; p = Image.fromarray(q)      # sans ses pattes : elles sont dans ses bras
    dx, dy = (1 if t % 4 < 2 else 0, 4) if crie else (0, 0); poule = lambda: im.alpha_composite(p, (x+a-20+dx, y+b-27+h+dy))
    if not devant: poule()
    im.alpha_composite(c, (x-c.width//2, y-36))
    if devant: poule(); [W.colle(im, x+i, y+j+h, W.main(qui)) for i, j in M_]
def ronde_portee(k=4):
    """la voleuse et le garde, chacun son tour, la portent en rond ; elle se laisse faire, puis se débat"""
    import vivre as W; F = []; W_, H_ = 230, 110; Q_ = (W.Q('rosalie_ablette'), ('garde', 'plaines', 'josse_sillon')); r = random.Random(4); sol = Image.new('RGBA', (W_, H_), VERT+(255,)); s = sol.load()
    for _ in range(150):
        x, y = r.randrange(3, W_-5), r.randrange(4, H_-3)
        for i, j in ((0, 0), (1, -1), (2, 0)): s[x+i, y+j] = (44, 112, 36, 255)
    for i in range(96):
        I = sol.copy(); L = []
        for q, cx in zip(Q_, (60, 170)):
            a = 2*math.pi*(i/96)+(0 if cx < 100 else math.pi); x, y = cx+38*math.cos(a), 66+24*math.sin(a); v = ('E', 'NE', 'N', 'NO', 'O', 'SO', 'S', 'SE')[round(math.degrees(math.atan2(-math.cos(a)*24, -math.sin(a)*38))/45) % 8]; L.append((y, x, q, v))
        for y, x, q, v in sorted(L, key=lambda l: l[0]): W.V.ombre(I, round(x), round(y)); portee(I, x, y, q, v, (i//2) % 8, t=i, crie=48 <= i < 96)
        F.append(I.resize((W_*k, H_*k), 0).convert('RGB'))
    return F
def planche(nom, t, k=4):
    """les huit directions en colonnes, les quatre animations en rangs, à l'instant t"""
    cw, ch, g = 38, 32, 34; I = Image.new('RGBA', (g+cw*8, 8+ch*4), VERT+(255,))
    for j, an in enumerate(DUREE):
        for i, v in enumerate(DIRS): x, y = g+cw*i+cw//2, 8+ch*j+ch-6; ombre(I, x, y); pose(I, nom, v, an, t//2 if an == 'pondre' else t, x, y)
    I = I.resize((I.width*k, I.height*k), 0).convert('RGB')
    ecrit(I, [(72, (8+ch*j+ch-13)*k, NOMS[a]) for j, a in enumerate(DUREE)]+[((g+cw*i+cw/2)*k, 18, q) for i, q in enumerate(('face', 'bas droite', 'droite', 'haut droite', 'dos', 'haut gauche', 'gauche', 'bas gauche'))]); return I
def promenade(k=4):
    """les deux poules font leur tour à côté de quelqu'un, à la vitesse où leurs pattes ne glissent pas"""
    import palais as PA
    W, H = 250, 120; F = []; qui = PA.B.corps(*PA.TA.metier('aldric_plainval'), 'S', None, qui='aldric_plainval'); qui = qui.crop(qui.getbbox()); q = .72
    TOUR = [('E', 'marcher', 24), ('E', 'picorer', 12), ('SE', 'marcher', 16), ('S', 'marcher', 16), ('SO', 'marcher', 16), ('O', 'affoler', 16), ('O', 'pondre', 40), ('NO', 'marcher', 16), ('N', 'marcher', 16), ('NE', 'marcher', 16)]
    U = dict(S=(0, .85), SE=(q, q*.85), E=(1, 0), NE=(q, -q*.85), N=(0, -.85), NO=(-q, -q*.85), O=(-1, 0), SO=(-q, q*.85)); P = []; x = y = 0.
    for v, a, n in TOUR:
        s = dict(marcher=1.2, affoler=1.5).get(a, 0)
        for i in range(n): P.append((x, y, v, a, i//2 if a == 'pondre' else i)); x += U[v][0]*s; y += U[v][1]*s
    n = len(P); dx, dy = x, y      # ce qui manque pour revenir au départ se rattrape un peu à chaque pas
    P = [(x-dx*i/n, y-dy*i/n, v, a, t) for i, (x, y, v, a, t) in enumerate(P)]
    for i in range(n):
        I = Image.new('RGBA', (W, H), VERT+(255,)); L = [(H-46, 'qui', 125, None)]
        for nom, x0, d in (('paonne', 38, 0), ('feu', 165, n//2)): X, Y, v, a, t = P[(i+d) % n]; L.append((Y+42, nom, round(X+x0), (v, a, t)))
        for y, nom, x, m in sorted(L, key=lambda l: l[0]):
            y = round(y); ombre(I, x, y)
            if m: pose(I, nom, *m, x, y)
            else: I.alpha_composite(qui, (x-qui.width//2, y-qui.height+1))
        F.append(I.resize((W*k, H*k), 0).convert('RGB'))
    return F
def petite(nom='paonne', k=4):
    """elle vit sa vie dans la cour du trésor : elle marche, picore, s'affole, pond, revient"""
    import maisons_du_roi as MR; I0 = MR.tresor(3, poule=False)[0]; I0 = I0.crop(I0.getbbox()); X0, Y0, W, H = 490, 330, 208, 117; sol = Image.new('RGBA', (W, H), VERT+(255,)); sol.alpha_composite(I0.crop((X0, Y0, X0+W, Y0+H)))
    q = .72; U = dict(S=(0, .85), SE=(q, q*.85), E=(1, 0), NE=(q, -q*.85), N=(0, -.85), NO=(-q, -q*.85), O=(-1, 0), SO=(-q, q*.85)); L = []; x, y = 62., 62.
    for v, a, n in (('E', 'marcher', 48), ('E', 'picorer', 24), ('SE', 'marcher', 16), ('S', 'marcher', 8), ('SO', 'marcher', 8), ('O', 'affoler', 28), ('O', 'pondre', 40), ('NO', 'marcher', 16), ('N', 'marcher', 10), ('NE', 'marcher', 8), ('S', 'picorer', 12)):
        s = dict(marcher=1.2, affoler=2.4).get(a, 0)
        for i in range(n): L.append((x, y, v, a, i//2 if a == 'pondre' else i)); x += U[v][0]*s; y += U[v][1]*s
    n = len(L); dx, dy = (x-62)/n, (y-62)/n; F = []; oeuf = None
    for i, (x, y, v, a, t) in enumerate(L):
        I = sol.copy(); x, y = round(x-dx*i), round(y-dy*i)
        if a == 'pondre': oeuf = (x, y)
        elif oeuf and i < n-8: o = Image.fromarray(image(nom, 'O', 'pondre', 19)).crop((31, 21, 38, 30)); I.alpha_composite(o, (oeuf[0]+11, oeuf[1]-6))
        ombre(I, x, y); pose(I, nom, v, a, t, x, y); I = I.resize((W*k, H*k), 0).convert('RGB'); ecrit(I, [(W*k//2, H*k-22, NOMS[a])]); F.append(I)
    return F
def gif(F, f, ms=90):
    p = F[0].quantize(128, dither=0); F = [q.quantize(palette=p, dither=0) for q in F]; F[0].save(f, save_all=True, append_images=F[1:], duration=ms, loop=0)
if __name__ == '__main__': gif(promenade() if sys.argv[1] == 'promenade' else petite() if sys.argv[1] == 'petite' else ronde_portee() if sys.argv[1] == 'portee' else [planche(sys.argv[1], t) for t in range(120)], sys.argv[2])
