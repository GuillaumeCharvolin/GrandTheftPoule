"""Les bruits de chaque planche, fabriqués par calcul. `fond(n)` : ce qui dure (le vent, la mer, le feu, le marteau), une boucle calée sur celle de l'image ; `coups(n)` : ce qui n'arrive qu'une fois."""
import functools, math, os, sys
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
SR = 44100; B = 3.84; DUREE = 4 * B; L = round(DUREE * SR); TAU = 2 * math.pi; R = np.random.RandomState(11)
temps = np.arange(L) / SR; onde = lambda k, p=0.: .5 + .5 * np.sin(TAU * k * temps / DUREE + p)      # k entier : la boucle se referme
def souffle(bas, haut, pente=0., graine=None):      # un bruit qui boucle, entre deux fréquences
    r = np.random.RandomState(graine if graine is not None else R.randint(1 << 30)); f = np.fft.rfftfreq(L, 1 / SR); a = 1 / (1 + (bas / np.maximum(f, 1)) ** 4) / (1 + (f / haut) ** 4) * np.maximum(f, 20) ** pente; x = np.fft.irfft(a * np.exp(1j * r.uniform(0, TAU, len(f))), L); return x / np.sqrt((x ** 2).mean())
def pose(X, x, t, g=1., pan=0.):         # un bruit court, à l'instant t ; ce qui dépasse revient au début
    i = (round(t * SR) + np.arange(len(x))) % X.shape[1]; a = (pan + 1) * math.pi / 4; np.add.at(X[0], i, x * g * math.cos(a) * 1.3); np.add.at(X[1], i, x * g * math.sin(a) * 1.3)
ster = lambda x, d=900: np.stack([x, np.roll(x, d)])
def filtre(x, bas, haut): n = len(x); f = np.fft.rfftfreq(n, 1 / SR); return np.fft.irfft(np.fft.rfft(x) / (1 + (bas / np.maximum(f, 1)) ** 4) / (1 + (f / haut) ** 4), n)
def bouffee(d, bas, haut, att=.02, k=5.): n = round(d * SR); t = np.arange(n) / SR; x = filtre(R.normal(0, 1, n), bas, haut); x /= np.sqrt((x ** 2).mean()) + 1e-9; return x * np.minimum(1, t / att) * np.exp(-k * t / d)
def metal(f0, d=1.2, clair=1.): t = np.arange(round(d * SR)) / SR; return sum(a * np.sin(TAU * f0 * r * t + p) * np.exp(-t * k / d) for r, a, k, p in ((1, .5, 5, 0), (2.32, .6, 6, 1), (3.91, .5 * clair, 8, 2), (5.63, .4 * clair, 10, .5), (8.1, .3 * clair, 14, 1.5), (10.7, .2 * clair, 20, 2.5))) * np.minimum(1, t / .001) + np.pad(bouffee(.03, 1500, 9000, .001) * .3, (0, max(0, len(t) - round(.03 * SR))))[:len(t)]
def coupsourd(f0=70, d=.35): t = np.arange(round(d * SR)) / SR; return np.sin(TAU * (f0 * t + f0 * .03 * (1 - np.exp(-t * 30)))) * np.exp(-t * 7 / d) * np.minimum(1, t / .003)
def oiseau(f, n=3, d=.09): x = []; [x.extend([np.sin(TAU * np.cumsum(f * (1 + .22 * np.sin(np.linspace(0, math.pi, round(d * SR))) * (1 if j % 2 else -.7))) / SR) * np.sin(np.linspace(0, math.pi, round(d * SR))) ** 1.5, np.zeros(round(d * .6 * SR))]) for j in range(n)]; return np.concatenate(x)
def mouette():
    x = []
    for j in range(R.randint(2, 5)): n = round(R.uniform(.2, .34) * SR); q = np.linspace(0, 1, n); f = 1500 + 620 * np.sin(q * math.pi * .9) - 260 * q; p = np.cumsum(f) / SR; x += [(np.sin(TAU * p) + .55 * np.sin(2 * TAU * p) + .3 * np.sin(3 * TAU * p)) * np.sin(q * math.pi) ** .7, np.zeros(round(.06 * SR))]
    return filtre(np.concatenate(x), 900, 4200)
def vent(force=1., siffle=0.): x = souffle(90, 700, -.5) * (.45 + .75 * onde(2) * onde(3, 1)) * force; y = souffle(520, 640) * onde(3, 2) ** 2 + souffle(760, 900) * onde(2, 4) ** 3; return ster(x) + ster(y * siffle * force, 2200)
def mer(force=1., k=3): e = onde(k) ** 2.2; return ster(souffle(60, 420, -.4) * (.35 + .8 * e) * force) + ster(souffle(900, 6500, -.3) * (.05 + .42 * np.roll(e, -SR // 3)) * force, 1700)
def feu(force=1.):
    X = ster(souffle(50, 320, -.3) * (.6 + .4 * onde(7)) * force)
    for _ in range(int(150 * force)): pose(X, bouffee(R.uniform(.006, .03), 1200, 9000, .001), R.uniform(0, DUREE), R.uniform(.2, 1.6), R.uniform(-.6, .6))
    return X
def grillons(force=1.):
    X = np.zeros((2, L))
    for f, pas, pan, p in ((4300, .64, -.6, 0), (4750, .48, .5, .2), (3950, .96, .1, .4)):
        n = round(.022 * SR); g = np.concatenate([np.concatenate([np.sin(TAU * f * np.arange(n) / SR) * np.hanning(n), np.zeros(n)]) for _ in range(4)]); [pose(X, g, p + i * pas, .5 * force, pan) for i in range(round(DUREE / pas))]
    return X
def foule(force=1.): X = np.zeros(L); [X.__iadd__(souffle(b, h_) * (.3 + onde(k, p) ** 2)) for b, h_, k, p in ((180, 320, 11, 0), (380, 620, 17, 1), (700, 1100, 23, 2), (1300, 1900, 29, 3))]; return ster(X * .5 * force, 1500)
def salle(force=1.): return ster(souffle(40, 200, -.6) * force)
def tous(X, N_, t0, x, g, pan=0.): [pose(X, x() if callable(x) else x, t0 + i * DUREE / N_, g, pan) for i in range(N_)]
def marteau():                           # les instants où le marteau de la planche 7 touche l'enclume
    import planche7; d = [planche7.coup(t)[2] for t in range(48)]; return [t * B / 48 for t in range(48) if d[t] < d[t - 1] - .2]
@functools.lru_cache(None)
def fond(n):
    R.seed(100 + n); X = np.zeros((2, L)); u = lambda a=0, b=DUREE: R.uniform(a, b)
    if n == 1: X += vent(.35); [pose(X, oiseau(R.choice((2600, 3100, 3700, 4200)), R.randint(2, 6), R.uniform(.05, .1)), u(), R.uniform(.25, .7), R.uniform(-.9, .9)) for _ in range(17)]; X += foule(.12)
    if n == 2: X += vent(.7) + foule(.35); [pose(X, bouffee(.16, 120, 900, .02), u(), 1.1, R.uniform(-.8, .2)) for _ in range(16)]; [pose(X, metal(R.uniform(1700, 2600), .25, .5), u(), .10, R.uniform(-.9, .9)) for _ in range(9)]
    if n == 3: X += salle(.6); [pose(X, metal(R.uniform(2900, 4200), .35), u(), .10, R.uniform(-.7, .7)) for _ in range(9)]
    if n == 4: X += vent(1.25, .5)
    if n == 5:
        X += vent(.7) + ster(souffle(300, 1800, -.4) * .22)
        for i in range(32):
            for k, g in ((0, .9), (.12, .7), (.23, 1.)): pose(X, coupsourd(R.uniform(62, 88), .16), i * DUREE / 32 + k + R.normal(0, .006), 2.6 * g, -.5); pose(X, bouffee(.05, 300, 2200, .002), i * DUREE / 32 + k, .35 * g, -.5)
    if n == 6:
        X += mer(1., 4) + ster(souffle(1500, 8000, -.2) * .38) + vent(.8, .3)
        for i in range(4): d = 3.4; t = np.arange(round(d * SR)) / SR; z = filtre(R.normal(0, 1, len(t)), 30, 170); pose(X, z / np.sqrt((z ** 2).mean()) * np.minimum(1, t / .08) * np.exp(-t * 1.5) * (1 + .5 * np.sin(t * 19)), i * B + 2.4 + .35, 3.4 if i % 2 == 0 else 2.2, R.uniform(-.4, .6))
    if n == 7:
        X += feu(1.1); [pose(X, metal(560, 1.5), i * B + t, 1.25, .45) for i in range(4) for t in marteau()]; [pose(X, coupsourd(95, .2), i * B + t, 2., .45) for i in range(4) for t in marteau()]
        for i in range(8): m = round(1.1 * SR); pose(X, filtre(R.normal(0, 1, m), 180, 1100) * np.sin(np.linspace(0, math.pi, m)) ** 2 * 3.5, i * B / 2, .8, -.5)
    if n == 8: X += salle(.5) + feu(.18) + vent(.18)
    if n == 9: X += mer(.9) + vent(.6) + foule(.2); [pose(X, mouette(), u(), .30, R.uniform(-.2, .9)) for _ in range(5)]
    if n == 10: X += mer(1.2, 2) + vent(.35); [pose(X, mouette(), u(), .26, R.uniform(-.9, .9)) for _ in range(4)]; [pose(X, filtre(np.sin(TAU * np.cumsum(90 + 30 * np.sin(np.linspace(0, 3, SR // 2)) + R.normal(0, 60, SR // 2)) / SR), 200, 900) * np.hanning(SR // 2), u(), 1.2, .2) for _ in range(3)]
    if n == 11: X += grillons(.35) + vent(.2)
    if n == 12: X += salle(.8)
    if n == 13: X += vent(.9, .25)
    if n == 14:
        X += grillons(.4) + vent(.3)
        for i in range(32): pose(X, coupsourd(85, .12), i * B / 8, 1.8, 0); pose(X, bouffee(.07, 400, 3000, .004), i * B / 8, .5, 0)
        for i in range(48): pose(X, metal(R.uniform(1500, 2600), .12, .6), u(), .10, -.8); pose(X, coupsourd(70, .12), u(), .7, -.8)
        for i in range(8): pose(X, metal(1900, .9, .5), i * B / 2 + .166 * B, .16, -.1)
    if n == 15: X += mer(1., 3) + vent(.45); [pose(X, mouette(), u(), .30, R.uniform(-.6, .9)) for _ in range(6)]; [pose(X, bouffee(.3, 90, 700, .05), u(), 1.2, -.7) for _ in range(7)]
    return X
def coups(n, duree):
    R.seed(200 + n); X = np.zeros((2, round(duree * SR))); u = R.uniform
    if n == 11:                          # l'éveil (à 6,4 s), puis l'œuf
        t = np.arange(round(2.2 * SR)) / SR; z = filtre(R.normal(0, 1, len(t)), 300, 6000) * (t / 2.2) ** 3; pose(X, z * 1.1, 4.2, 1.); pose(X, coupsourd(48, 1.6), 6.4, 9.); d = np.arange(round(4 * SR)) / SR; [pose(X, np.sin(TAU * f * d) * np.exp(-d * 1.2) * np.minimum(1, d / .01), 6.4 + i * .05, .30, (-1) ** i * .6) for i, f in enumerate((1175, 1480, 1760, 2349, 2960, 3520, 4699))]; pose(X, metal(2349, 1.6, .5), 9.5, .9); pose(X, metal(1760, 1.4, .5), 9.72, .4); [pose(X, metal(760, .2, .2), q, .10, u(-.8, .8)) for q in np.linspace(3.3, 4.5, 8)]
    if n == 12: [pose(X, bouffee(.5, 150, 1600, .2, 3.5), q, 2.2, p) for q, p in ((5., .7), (5.15, -.7), (5.3, .8))]; pose(X, coupsourd(60, .5), 6.1, 3.)
    if n == 13:                          # la bataille, qui s'éteint
        q = np.zeros((2, L)); q += foule(1.9) + feu(1.3)
        for _ in range(64): pose(q, metal(u(900, 2400), u(.25, .7)), u(0, DUREE), u(.3, .9), u(-.9, .9))
        for _ in range(14): pose(q, bouffee(.35, 900, 5000, .12, 4.), u(0, DUREE), .9, u(-.9, .9))
        for _ in range(30): pose(q, coupsourd(u(60, 95), .2), u(0, DUREE), 2.2, u(-.9, .9))
        m = round(9.6 * SR); e = np.interp(np.arange(m) / SR, (0, .6, 7.6, 9.6), (0, 1, 1, 0)); X[:, :m] += q[:, :m] * e
    return X
