"""La voix du conteur : python3 prologue/son/voix.py MODELE [voix] -> prologue/son/voix/N.ogg (les phrases, une par une, avec leurs silences)
MODELE : le dossier de Supertonic 3 (paquets npm @3sln/donki-lle-voice-multi, -2 et -3) ; il faut aussi le paquet Python sherpa-onnx."""
import importlib, os, re, subprocess, sys, wave
sys.dont_write_bytecode = True; ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(ICI))
import numpy as np
SR = 44100; VOIX, VITESSE, PAS = 9, .88, 24
def machine(M):
    import sherpa_onnx as s
    f = {k: os.path.join(M, v) for k, v in dict(duration_predictor='duration_predictor.onnx', text_encoder='text_encoder.onnx', vector_estimator='vector_estimator.onnx', vocoder='vocoder.onnx', tts_json='tts.json', unicode_indexer='unicode_indexer.bin', voice_style='voice.bin').items()}; T = s.OfflineTts(s.OfflineTtsConfig(model=s.OfflineTtsModelConfig(supertonic=s.OfflineTtsSupertonicModelConfig(**f), num_threads=3)))
    def dit(txt, voix, vitesse=VITESSE): g = s.GenerationConfig(); g.sid = voix; g.speed = vitesse; g.num_steps = PAS; g.extra = {'lang': 'fr'}; return taille(np.array(T.generate(txt, g).samples))
    return dit
def taille(x):                           # coupe les silences du bord
    e = np.convolve(np.abs(x), np.ones(441) / 441, 'same'); k = np.nonzero(e > .004)[0]; x = x[max(0, k[0] - 900):k[-1] + 2600].copy(); x[:300] *= np.linspace(0, 1, 300); x[-1500:] *= np.linspace(1, 0, 1500); return x / np.abs(x).max() * .8
def phrases(n): return re.findall(r'[^.]+\.', ' '.join(importlib.import_module(f'planche{n}').TEXTE))
def ecrit(f, x): w = wave.open(f, 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x, -1, 1) * 32000).astype('<i2').tobytes()); w.close()
if __name__ == '__main__':
    dit = machine(sys.argv[1]); v = int(sys.argv[2]) if len(sys.argv) > 2 else VOIX; os.makedirs(ICI + '/voix', exist_ok=True)
    for n in range(1, 15):
        L = [];
        for p in phrases(n): L += [dit(p.strip(), v), np.zeros(int(.42 * SR))]
        x = np.concatenate(L[:-1]); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 's16le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'libopus', '-b:a', '64k', f'{ICI}/voix/{n}.ogg'], input=(np.clip(x, -1, 1) * 32000).astype('<i2').tobytes(), check=True); print(n, round(len(x) / SR, 1), flush=True)
