"""Le son du prologue : la musique, les bruits, la voix, ensemble. python3 prologue/son/mixe.py MUSIQUE SORTIE
MUSIQUE : le dossier écrit par musique.py. Écrit dans SORTIE : bande.wav (tout, calé sur suite.mp4), et pour la page à diapositives m-*.mp3 (les musiques, en boucle), fN.mp3 (les fonds, en boucle), vN.mp3 (la voix et les coups)."""
import os, subprocess, sys, wave
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ICI]
import numpy as np
import bruits as B
SR = B.SR; db = lambda v: 10 ** (v / 20)
# la musique de chaque planche, son niveau ; une même musique continue d'une planche à l'autre
MUS = {1: 'village', 2: 'empire', 3: 'empire', 4: 'legendes', 5: 'legendes', 6: 'legendes', 7: 'forge', 8: 'poule', 9: 'guerre', 10: 'guerre', 11: 'eveil', 12: 'querelle', 13: 'treize', 14: 'voleur', 15: 'final'}
NIV = dict(village=-20, empire=-19.5, legendes=-18.5, forge=-19.5, poule=-20.5, guerre=-18.5, eveil=-18.5, querelle=-20.5, exil=-20.5, voleur=-21, final=-16.5); FOND = {1: -31, 2: -30, 3: -36, 4: -27, 5: -27, 6: -26, 7: -27, 8: -37, 9: -28, 10: -27, 11: -37, 12: -40, 13: -31, 14: -31, 15: -28}; COUPS = {11: -22, 12: -30, 13: -24}
DEBUT = {11: 1.5, 8: 1.5, 6: .9}; DEUX = {13: 8.5}          # quand la voix commence ; quand vient sa deuxième phrase
def lit(f): b = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-'], capture_output=True, check=True).stdout; return np.frombuffer(b, '<f4').reshape(-1, 2).T.astype(float)
def rms(x): m = (x ** 2).mean(0); k = SR // 4; v = m[:len(m) // k * k].reshape(-1, k).mean(1); return np.sqrt(v[v > v.max() * .02].mean())
def regle(x, d): return x * db(d) / rms(x)
def reverb(x, d=1.1, g=.1): r = np.random.RandomState(5); n = round(d * SR); h = r.normal(0, 1, (2, n)) * np.exp(-np.arange(n) / SR * 6.9 / d); h[:, :round(.012 * SR)] = 0; h /= np.sqrt((h ** 2).sum(1, keepdims=True)); m = x.shape[1] + n; F = lambda a: np.fft.rfft(a, m); y = np.fft.irfft(F(x) * F(h), m); return np.pad(x, ((0, 0), (0, n))) + np.stack([B.filtre(z, 200, 5000) for z in y]) * g
def voix(n):
    f = f'{ICI}/voix/{n}.ogg'
    if not os.path.exists(f): return None
    x = lit(f)[0]; L = B.DUREE; t0 = DEBUT.get(n, 1.1)
    if n in DEUX: k = np.abs(x) > .004; e = np.convolve(k, np.ones(round(.3 * SR)), 'valid') < 3; i = np.nonzero(e & (np.arange(len(e)) > SR))[0][0] + round(.15 * SR); x = np.concatenate([x[:i], np.zeros(max(0, round((DEUX[n] - t0) * SR) - i - round(.25 * SR))), x[i:]])
    x = B.filtre(x, 60, 11000); x = x + .35 * B.filtre(x, 90, 260); e = np.sqrt(np.convolve(x ** 2, np.ones(2205) / 2205, 'same')); x = x / np.maximum(e / .12, 1) ** .4          # un peu de grave, et le même volume du début à la fin
    return np.pad(regle(reverb(np.stack([x, x]), 1.3, .11), -17.5), ((0, 0), (round(t0 * SR), 0)))
def musique(nom, D, duree=None):         # en boucle : la résonance de la fin revient au début
    import musique as M
    if nom == 'treize':                  # la guerre, puis l'exil
        a, b = musique('guerre', D), musique('exil', D); k = round(7.9 * SR); y = np.zeros((2, k + b.shape[1])); q = min(a.shape[1], k + 2 * SR); y[:, :q] += a[:, :q] * np.interp(np.arange(q) / SR, (0, 7.2, 9.9), (1, 1, 0)); y[:, k:] += b; return y
    bpm, fin, _ = M.MORCEAUX[nom](); x = regle(lit(f'{D}/{nom}.wav'), NIV[nom]); L = round(fin * 60 / bpm * SR)
    if nom in ('final', 'eveil'): return x[:, :L + 3 * SR] * np.interp(np.arange(min(x.shape[1], L + 3 * SR)) / SR, (0, L / SR, L / SR + 3), (1, 1, 0))
    y = x[:, :L].copy(); r = x[:, L:2 * L]; y[:, :r.shape[1]] += r; return y
def boucle(x, n): return np.tile(x, (1, n // x.shape[1] + 1))[:, :n]
def ecrit(f, x):
    p = max(np.abs(x).max(), 1e-9); x = x * min(1, .97 / p); w = ['-c:a', 'libmp3lame', '-b:a', '128k'] if f.endswith('mp3') else ['-c:a', 'pcm_s16le']; subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', *w, f], input=x.T.astype('<f4').tobytes(), check=True)
def duree(n): return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f'{ICI}/../planche{n}.mp4'], capture_output=True, text=True, check=True).stdout)
if __name__ == '__main__':
    D, S = sys.argv[1:3]; os.makedirs(S, exist_ok=True); T = {n: duree(n) for n in range(1, 16)}; s = np.cumsum([0] + [T[n] for n in range(1, 16)]); n_ = round(s[-1] * SR) + SR; M, F, V = (np.zeros((2, n_)) for _ in range(3)); MU = {m: musique(m, D) for m in dict.fromkeys(MUS.values())}
    i = 1
    while i < 16:                        # la musique : d'un seul tenant par morceau, fondue au changement
        j = i
        while j < 15 and MUS[j + 1] == MUS[i]: j += 1
        a, b = s[i - 1], s[j]; L = round((b - a + 1.4) * SR); x = MU[MUS[i]]; x = boucle(x, L) if MUS[i] not in ('final', 'eveil', 'treize') else np.pad(x, ((0, 0), (0, max(0, L - x.shape[1]))))[:, :L]; t = np.arange(L) / SR; e = np.interp(t, (0, .25, b - a - .3, b - a + 1.3), (0, 1, 1, 0)) if i < 15 else np.interp(t, (0, .25, b - a - 1.2, b - a), (0, 1, 1, 0)); k = round(a * SR); q = min(L, n_ - k); M[:, k:k + q] += (x * e)[:, :q]; i = j + 1
    for n in range(1, 16):
        k = round(s[n - 1] * SR); f = regle(B.fond(n), FOND[n]); ecrit(f'{S}/f{n}.mp3', f); L = round((T[n] + .4) * SR); e = np.interp(np.arange(L) / SR, (0, .6, T[n] - .5, T[n] + .4), (0, 1, 1, 0)); q = min(L, n_ - k); F[:, k:k + q] += (boucle(f, L) * e)[:, :q]; v = voix(n); c = B.coups(n, T[n]); y = np.zeros((2, max(round(T[n] * SR), 0 if v is None else v.shape[1])))
        if n in COUPS: c = regle(c, COUPS[n]); y[:, :c.shape[1]] += c; F[:, k:k + c.shape[1]] += c[:, :n_ - k]
        if v is not None: y[:, :v.shape[1]] += v; q = min(v.shape[1], n_ - k); V[:, k:k + q] += v[:, :q]; print(n, 'planche %.1f s, voix jusqu\'à %.1f s' % (T[n], v.shape[1] / SR - 1.3))
        ecrit(f'{S}/v{n}.mp3', y)
    for m, x in MU.items(): ecrit(f'{S}/m-{m}.mp3', x)
    e = np.sqrt(np.convolve((V ** 2).mean(0)[::441], np.ones(40) / 40, 'same')); e = np.clip(e / .05, 0, 1); e = np.convolve(np.pad(e, 30, 'edge'), np.ones(61) / 61, 'valid'); e = np.interp(np.arange(n_), np.arange(len(e)) * 441, e)       # la musique s'efface sous la voix
    X = M * (1 - .56 * e) + F * (1 - .35 * e) + V; X = X[:, :round(s[-1] * SR)]; ecrit(f'{S}/bande.wav', X); print('crête %.2f' % np.abs(X).max(), 'voix %.1f dB, musique sous la voix %.1f dB' % (20 * np.log10(rms(V)), 20 * np.log10(np.sqrt(((M * (1 - .56 * e))[:, e > .8] ** 2).mean()))))
