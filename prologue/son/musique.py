"""La musique du prologue : un seul morceau, d'un bout à l'autre. python3 prologue/son/musique.py SORTIE -> fil.wav
Jouée par fluidsynth avec la banque libre FluidR3 (licence MIT) : apt-get install fluidsynth fluid-soundfont-gm. Une note = (temps, durée, hauteur, force), en noires."""
import math, os, random, struct, subprocess, sys
SF = '/usr/share/sounds/sf2/FluidR3_GM.sf2'
NOM = dict(C=0, D=2, E=4, F=5, G=7, A=9, B=11)
def h(s): a = NOM[s[0]] + s.count('#') - s.count('b'); return a + 12 * (int(s[-1]) + 1)
GM = dict(cloches=14, glock=9, luth=24, pizz=45, harpe=46, timbales=47, violon=40, alto=41, celle=42, basse=43, cordes=48, lentes=49, choeur=52, voix=53, trompette=56, trombone=57, tuba=58, cor=60, cuivres=61, hautbois=68, basson=70, clar=71, flute=73, bec=74, taiko=116)
def midi(f, bpm, P, fin):
    """P : [(instrument, volume, panoramique, notes, souffle)] ; souffle : les notes tenues enflent puis retombent."""
    r = random.Random(3); vl = lambda n: bytes([(n >> s & 127) | (128 if s else 0) for s in (21, 14, 7, 0) if s == 0 or n >> s]); T = [b'\0\xff\x51\x03' + int(60e6 / bpm).to_bytes(3, 'big') + b'\0\xff\x2f\0']
    for k, (ins, vol, pan, notes, souffle) in enumerate(P):
        ch = k + (k >= 9); E = [(0, bytes([0xC0 | ch, GM[ins]])), (0, bytes([0xB0 | ch, 7, vol])), (0, bytes([0xB0 | ch, 10, pan])), (0, bytes([0xB0 | ch, 91, 70])), (0, bytes([0xB0 | ch, 11, 110]))]
        for t, d, p, v in notes:
            t0 = max(0, int(t * 480 + r.gauss(0, 7))); t1 = t0 + max(30, int(d * 480 * .97)); q = h(p) if isinstance(p, str) else p; E += [(t0, bytes([0x90 | ch, q, max(1, min(127, int(v + r.gauss(0, 4))))])), (t1, bytes([0x80 | ch, q, 0]))]
            if souffle and d >= 1.5: E += [(t0 + int((t1 - t0) * j / 8), bytes([0xB0 | ch, 11, int(84 + 40 * math.sin(math.pi * min(1, j / 8 * 1.1)))])) for j in range(8)]
        E.sort(key=lambda z: z[0]); b = b''; a = 0
        for t, e in E: b += vl(t - a) + e; a = t
        T.append(b + vl(max(0, int(fin * 480) - a)) + b'\xff\x2f\0')
    open(f, 'wb').write(b'MThd' + struct.pack('>IHHH', 6, 1, len(T), 480) + b''.join(b'MTrk' + struct.pack('>I', len(t)) + t for t in T))
# le thème : huit mesures, en ré mineur ; en ré majeur pour l'île heureuse et pour la fin
MIN = [(0, 1.5, 'D4'), (1.5, .5, 'E4'), (2, 1, 'F4'), (3, 1, 'A4'), (4, 1.5, 'G4'), (5.5, .5, 'F4'), (6, 2, 'E4'), (8, 1, 'F4'), (9, .5, 'G4'), (9.5, .5, 'A4'), (10, 1, 'C5'), (11, 1, 'A4'), (12, 4, 'D5'), (16, 1.5, 'D5'), (17.5, .5, 'C5'), (18, 1, 'Bb4'), (19, 1, 'A4'), (20, 1.5, 'G4'), (21.5, .5, 'A4'), (22, 1, 'Bb4'), (23, 1, 'G4'), (24, 1, 'A4'), (25, 1, 'F4'), (26, 1, 'E4'), (27, 1, 'C#4'), (28, 4, 'D4')]
AMIN = ['D3 F3 A3', 'C3 E3 G3', 'F3 A3 C4', 'Bb2 D3 F3', 'Bb2 D3 F3', 'G2 Bb2 D3', 'A2 C#3 E3', 'D3 F3 A3']
MAJ = [(a, b, {'F4': 'F#4', 'C5': 'B4' if a == 10 else 'C#5', 'Bb4': 'B4'}.get(p, p)) for a, b, p in MIN]
AMAJ = ['D3 F#3 A3', 'A2 C#3 E3', 'B2 D3 F#3', 'G2 B2 D3', 'B2 D3 F#3', 'G2 B2 D3', 'A2 C#3 E3', 'D3 F#3 A3']
oct_ = lambda N, o: [(a, b, (h(p) if isinstance(p, str) else p) + 12 * o, *v) for a, b, p, *v in N]
def force(N, v, t0=0, k=1., hum=8): return [(t0 + a * k, b * k, p, v + hum * (a % 4 == 0)) for a, b, p in N]
def tenu(A, v, t0=0, m=4, o=0): return [(t0 + i * m, m, h(p) + 12 * o, v) for i, a in enumerate(A) for p in a.split()]
def basse(A, v, t0=0, m=4, o=-1): return [(t0 + i * m, m, h(a.split()[0]) + 12 * o, v) for i, a in enumerate(A)]
def arpege(A, v, t0=0, m=4, pas=.5, o=1, motif=(0, 1, 2, 3, 4, 3, 2, 1)):
    R = []
    for i, a in enumerate(A):
        q = [h(p) for p in a.split()]; q += [x + 12 for x in q]
        for j in range(int(m / pas)): R.append((t0 + i * m + j * pas, pas * 1.8, q[motif[j % len(motif)]] + 12 * o, v + 10 * (j == 0) - 4 * (j % 2)))
    return R
def rythme(t0, n, m, coups, p): return [(t0 + i * m + a, .4, p, v) for i in range(n) for a, v in coups]
# LE FIL (1/1/2027 : « il faudrait quelque chose avec une meilleur continuité ») : un seul morceau du début à la fin, un seul tempo, un seul ton, la même harpe qui ne s'arrête presque jamais.
# Une mesure = 2,553 s. Les scènes y entrent en ajoutant ou en retirant des instruments, sans coupure ; deux instants sont calés sur l'image : l'éveil (mesure 48) et le titre (mesure 72).
VILLAGE = ['D3 F#3 A3', 'G2 B2 D3', 'D3 F#3 A3', 'A2 C#3 E3']
ACC = (VILLAGE                                                                          # 0  le village
    + ['D3 F3 A3', 'Bb2 D3 F3', 'G2 Bb2 D3', 'A2 C#3 E3', 'D3 F3 A3']                    # 4  l'Empire
    + ['Bb2 D3 F3', 'F3 A3 C4', 'G2 Bb2 D3', 'A2 D3 E3', 'A2 C#3 E3']                    # 9  les coffres
    + AMIN[:4] + AMIN[4:] + ['Bb2 D3 F3', 'C3 E3 G3', 'F3 A3 C4', 'G2 Bb2 D3', 'A2 C#3 E3']      # 14 l'épée, 18 la coupe, 22 la boussole
    + ['D3 F3 A3', 'D3 F3 Bb3', 'D3 G3 Bb3', 'E3 G3 Bb3', 'A2 C#3 E3', 'A2 C#3 G3']      # 27 la forge
    + ['D3 F#3 A3', 'G2 B2 D3', 'A2 C#3 E3', 'D3 F3 A3']                                 # 33 la poule
    + ['D3 F3 A3', 'Bb2 D3 F3', 'G2 Bb2 D3', 'A2 C#3 E3']                                # 37 la flotte
    + ['Bb2 D3 F3', 'F3 A3 C4', 'C3 E3 G3', 'D3 F3 A3', 'G2 Bb2 D3']                     # 41 la plage
    + ['D3 A3', 'D3 A3']                                                                 # 46 la veillée
    + ['D3 F#3 A3', 'A2 C#3 E3', 'B2 D3 F#3', 'G2 B2 D3'] + ['D3 F3 A3', 'D3 F3 Bb3', 'E3 G3 Bb3', 'A2 C#3 E3', 'A2 C#3 G3']            # 48 l'éveil, 52 les mains
    + ['D3 F3 A3', 'Bb2 D3 F3', 'A2 C#3 E3'] + ['D3 F3 A3', 'Bb2 D3 F3', 'G2 Bb2 D3', 'A2 C#3 E3']       # 57 la guerre, 60 l'exil
    + ['D3 F3 A3', 'C3 E3 G3', 'Bb2 D3 F3', 'A2 C#3 E3', 'D3 F3 A3'] + ['G2 B2 D3', 'D3 F#3 A3', 'A2 C#3 E3']     # 64 le voleur, 69 la mer
    + AMAJ + ['D3 F#3 A3'] * 2)                                                          # 72 le titre, 80 la fin
def fil():
    assert len(ACC) == 82, len(ACC); S = lambda a, b, v0, v1=None: [(m, v0 + ((v1 if v1 is not None else v0) - v0) * (m - a) / max(1, b - a - 1)) for m in range(a, b)]; Q = [[h(p) for p in a.split()] for a in ACC]
    def chante(N, m, v, o=0, k=1.): return [(t0 + m * 4, d, p, x) for t0, d, p, x in oct_(force(N, v, 0, k), o)]
    d1, d2 = [x for x in MIN if x[0] < 16], [(a - 16, b, p) for a, b, p in MIN if a >= 16]; M1, M2 = [x for x in MAJ if x[0] < 16], [(a - 16, b, p) for a, b, p in MAJ if a >= 16]
    # la harpe, d'un bout à l'autre : huit croches par mesure, le même dessin ; elle ne se tait qu'à la veillée
    har = []
    for m, v in S(0, 4, 62) + S(4, 9, 56) + S(9, 14, 58) + S(14, 27, 62, 74) + S(27, 33, 70, 82) + S(33, 37, 58) + S(37, 41, 70) + S(41, 46, 58, 44) + S(48, 52, 86) + S(52, 57, 58, 74) + S(57, 60, 76) + S(60, 64, 52) + S(64, 69, 62, 66) + S(69, 72, 60, 84) + S(72, 80, 86): q = Q[m] + [x + 12 for x in Q[m]]; har += [(m * 4 + j * .5, .95, q[k % len(q)] + 12, v + 9 * (j == 0) - 5 * (j % 2)) for j, k in enumerate((0, 1, 2, 3, 4, 3, 2, 1))]; har += [(m * 4 + j * .5 + .25, .5, q[k % len(q)] + 24, v - 16) for j, k in enumerate((2, 3, 4, 5, 5, 4, 3, 2))] if 48 <= m < 52 or m >= 72 else []
    har += [(47 * 4 + 3 + i / 14, 1.5, h('D4') + x, 50 + i * 3) for i, x in enumerate((0, 2, 4, 7, 9, 12, 14, 16, 19, 21, 24, 26, 28, 31))] + [(71 * 4 + 3 + i / 12, 1.5, h('A3') + x, 58 + 3 * i) for i, x in enumerate((0, 3, 5, 7, 10, 12, 15, 17, 19, 22, 24, 27))] + [(320 + i / 5, 6, h('D3') + k, 74 - i) for i, k in enumerate((0, 7, 12, 16, 19, 24, 28, 31, 36))]
    # le tapis de cordes : toujours là, il porte l'harmonie d'une scène à l'autre
    tap = [(m * 4, 4.15, p + (12 if 48 <= m < 52 or m >= 72 else 0), v) for m, v in S(0, 4, 46, 52) + S(4, 9, 62, 66) + S(9, 14, 60, 64) + S(14, 27, 62, 78) + S(27, 33, 76, 92) + S(33, 37, 50) + S(37, 41, 78, 88) + S(41, 46, 66, 50) + S(46, 48, 42) + S(48, 52, 96, 84) + S(52, 57, 62, 80) + S(57, 60, 88, 80) + S(60, 64, 62, 54) + S(64, 69, 54, 60) + S(69, 72, 62, 90) + S(72, 80, 90) for p in Q[m]] + [(320, 8, p + 12, 84) for p in Q[80]]
    bas = [(m * 4, 4.1, Q[m][0] - 12, v) for m, v in S(4, 9, 76) + S(9, 14, 60) + S(14, 27, 68, 82) + S(27, 33, 84, 96) + S(37, 41, 88) + S(41, 46, 60) + S(48, 52, 90) + S(52, 57, 66, 84) + S(57, 60, 92) + S(60, 64, 60) + S(69, 72, 64, 88) + S(72, 80, 94)] + [(320, 8, 'D2', 96)]
    # le moteur : les violoncelles doublent la harpe quand ça se tend
    mot = [(m * 4 + j * .5, .4, Q[m][(0, 0, 2, 0, 1, 0, 2, 1)[j] % len(Q[m])] + (12 if j in (2, 6) else 0), v + 14 * (j % 4 == 0)) for m, v in S(14, 27, 46, 62) + S(27, 33, 66, 84) + S(37, 41, 80, 90) + S(52, 57, 50, 82) + S(57, 60, 92, 86) for j in range(8)]
    piz = [(m * 4 + j * .5, .35, Q[m][0] - (0 if j % 4 == 0 else 5) if j % 2 == 0 else p, 84 if j % 2 == 0 else 60) for m in [*range(33, 37), *range(64, 69)] for j in range(8) for p in (Q[m][:1] if j % 2 == 0 else Q[m][1:])]
    tim = [(m * 4 + a, .5, h('D2') if Q[m][0] % 12 != 9 else h('A2'), v + w) for m, v in S(4, 9, 60) + S(14, 27, 46, 70) + S(27, 33, 70, 92) + S(37, 41, 86, 96) + S(52, 57, 52, 78) + S(57, 60, 96) + S(72, 80, 84) for a, w in ((0, 18), (2, 0), (3, -6), (3.5, 2))] + [(191 + j / 8, .2, 'D2', 34 + 8 * j) for j in range(8)] + [(192, 2, 'D2', 112)] + [(284 + j / 6, .2, 'A2', 30 + 3 * j) for j in range(24)] + [(288, 2, 'D2', 118), (320, 2, 'D2', 114)]
    tai = [(m * 4 + a, .4, 41, v + w) for m, v in S(4, 9, 58) + S(27, 33, 60, 84) + S(37, 41, 92, 104) + S(57, 60, 106, 98) + S(72, 80, 76) for a, w in (((0, 10), (1.5, -18), (2, 0), (3, -10), (3.5, -4)) if m in range(37, 41) or m in range(57, 60) else ((0, 8), (2.5, -14)))]
    bec = chante([(0, 1, 'D4'), (1, .5, 'E4'), (1.5, .5, 'F#4'), (2, 2, 'A4'), (4, 1.5, 'G4'), (5.5, .5, 'F#4'), (6, 2, 'D4'), (8, 1, 'F#4'), (9, .5, 'G4'), (9.5, .5, 'A4'), (10, 1, 'D5'), (11, 1, 'A4'), (12, 3, 'E4')], 0, 74, 1)
    hau = chante([(1, 1.5, 'D5'), (2.5, .5, 'C5'), (3, 1, 'Bb4'), (4, 1.5, 'A4'), (5.5, .5, 'Bb4'), (6, 2, 'C5'), (8, 1.5, 'Bb4'), (9.5, .5, 'A4'), (10, 2, 'G4'), (12, 2, 'A4'), (14, 2, 'D4'), (16, 3, 'E4')], 9, 74) + chante([(1, 1, 'D4'), (2, 1, 'F4'), (3, 1, 'Bb4'), (4, 3, 'A4'), (7, 1, 'F4'), (8, 1.5, 'G4'), (9.5, .5, 'E4'), (10, 2, 'C4'), (12, 1.5, 'D4'), (13.5, .5, 'E4'), (14, 2, 'F4'), (16, 3, 'D4')], 41, 72) + chante([(0, 1.5, 'D4'), (1.5, .5, 'E4'), (2, 1, 'F4'), (3, 1, 'A4'), (4, 2, 'F4'), (6, 2, 'D4'), (8, 1.5, 'Bb4'), (9.5, .5, 'A4'), (10, 2, 'G4'), (12, 3, 'E4')], 60, 74)
    cor = chante([(0, 1.5, 'D3'), (1.5, .5, 'E3'), (2, 1, 'F3'), (3, 1, 'A3'), (4, 3, 'F3'), (7, 1, 'E3'), (8, 3, 'D3'), (11, 1, 'Bb2'), (12, 4, 'A2'), (16, 3, 'D3')], 4, 82) + chante(d1, 14, 90) + chante([(0, 2, 'F4'), (2, 2, 'D4'), (4, 3, 'E4'), (7, 1, 'G4'), (8, 2, 'A4'), (10, 2, 'F4'), (12, 2, 'D4'), (14, 2, 'Bb3'), (16, 4, 'C#4')], 22, 82) + chante(d1, 27, 96) + chante([(0, 2, 'A4'), (2, 2, 'G4'), (4, 3.5, 'E4')], 31, 98) + chante([(0, 3, 'D4'), (3, 1, 'E4'), (4, 3, 'F4'), (7, 1, 'D4'), (8, 2, 'G4'), (10, 2, 'Bb4'), (12, 4, 'A4')], 37, 98) + chante(M1, 48, 84) + chante([(0, 2, 'D4'), (2, 2, 'F4'), (4, 2, 'F4'), (6, 2, 'D4'), (8, 4, 'C#4')], 57, 96) + chante([(0, 3, 'B3'), (3, 1, 'D4'), (4, 4, 'A3'), (8, 3, 'E4')], 69, 72) + chante(MAJ, 72, 100) + [(320, 8, 'F#4', 92)]
    vio = chante(d2, 18, 88, 1) + chante([(0, 1, 'D5'), (1, 1, 'C5'), (2, 2, 'Bb4'), (4, 2, 'C5'), (6, 2, 'E5'), (8, 1.5, 'F5'), (9.5, .5, 'E5'), (10, 2, 'C5'), (12, 2, 'D5'), (14, 2, 'Bb4'), (16, 4, 'A4')], 22, 86) + chante([(0, 2, 'A4'), (2, 2, 'D5'), (4, 2, 'F5'), (6, 2, 'D5'), (8, 2, 'G5'), (10, 2, 'F5'), (12, 2, 'G5'), (14, 2, 'E5'), (16, 2, 'A5'), (18, 2, 'E5'), (20, 3.5, 'C#5')], 27, 90) + chante(M1, 48, 90, 1) + chante([(0, 3, 'A4'), (3, 1, 'Bb4'), (4, 3, 'D5'), (7, 1, 'C#5'), (8, 2, 'E5'), (10, 2, 'D5'), (12, 4, 'E5'), (16, 2, 'G5'), (18, 2, 'E5'), (20, 2, 'F5'), (22, 2, 'D5'), (24, 2, 'D5'), (26, 2, 'F5'), (28, 4, 'E5')], 52, 84) + chante(MAJ, 72, 96, 1)
    cho = [(m * 4, 4.15, p + 12, v) for m, v in S(22, 27, 62, 74) + S(29, 33, 74, 94) + S(39, 41, 82) + S(48, 52, 100, 84) + S(57, 60, 84) + S(72, 80, 90) for p in Q[m]] + [(320, 8, p + 12, 88) for p in Q[80]]
    bsn = chante([(0, .5, 'D3'), (.5, .5, 'E3'), (1, .5, 'F#3'), (1.5, .5, 'A3'), (2, .5, 'G3'), (2.5, .5, 'F#3'), (3, .7, 'E3'), (4, .5, 'G3'), (4.5, .5, 'F#3'), (5, .5, 'G3'), (5.5, .5, 'B3'), (6, 1, 'A3'), (7, .7, 'G3'), (8, .5, 'E3'), (8.5, .5, 'F#3'), (9, .5, 'G3'), (9.5, .5, 'G#3'), (10, 1.4, 'A3'), (12, 3, 'D3')], 33, 90)
    cla = chante([(0, .5, 'D4'), (.5, .5, 'E4'), (1, .5, 'F4'), (1.5, .5, 'A4'), (2, .5, 'G#4'), (2.5, .5, 'A4'), (3, .7, 'F4'), (4, .5, 'G4'), (4.5, .5, 'F4'), (5, .5, 'E4'), (5.5, .5, 'G4'), (6, 1.4, 'C4'), (8, .5, 'D4'), (8.5, .5, 'F4'), (9, .5, 'Bb4'), (9.5, .5, 'A4'), (10, .5, 'G4'), (10.5, .5, 'F4'), (11, .7, 'D4'), (12, .5, 'E4'), (12.5, .5, 'F4'), (13, .5, 'E4'), (13.5, .5, 'C#4'), (14, 1.4, 'A3'), (16, 3, 'D4')], 64, 86)
    cel = [(184, 2, 'D3', 70), (186, 1, 'F3', 66), (187, 1, 'E3', 66), (188, 2.8, 'D3', 58)]; clo = [(192, 6, 'D5', 100), (200, 5, 'F#5', 70), (288, 6, 'D5', 104), (304, 6, 'B4', 76), (320, 9, 'D5', 104)]; glo = chante(M1, 48, 60, 2) + chante(MAJ, 72, 56, 2); tro = chante([x for x in MAJ if x[0] >= 12], 72, 88) + [(320, 8, 'D5', 84)]; tbn = chante([(0, 4, 'D3'), (4, 4, 'F3'), (8, 4, 'G3'), (12, 4, 'A3')], 37, 84) + chante([(0, 4, 'D3'), (4, 4, 'F3'), (8, 4, 'E3')], 57, 84) + [(4 * m, 4, Q[m][0], v) for m, v in S(29, 33, 66, 88) + S(76, 80, 84)] + [(320, 8, 'D3', 84)]
    return 94.0, 328, [('harpe', 96, 44, har, 0), ('lentes', 92, 64, tap, 1), ('basse', 88, 72, bas, 1), ('celle', 86, 80, mot, 0), ('pizz', 104, 58, piz, 0), ('timbales', 98, 64, tim, 0), ('taiko', 92, 64, tai, 0), ('bec', 92, 82, bec, 1), ('hautbois', 100, 74, hau, 1), ('cor', 104, 52, cor, 1), ('cordes', 94, 46, vio, 1), ('choeur', 90, 64, cho, 1), ('basson', 104, 78, bsn, 0), ('clar', 98, 50, cla, 0), ('alto', 104, 62, cel, 1)] , [('cloches', 84, 64, clo, 0), ('glock', 64, 84, glo, 0), ('trompette', 72, 82, tro, 1), ('trombone', 82, 78, tbn, 1)]
def joue(ou):                            # seize canaux par fichier : deux fichiers, ajoutés l'un à l'autre ; puis l'éveil et le titre calés sur l'image
    bpm, fin, A, B = fil(); F = []
    for k, P in enumerate((A, B)):
        f = f'{ou}/fil{k}'; midi(f + '.mid', bpm, P, fin + 4); subprocess.run(['fluidsynth', '-ni', '-q', '-g', '.5', '-r', '44100', '-R', '1', '-C', '0', '-o', 'synth.reverb.room-size=.78', '-o', 'synth.reverb.level=.7', '-o', 'synth.reverb.width=.9', '-o', 'synth.reverb.damp=.25', '-o', 'synth.polyphony=768', '-F', f + '.wav', SF, f + '.mid'], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); F += ['-i', f + '.wav']
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *F, '-filter_complex', 'amix=inputs=2:normalize=0:duration=longest', '-c:a', 'pcm_s16le', f'{ou}/fil.wav'], check=True)
if __name__ == '__main__': os.makedirs(sys.argv[1], exist_ok=True); joue(sys.argv[1])
