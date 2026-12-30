"""Les planches faites, à la suite, comme au lancement du jeu. python3 prologue/suite.py -> suite.gif, suite.mp4
Le mp4 met bout à bout les planche*.mp4 (les refaire d'abord : planche8.py film) ; le gif dessine les planches en parallèle."""
import importlib, os, subprocess, sys, tempfile
from concurrent.futures import ProcessPoolExecutor
sys.dont_write_bytecode = True; ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
PLANCHES = ('planche4', 'planche5', 'planche6', 'planche7', 'planche8', 'planche9', 'planche10')
def images(nom): return [x.resize((960, 540), 0).quantize(200, dither=0) for k, x in enumerate(importlib.import_module(nom).film()) if k % 2 == 0]
if __name__ == '__main__':
    ou = os.path.join(ICI, 'suite')
    with tempfile.NamedTemporaryFile('w', suffix='.txt') as f:
        f.writelines(f"file '{ICI}/{n}.mp4'\n" for n in PLANCHES); f.flush()
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', f.name, '-c', 'copy', '-movflags', '+faststart', ou + '.mp4'], check=True)
    with ProcessPoolExecutor(4) as p: g = sum(p.map(images, PLANCHES), [])
    g[0].save(ou + '.gif', save_all=True, append_images=g[1:], duration=160, loop=0)
