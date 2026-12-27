"""La vraie île, celle du jeu (les cases, les bâtiments, les arbres et les gens sortis par `ile-cases.ts`), avec les nouveaux dessins. Rien n'est placé à la main ici : une règle par sorte de sol et par objet.
L'échelle est celle du jeu : une unité = 20 cases = 160 px de dessin (affiché deux fois plus gros, un adulte fait sa taille d'aujourd'hui).
npx vite-node scripts/dessin/ile-cases.ts <dossier> ; python3 ile.py <dossier> <image> x0 y0 x1 y1 (en unités) [échelle]"""
import sys; sys.dont_write_bytecode = True
import json, math, os, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paysages import *
import marais as MA_
R_CASES = int(os.environ.get('ECHELLE', 3)); U = 320/R_CASES      # combien de cases du jeu pour une case de dessin (16 px) ; 2 : l'échelle d'aujourd'hui, 3 : l'île resserrée d'un tiers, où chaque façade remplit la place de son bâtiment
SOLS = ['mer', 'sable', 'herbe', 'prairie', 'mont', 'bois', 'bois', 'noire', 'marais', 'herbe', 'eau', 'eau', 'mer', 'chemin', 'sentier', 'pave', 'champ', 'eau', 'planches', 'poussiere', 'poussiere', 'herbe', 'mont', 'chemin', None, None, None, 'mont', 'route']
MER, ROCHER, CHAMP, PONT, FOSSE, CARRIERE, MUR, ROC = 0, 12, 16, 17, 19, 20, 22, 27
ARBRES = {'bois': ('1A', '4A', '1D', '1C', '4C', '1E'), 'colline': ('2A', '4C', '2B', '4B', '2C', '2E', '4E'), 'noire': ('8A', '8B', '8F', '8E', '8C', '8D'), 'marais': ('7C', '7A', '7D', '9D', '7E', '7B'), 'mont': ('2F', '2D', '2E', '2C'), 'sable': ('3B', '3C', '3E', '3F')}
STADE = dict(chateau=3, palais=3, trone=3, moulin=1, atelier=1, tissage=1, herboristerie=1, forge=1, taverne=2, caserne=2, capitainerie=2, auberge=2, halle=2, grange=1, tour=2, guet=1, phare=2)
NOMS_B = dict(trone='donjon', atelier='outilleur', tour='guet', forge=None)
def flotte_(b): return b['type'] in ('palais', 'capitainerie', 'voilier') or b['carte'] == 'port' and b['type'] in ('taverne', 'herboristerie')
def vue(r): return ('E', 'SE', 'S', 'SO', 'O', 'NO', 'N', 'NE')[round(math.atan2(r[1], r[0])/(math.pi/4)) % 8]
def loin_(M, axe, sens):
    """à combien de cases, dans cette direction, on sort de la zone"""
    D = np.zeros(M.shape, int); r = range(M.shape[axe]) if sens > 0 else range(M.shape[axe]-1, -1, -1); p = np.zeros(M.shape[1-axe], int)
    for i in r: s = (i, slice(None)) if axe == 0 else (slice(None), i); p = np.where(M[s], p+1, 0); D[s] = p
    return D
@functools.lru_cache(None)
def roc_(l, h, g, neige): W_, H_ = l+60, h+90; i = R_.rocher([R_.bloc(0, -min(l, 60)*.35, l, min(l, 60)*.62, h, int(900+g*7+l+h), .09, .87, irr=.75)], int(900+g*7+l+h), neige=neige, taille=(W_, H_, W_//2, H_-18)); return i, W_//2, H_-18
def grille_(i0, j0, w, h, dx, dy, k):
    """une grille calée sur toute l'île, et son hasard à elle : deux vues voisines se raccordent"""
    for yy in range(-(j0*16 % dy)-dy, h*16, dy):
        for xx in range(-(i0*16 % dx)-dx, w*16, dx): yield random.Random((xx+i0*16)*92821+(yy+j0*16)*689287+k), xx, yy
def touffe(I, x, y, g, sol):
    """une touffe d'herbe : quelques brins courbés, le pied à l'ombre, la pointe claire ; pas de trait noir, on marche dessus"""
    r = random.Random(g); T = SO.T4[{4: 'mont', 3: 'prairie'}.get(sol, 'herbe')]; H_ = [tuple(int(v) for v in np.clip(np.array(T[3][:3])*k, 0, 255))+(255,) for k in (.5, .8, 1.15, 1.6)]; px = I.load()
    for k in range(-3, 4):
        h = r.randint(5, 9)-abs(k)//2; c = k*.16
        for j in range(h):
            a, b = round(x+k*1.5+c*j), y-j
            if 0 <= a < I.width and 0 <= b < I.height: px[a, b] = H_[min(3, round(3*j/max(1, h-1)))] if j else H_[0]
PONTS = json.load(open(os.path.join(A.D, '..', '..', 'docs', 'donnees', 'cartes', 'carte.json')))['ponts']
def agrandit(G, d, marge):
    """les cases du jeu, avec de la mer autour. La grille du jeu s'arrête à x = 106 et coupe le bout de l'île du château (le contour va jusqu'à 107,5) : on le finit d'après le contour dessiné, son sable au bord"""
    n = d['n']; A_ = np.pad(G, marge); (h, _), (g, _) = marge; C = json.load(open(os.path.join(A.D, '..', '..', 'docs', 'donnees', 'cartes', 'carte.json')))['contour']
    im = Image.new('L', (A_.shape[1], A_.shape[0])); ImageDraw.Draw(im).polygon([((x-d['x0'])/d['tuile']+g, (y-d['y0'])/d['tuile']+h) for x, y in C], fill=1); dans = np.asarray(im) > 0; bord = np.zeros_like(dans); r = 9
    for a in range(0, 360, 30): u, v = round(r*math.cos(math.radians(a))), round(r*math.sin(math.radians(a))); bord |= ~np.roll(np.roll(dans, u, 1), v, 0)
    q = np.zeros_like(dans); q[:, g+n:] = dans[:, g+n:]; A_[q] = np.where(bord[q], 1, 2); return A_
class Ile:
    sauf = ()      # des points de l'île où ne rien poser : `vivre.py` y met quelqu'un qui travaille
    def __init__(s, dossier):
        s.d = json.load(open(os.path.join(dossier, 'ile.json'))); n = s.d['n']; s.G = np.fromfile(os.path.join(dossier, 'sol.bin'), np.uint8).reshape(n, n); s.G = agrandit(s.G, s.d, ((80, 80), (80, 400))); s.x0, s.y0 = s.d['x0']-4, s.d['y0']-4      # de la mer tout autour
        B = np.isin(s.G, (PONT, 24, 25, 26)); G = s.G.astype(int).copy(); G[B] = -1
        while (G < 0).any():      # sous un bâtiment : le sol d'à côté
            for a, k in ((0, 1), (0, -1), (1, 1), (1, -1)): G = np.where(G < 0, np.roll(G, k, a), G)
        s.C = np.array([SO.CODE[n] if n else 0 for n in SOLS])[G][R_CASES//2::R_CASES, R_CASES//2::R_CASES]
        s.recule()
    def recule(s, H=52):
        """une façade n'est jamais cachée par la muraille ni par la tour d'une porte : un bâtiment posé juste derrière recule d'autant (et sa lanterne avec lui), sous un toit bas"""
        for b in s.d['batiments']:
            if flotte_(b): continue
            pied = b['y']+b['h']/2; j, i, w = int((pied-s.y0)*20), int((b['x']-s.x0)*20), int(b['w']*10); M = s.G[j:j+30, i-w:i+w] == MUR; c = np.where(M.any(0), M.argmax(0), 99)*16/R_CASES; n = H-c.min() if (c < H).mean() > .2 else 0
            n = max([n]+[110-(p['y']-pied)*U for p in s.d['portes'] if abs(p['x']-b['x']) < b['w']/2 and 0 < p['y']-pied < 1])
            if n <= 0: continue
            for q in s.d['decors']:
                if q['type'] == 'lanterne' and abs(q['x']-b['x']) < b['w']/2+.3 and abs(q['y']-pied) < .15: q['y'] -= n/U
                elif q['type'] == 'brasero' and abs(q['x']-b['x']) < b['w']/2 and 0 < pied-q['y'] < 1.7: q['y'] -= .15      # pas de feu contre une cheminée
            b['y'] -= n/U; b['recule'] = 1
    def coin(s, x0, y0, x1, y1, marge=1.2, brut=False):
        """brut : le lieu pas encore peint et sans ses gens, (le lieu, la fonction qui place un point de l'île, le cadre) : pour `vivre.py`"""
        d = s.d; X0, Y0, X1, Y1 = x0-marge, y0-marge, x1+marge, y1+marge; K = R_CASES; i0, j0 = round((X0-s.x0)*20/K), round((Y0-s.y0)*20/K); w, h = round((X1-X0)*20/K), round((Y1-Y0)*20/K); pc = 16/K      # pc : les pixels d'une case du jeu
        L = Lieu(w, h); L.carte = s.C[j0:j0+h, i0:i0+w].copy(); X0, Y0 = i0*K/20+s.x0, j0*K/20+s.y0
        P = lambda x, y: (round((x-X0)*U), round((y-Y0)*U)); dans = lambda x, y, m=0: X0-m < x < X0+w*K/20+m and Y0-m < y < Y0+h*K/20+m; g = s.G[j0*K:(j0+h)*K, i0*K:(i0+w)*K]; r = random.Random(7)
        def sol(x, y): i, j = int((x-X0)*20), int((y-Y0)*20); return g[j, i] if 0 <= j < g.shape[0] and 0 <= i < g.shape[1] else 0
        for b in d['batiments']+[dict(b, type='voilier', carte='port', w=1.6, h=.5) for b in d['bateaux'] if b['grand']]:      # un navire flotte : pas de quai sous lui
            if flotte_(b): (a, c), (e, f) = P(b['x']-b['w']/2-.2, b['y']-b['h']/2-.3), P(b['x']+b['w']/2+.2, b['y']+b['h']/2-.02); q = L.carte[max(0, c//16):max(0, f//16), max(0, a//16):max(0, e//16)]; q[q == SO.CODE['planches']] = SO.CODE['mer']
        # la roche des montagnes : jamais plus haute que ce qu'il y a de roche derrière elle, pour ne pas cacher un chemin
        M = s.G == ROC; big = M[max(0, j0*K-60):(j0+h)*K, max(0, i0*K-30):(i0+w)*K+30]; oj, oi = j0*K-max(0, j0*K-60), i0*K-max(0, i0*K-30); N_, O_, E_ = loin_(big, 0, 1), loin_(big, 1, 1), loin_(big, 1, -1)
        for pas, petit in ((62, 0), (34, 1)):
            for r, xx, yy in grille_(i0, j0, w, h, pas, pas*5//8, petit):
                    x, y = xx+r.randint(0, pas//2)+((yy+j0*16)//(pas*5//8) % 2)*pas//2, yy+r.randint(0, pas//3); i, j = max(0, min(int(x/pc), w*K-1)), max(0, min(int(y/pc), h*K-1))
                    if not big[j+oj, i+oi]: continue
                    n_, o_ = N_[j+oj, i+oi]*pc, min(O_[j+oj, i+oi], E_[j+oj, i+oi])*pc
                    if petit: L_, H_ = 36, int(min(26, n_+10)); ok = n_ < 60 or o_ < 40
                    else: L_ = int(min(92, 2*o_+18)); H_ = min(r.choice((70, 90, 110, 130)), int(n_*.9)); L_, H_ = int(L_), int(H_); ok = L_ > 46 and H_ > 34
                    if ok: im, ox, oy = roc_(L_//12*12, max(16, H_//12*12), r.randint(0, 2), .5 if H_ > 100 else .2 if H_ > 80 else 0); L.image(im, x, y, ox, oy)
        for r, xx, yy in grille_(i0, j0, w, h, 54, 46, 2):      # les récifs, la carrière, la fosse
                x, y = xx+r.randint(0, 26), yy+r.randint(0, 20); q = g[max(0, min(int(y/pc), h*K-1)), max(0, min(int(x/pc), w*K-1))]
                if q == CARRIERE and any(abs(x-a) < 90 and -40 < y-c < 90 for a, c in (P(*z) for z in s.sauf)): continue
                if q in (ROCHER, CARRIERE) and r.random() < (.55 if q == ROCHER else .2): im, ox, oy = roc_(r.choice((36, 48, 60)), r.choice((24, 36, 48) if q == ROCHER else (16, 24, 32)), r.randint(0, 2), 0); L.image(im, x, y, ox, oy)
        for r, xx, yy in grille_(i0, j0, w, h, 34, 30, 3):
                if (q := g[max(0, int((yy-14)/pc)):int((yy+6)/pc)+1, max(0, int((xx-16)/pc)):int((xx+16)/pc)+1]).size and (q == CHAMP).all() and not any(abs(xx-a) < 40 and abs(yy-c) < 24 for a, c in (P(*z) for z in s.sauf)): xx > 20 and yy > 40 and L.ble([xx], [yy])
        facades, coques, tours = [], [], []
        for b in d['portes']:      # deux tours de part et d'autre de la porte, au bout des murs
            if dans(b['x'], b['y'], 2):
                x, y = P(b['x'], b['y']); k = 26; i, j = int(x/pc), int(y/pc); v = np.argwhere(g[max(0, j-k):j+k, max(0, i-k):i+k] == MUR)+(max(0, j-k), max(0, i-k)); pays = b['carte'] if b['carte'] in ('plaines', 'montagnes', 'port') else 'hors'
                if not len(v): continue
                w0 = v-(j, i); axe = np.linalg.svd(w0-0., full_matrices=False)[2][0]; c = w0@axe
                for q in (v[c < 0], v[c >= 0]):
                    if len(q): m = q[np.argmin(np.hypot(*(q-(j, i)).T))]; bas = abs(axe[0]) > .7 and m[0] > j; X_, Y_ = round(m[1]*pc), round(m[0]*pc+(66 if bas else 16)); tours.append((X_-36, Y_-110, X_+24, Y_+30)); L.bat('tourelle', round(m[1]*pc), round(m[0]*pc+(66 if bas else 16)), 2, pays, int(bas))      # un mur du nord au sud : sa tour du bas est plus courte et recule, sinon elle cache le passage
        # la muraille : une colonne de pierre par case, son dessus, ses créneaux
        s.murs(L, g, pc)
        for b in d['batiments']:
            if not dans(b['x'], b['y'], 3): continue
            n = NOMS_B.get(b['type'], b['type']); pays = b['carte'] if b['carte'] in ('plaines', 'montagnes', 'port') else 'hors'; x, y = P(b['x'], b['y']+b['h']/2)
            if n is None: continue
            if n == 'moulin': y = min([y]+[P(0, q['y'])[1]-30 for q in PONTS if abs(q['x']-b['x']) < 1 and abs(q['y']-b['y']) < 1.2])      # la roue en amont du pont
            st = b.get('stade') or STADE.get(b['type'], 1); mer = flotte_(b); v3 = (b['cote'] == 's') if b.get('recule') else int(b['x']*10) % 3; var = {'maison': v3 if b['cote'] == 's' else (3, 5)[v3 % 2]+(b['cote'] == 'o'), 'taverne': 'seo'.index(b['cote']), 'tissage': int(b['cote'] == 'e')}.get(n, 0)
            if mer: L.bat(n, x, y, st, pays, 0, navire=True); coques.append((x, y))
            else: L.bat(n, x, y, st, pays, var); im, ox, oy = VI.BATIMENTS[n](st, pays, var=var); facades.append((x-ox+20, y-oy+30, x-ox+im.width-20, y+6))
        for b in d['bateaux']:
            if dans(b['x'], b['y'], 1): L.bat('voilier' if b['grand'] else 'barque', *P(b['x'], b['y']+.1), 1, var=(b['carte'] == 'camp_lac')+(0 if sol(b['x'], b['y']+.5) == 18 else 2 if sol(b['x']+.1, b['y']-.95) == 18 else 4) if b['grand'] else int(b['x']*10) % 3, navire=True)
        for b in d['decors']:
            if not dans(b['x'], b['y'], 3): continue
            t = b['type']; x, y = P(b['x'], b['y']); pays = b['carte'] if b['carte'] in ('plaines', 'montagnes', 'port') else 'hors'; v = int(b['x']*100) % 3
            if t in ('etal', 'puits', 'brasero', 'tente', 'feu', 'grotte', 'cabane', 'epave', 'antre', 'butin', 'guet', 'phare', 'grange'): L.bat(t, x, y, STADE.get(t, 1), pays, v if t in ('butin',) else 0); im, ox, oy = VI.BATIMENTS[t](STADE.get(t, 1), pays); facades.append((x-ox+20, y-oy+30, x-ox+im.width-20, y+6))
            elif t == 'lanterne':      # à côté d'une façade, jamais devant
                for a, c, e, f in facades+tours:
                    if a < x < e and c < y < f+14: x = a-9 if x-a < e-x else e+9
                for a, c in coques:      # à quai : au bout de la passerelle, pour ne pas cacher la coque
                    if abs(x-a) < 70 and -30 < y-c < 26: x, y = a+(26 if x > a else -50), c+30
                L.bat('reverbere', x, y, 1, pays)
            elif t == 'cachette': L.bat('buisson', x, y, 1, pays, 1 if sol(b['x'], b['y']+.3) in (6, 7) or sol(b['x'], b['y']-.3) in (6, 7) else 0)
            elif t == 'panneau': L.bat('pancarte' if 'pancarte' in VI.BATIMENTS else 'panneau', x, y, 1, pays)
            elif t == 'grand_arbre' and 'grand_arbre' in VI.BATIMENTS: L.bat('grand_arbre', x, y, 1, pays)
            elif t == 'enclos': s.enclos(L, [P(*p) for p in b['forme']], r)
        for b in PONTS:
            if dans(b['x'], b['y'], 1): s.pont(L, g, *P(b['x'], b['y']), abs(b['angle']) < 45, pc)
        for a in d['arbres']:
            x, y = P(a['x'], a['y']+.05)
            if any(c-26 < x < e+26 and f-6 < y < f+64 for c, _, e, f in facades): continue      # un arbre ne cache jamais une façade
            if any(abs(x-c) < 60 and -10 < y-e < 70 for c, e in (P(*z) for z in s.sauf)): continue
            if dans(a['x'], a['y'], .5): q = sol(a['x'], a['y']); k = 'marais' if q == 8 else 'mont' if q in (4, 27) else 'sable' if q == 1 else ('bois', 'colline', 'noire')[a['sorte']]; L.arbre(ARBRES[k][int(a['x']*977) % len(ARBRES[k])], *P(a['x'], a['y']+.05))
        s.verdure(L, g, facades, pc, (i0, j0))
        sous = [(b['x']-b['w']/2, b['y']-b['h']/2, b['x']+b['w']/2, b['y']+b['h']/2-.02) for b in d['batiments']]
        for h_ in d['gens'] if not brut else ():
            if h_['ici'] and dans(h_['x'], h_['y']) and not any(a < h_['x'] < c and b < h_['y'] < e for a, b, c, e in sous):
                try: L.qui(h_['id'], *P(h_['x'], h_['y']+.04), vue(h_['regard']))
                except Exception: pass
        a, b = P(x0, y0)
        if brut: return L, P, (a, b, a+round((x1-x0)*U), b+round((y1-y0)*U))
        im = L.rend(); return im.crop((a, b, a+round((x1-x0)*U), b+round((y1-y0)*U))).convert('RGB')
    def pont(s, L, g, x, y, e_o, pc):
        """le pont se cale sur le chemin qui le traverse"""
        i, j, k = int(x/pc), int(y/pc), round(60/pc); q = g[max(0, j-k):j+k, max(0, i-k):i+k]; v = np.argwhere(np.isin(q, (13, 14, 28, PONT)))
        if len(v): m = v.mean(0); y, x = (round((max(0, j-k)+m[0])*pc), x) if e_o else (y, round((max(0, i-k)+m[1])*pc))
        L.ponts.append((x, y, e_o)); L.bat('pont', x, y+(32 if e_o else 62), 2, 'plaines', 0 if e_o else 1)
    def verdure(s, L, g, facades, pc, coin):
        """ce qui pousse tout seul dans l'herbe : des touffes, des fleurs, un caillou, et un arbre isolé de temps en temps, loin de ce qu'on a bâti et des chemins"""
        vert = np.isin(g, (2, 3, 4, 9, 21)); libre = lambda x, y, m: (q := vert[max(0, int((y-m)/pc)):int((y+m)/pc)+1, max(0, int((x-m)/pc)):int((x+m)/pc)+1]).size and q.all() and not any(a-m < x < c+m and b-m < y < e+m for a, b, c, e in facades)
        i0, j0 = coin
        for x, y, p in L.bats:      # rien devant une porte
            for q in p: facades.append((x+min(q[2], q[2]+q[1]*70), y+q[3]-24, x+max(q[2], q[2]+q[1]*70), y+q[3]+18) if q[0] == 'cote' else (x+q[-5]-14, y-10, x+q[-3]+14, y+34))
        for r, xx, yy in grille_(i0, j0, L.w//16, L.h//16, 190, 170, 4):
                x, y = xx+r.randint(0, 150), yy+r.randint(0, 130); q = g[max(0, min(int(y/pc), g.shape[0]-1)), max(0, min(int(x/pc), g.shape[1]-1))]
                if r.random() < (.5 if q != 4 else .2) and libre(x, y, 44): L.arbre(r.choice(('2F', '2D', '3F') if q == 4 else ('1B', '6A', '6C', '4A', '1C', '4C')), x, y); facades.append((x-30, y-30, x+30, y+10))
        for r, xx, yy in grille_(i0, j0, L.w//16, L.h//16, 64, 58, 5):
                x, y = xx+r.randint(0, 50), yy+r.randint(0, 44); k = r.random()
                if k > .34 or not libre(x, y, 12): continue
                if k < .06 and libre(x, y, 24) and 40 < x < L.w-40 and 40 < y < L.h-20: L.fleurs(x, y, r.randint(4, 7), r.randint(0, 99), r.choice((('coquelicot', 'bleuet'), ('bleuet',), ('coquelicot',))))
                elif k < .068: im, ox, oy = roc_(r.choice((10, 12, 16)), r.choice((4, 6)), r.randint(0, 2), 0); L.image(im, x, y, ox, oy)
                else: L.mets(y, lambda I, x=x, y=y, g_=r.randint(0, 5), q=int(g[min(int(y/pc), g.shape[0]-1), min(int(x/pc), g.shape[1]-1)]): touffe(I, x, y, g_, q))
    def murs(s, L, g, pc, H=44):
        """la muraille, à n'importe quel angle : une colonne de pierre tous les 8 px, son dessus dallé, ses créneaux devant et derrière"""
        h_, w_ = L.h//8, L.w//8; M = np.zeros((h_, w_), bool); jj, ii = np.minimum((np.arange(h_)*8+4)/pc, g.shape[0]-1).astype(int), np.minimum((np.arange(w_)*8+4)/pc, g.shape[1]-1).astype(int); M = (g == MUR)[jj][:, ii]; W_ = np.isin(g, (13, 14, 23, 28))[jj][:, ii]
        for k in range(7): M = M & ~np.pad(W_, ((k, 0), (0, 0)))[:h_]      # au sud d'un passage, le mur recule de sa hauteur
        if not M.any(): return
        def plan(z, k, m, **q): t = rends([pave(-80, 80, -10, 0, 0, z+30, m, 'maconne', **q, g=groupe(), dt=1, graine=k)], 200, 260); return np.array(t[0])[t[2]-z-14:t[2]-14, t[1]-56:t[1]+56]
        face = plan(H, 4, MOELLON, h=8, l=17); face[..., :3] = (face[..., :3]*np.linspace(.9, .66, H)[:, None, None]).astype(np.uint8); dessus = SO.matiere('pave'); sol = np.array(dessus)[:96, :112].copy(); sol[..., :3] = np.clip(sol[..., :3]*np.array([1.22, 1.17, 1.12]), 0, 255).astype(np.uint8)
        for i in range(w_):
            c = M[:, i]; j = 0
            while j < h_:
                if not c[j]: j += 1; continue
                k = j
                while k < h_ and c[k]: k += 1
                h = (k-j)*8; o = 12; im = np.zeros((h+H+o+2, 10, 4), np.uint8); X = [(i*8+a) % 112 for a in range(8)]; vide = lambda di: ~M[j:k, i+di] if 0 <= i+di < w_ else np.zeros(k-j, bool); g_, d_ = vide(-1), vide(1)
                im[o:o+h, 1:9] = sol[[(j*8+a) % 96 for a in range(h)]][:, X]; im[o+h:o+h+H, 1:9] = face[:, X]; im[o+h+H-1, 1:9] = N
                def merlon(y, a, b): im[y-8:y+1, a:b] = MOELLON[2]; im[y-8, a:b] = N; im[y-7, a:b] = MOELLON[4]; im[y-1:y+1, a:b] = MOELLON[1]
                for q in range(k-j):
                    y = o+q*8
                    for v, bord, a, b in ((g_, 0, 0, 5), (d_, 9, 5, 10)):
                        if v[q]:
                            im[y:y+8, bord] = N
                            if (j+q) % 3 == 0 and 0 < q < k-j-1: merlon(y+8, a, b); im[y:y+9, bord] = N; im[y:y+9, b-1 if bord == 0 else a] = N
                for v, bord in ((g_, 0), (d_, 9)):
                    if v[-1]: im[o+h:o+h+H, bord] = N
                if i % 3:
                    for y in (o, o+h): merlon(y, 1, 9); im[y-8:y+1, 0 if i % 3 == 1 else 9] = N
                else: im[o+h, 1:9] = N; im[o+h+1, 1:9] = MOELLON[4]
                L.image(Image.fromarray(im), i*8, k*8, 1, o+h+H); j = k
    def enclos(s, L, P, r):
        """une clôture qui suit n'importe quelle forme, et des moutons dedans"""
        B = CHENE
        for (x0, y0), (x1, y1) in zip(P, P[1:]+P[:1]):
            n = max(1, round(math.hypot(x1-x0, y1-y0)/26)); Q_ = [(round(x0+(x1-x0)*k/n), round(y0+(y1-y0)*k/n)) for k in range(n+1)]
            for (a, b), (c, e) in zip(Q_, Q_[1:]):
                def trait(I, a=a, b=b, c=c, e=e):
                    d = ImageDraw.Draw(I)
                    for z in (6, 13): d.line((a, b-z, c, e-z), fill=N, width=5); d.line((a, b-z, c, e-z), fill=B[2], width=3); d.line((a, b-z-1, c, e-z-1), fill=B[3], width=1)
                    d.rectangle((a-3, b-18, a+3, b), fill=N); d.rectangle((a-2, b-17, a+2, b-1), fill=B[2]); d.line((a+1, b-16, a+1, b-1), fill=B[1]); d.line((a-2, b-17, a+2, b-17), fill=B[4])
                L.mets(max(b, e), trait)
        im = Image.new('1', (L.w, L.h)); ImageDraw.Draw(im).polygon(P, fill=1); k = 0
        for _ in range(400):
            x, y = r.randint(min(p[0] for p in P), max(p[0] for p in P)), r.randint(min(p[1] for p in P), max(p[1] for p in P))
            if 20 < x < L.w-20 and 20 < y < L.h-20 and all(im.getpixel((x+a, y+b)) for a, b in ((-20, 0), (20, 0), (0, -30), (0, 8))): L.mouton(x, y, r.choice((1, -1))); k += 1
            if k > 5: break
if __name__ == '__main__':
    v = sys.argv[1:]; a = Ile(v[0]).coin(*map(float, v[2:6])); e = float(v[6]) if len(v) > 6 else 1
    (a if e == 1 else a.resize((round(a.width*e), round(a.height*e)), 0 if e > 1 else Image.BOX)).save(v[1]); print(a.size)
