"""Une rive, un bord de falaise : trois directions seulement, jamais une courbe (R, 28/12 : la rivière « ça fait slop » ; « on pourrait faire une diagonale comme pour les anses »). De face, de côté, et la diagonale des portes : deux pixels de côté pour un vers le bas.
`crans` : le tracé à la main devient des bouts de face et de côté qui restent tout près de lui ; `biais` : chaque coin est coupé par la diagonale."""
import math
def _moy(a, b): return (min(a)+max(a))/2 if b is None else b
def crans(L, tol=.34, hmin=.85, vmin=.4, ferme=False, fixes=()):
    """L : le tracé, en points serrés ; fixes : (x, y, axe) où passer juste ('x' : le bout vertical est à cet x). Rend les coins"""
    L = [tuple(q) for q in L]; n = len(L)
    if ferme: k = min(range(n), key=lambda i: L[i][1]); L = L[k:]+L[:k+1]; n = len(L)
    def loin(i, c):
        a = b = L[i][c]; j = i
        while j+1 < n and max(b, L[j+1][c])-min(a, L[j+1][c]) <= 2*tol: j += 1; a, b = min(a, L[j][c]), max(b, L[j][c])
        return j
    R = []; i = 0; sens = 1 if ferme or loin(0, 1) >= loin(0, 0) else 0      # 1 : de face (y tient) ; 0 : de côté (x tient)
    while i < n-1:
        j = max(loin(i, sens), i+1); f = [v for x, y, axe in fixes for v in [x if axe == 'x' else y] if (axe == 'x') == (sens == 0) and min(math.dist((x, y), q) for q in L[i:j+1]) < .5]
        R.append([sens, f[0] if f else _moy([q[sens] for q in L[i:j+1]], None), j-i, bool(f)]); i = j; sens = 1-sens
    if ferme and R[-1][0] == 1 and len(R) > 2: R.pop()
    if not ferme:      # les deux bouts ne bougent pas
        if not R[0][3]: R[0][1] = L[0][R[0][0]]
        if not R[-1][3]: R[-1][1] = L[-1][R[-1][0]]
    while len(R) > 4:      # un bout trop court disparaît : ses deux voisins n'en font qu'un
        m = len(R); pis = None
        for k in range(m) if ferme else range(1, m-1):
            a, b = R[(k-1) % m], R[(k+1) % m]; l = abs(a[1]-b[1]); mini = hmin if R[k][0] else vmin
            if l < mini and not (a[3] and b[3]) and (pis is None or l/mini < pis[0]): pis = l/mini, k
        if pis is None: break
        k = pis[1]; a, b = R[(k-1) % m], R[(k+1) % m]; v = a[1] if a[3] or (not ferme and k == 1) else b[1] if b[3] or (not ferme and k == m-2) else (a[1]*a[2]+b[1]*b[2])/(a[2]+b[2]); a[1], a[2], a[3] = v, a[2]+b[2]+R[k][2], a[3] or b[3]
        for q in sorted({k, (k+1) % m}, reverse=True): R.pop(q)
    for q in R: q[1] = round(q[1]*20)/20 if not q[3] else q[1]
    c = lambda a, b: (b[1], a[1]) if a[0] else (a[1], b[1])      # le coin entre deux bouts
    if ferme: return [c(R[k-1], R[k]) for k in range(len(R))]
    d = lambda r, q: (q[0], r[1]) if r[0] else (r[1], q[1])
    return [d(R[0], L[0])]+[c(a, b) for a, b in zip(R, R[1:])]+[d(R[-1], L[-1])]
def biais(K, maxi=1.3, ferme=False, garde=()):
    """coupe les coins par la diagonale 2:1. Entre deux bouts de même sens, les deux coupes se rejoignent : une seule diagonale. garde : (x, y, demi-largeur) de ce qui passe le bord (escalier, pente, cascade) : là, il reste droit"""
    def libre(c, v):
        l = math.dist(c, v); u = ((v[0]-c[0])/l, (v[1]-c[1])/l); m = 9.
        for x, y, d in garde:
            t = (x-c[0])*u[0]+(y-c[1])*u[1]
            if -d < t < l+d and abs((x-c[0])*u[1]-(y-c[1])*u[0]) < .1: m = min(m, max(.02, t-d-.12))
        return m if abs(u[0]) > .5 else 2*m
    n = len(K); L = [(K[i], K[(i+1) % n]) for i in range(n if ferme else n-1)]; m = len(L); long = [math.dist(a, b) for a, b in L]; face = [abs(b[0]-a[0]) > abs(b[1]-a[1]) for a, b in L]; sens = lambda i: (1 if (L[i][1][0]-L[i][0][0] if face[i] else L[i][1][1]-L[i][0][1]) > 0 else -1)
    def part(i):
        """ce qu'un bout peut donner à chacun de ses deux coins, compté à l'horizontale"""
        if not ferme and i in (0, m-1): return long[i]*(.8 if face[i] else 1.6)
        passe = sens((i-1) % m) == sens((i+1) % m); l = long[i]; court = l < (2*maxi if face[i] else maxi)+.35; q = .5 if passe and court else .36; return l*q*(1 if face[i] else 2)
    out = []
    for i in range(n):
        if not ferme and i in (0, n-1): out.append(K[i]); continue
        a, b = (i-1) % m, i % m; c = K[i]
        if any(min(abs(L[k][0][0]-L[k][1][0]), abs(L[k][0][1]-L[k][1][1])) > .02 for k in (a, b)): out.append(c); continue      # déjà une diagonale
        p = K[(i-1) % n], K[(i+1) % n]; q = min(maxi, part(a), part(b), libre(c, p[0]), libre(c, p[1]))
        for v, l in ((p[0], long[a]), (p[1], long[b])): h = q if abs(v[0]-c[0]) > abs(v[1]-c[1]) else q/2; out.append((c[0]+(v[0]-c[0])/l*h, c[1]+(v[1]-c[1])/l*h))
    r = []      # les points confondus, ou au milieu d'un bout droit, s'en vont
    for q in out:
        if not r or math.dist(q, r[-1]) > .02: r.append(q)
    if ferme and math.dist(r[0], r[-1]) < .02: r.pop()
    return [q for i, q in enumerate(r) if (not ferme and i in (0, len(r)-1)) or abs((q[0]-r[i-1][0])*(r[(i+1) % len(r)][1]-q[1])-(q[1]-r[i-1][1])*(r[(i+1) % len(r)][0]-q[0])) > 1e-3]
def d_un_trait(K, court=.6, ferme=False):
    """deux diagonales de même sens, séparées par un tout petit cran : une seule"""
    if ferme:      # on part d'un coin entre deux bouts droits
        n = len(K); droit = lambda a, b: min(abs(a[0]-b[0]), abs(a[1]-b[1])) < .02; k = next((i for i in range(n) if droit(K[i], K[(i+1) % n]) and math.dist(K[i], K[(i+1) % n]) > court), 0); K = [*K[k:], *K[:k]]; return d_un_trait([*K, K[0], K[1]], court)[:-2] if len(K) > 4 else K
    K = list(K); i = 1; biaise = lambda a, b: min(abs(a[0]-b[0]), abs(a[1]-b[1])) > .02; s = lambda a, b: ((b[0] > a[0]), (b[1] > a[1]))
    while i < len(K)-2:
        a, b, c, d = K[i-1:i+3]
        if biaise(a, b) and biaise(c, d) and not biaise(b, c) and math.dist(b, c) < court and s(a, b) == s(c, d): del K[i:i+2]
        else: i += 1
    return K
def large(K, w):
    """le ruban de largeur w autour d'un tracé : ses deux rives gardent les mêmes directions"""
    G, D = [], []
    for i, c in enumerate(K):
        u = [(b[0]-a[0], b[1]-a[1]) for a, b in ((K[i-1], c) if i else (c, K[1]), (c, K[i+1]) if i < len(K)-1 else (K[-2], c))]; u = [(x/math.hypot(x, y), y/math.hypot(x, y)) for x, y in u]; N = [(-y, x) for x, y in u]; s = (N[0][0]+N[1][0], N[0][1]+N[1][1]); k = w/2/max(.25, (s[0]*N[0][0]+s[1]*N[0][1]))
        G.append((c[0]+s[0]*k, c[1]+s[1]*k)); D.append((c[0]-s[0]*k, c[1]-s[1]*k))
    return G+D[::-1]
def serre(K, r=.12, pas=.45, ferme=False):
    """les coins, à peine arrondis, puis des points tout du long : la courbe qui y passe reste droite"""
    out = []; n = len(K); C = []
    for i, c in enumerate(K):
        if not ferme and i in (0, n-1): C.append([c]); continue
        a, b = K[i-1], K[(i+1) % n]; la, lb = math.dist(a, c), math.dist(c, b)
        if min(la, lb) < 1e-6: continue
        q = min(r, la/2.2, lb/2.2); u, v = [((p[0]-c[0])/l, (p[1]-c[1])/l) for p, l in ((a, la), (b, lb))]; C.append([(c[0]+u[0]*q, c[1]+u[1]*q), (c[0]+(u[0]+v[0])*q*.29, c[1]+(u[1]+v[1])*q*.29), (c[0]+v[0]*q, c[1]+v[1]*q)] if q > .03 else [c])
    m = len(C)
    for i, g in enumerate(C):
        out += g
        if i < m-1 or ferme:
            a, b = g[-1], C[(i+1) % m][0]; k = max(1, round(math.dist(a, b)/pas)); out += [(a[0]+(b[0]-a[0])*t/k, a[1]+(b[1]-a[1])*t/k) for t in range(1, k)]
    return [(round(x, 3), round(y, 3)) for x, y in out]
