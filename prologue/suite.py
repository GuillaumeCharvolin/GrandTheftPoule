"""Les quinze planches à la suite, comme au lancement du jeu. python3 prologue/suite.py [bande.wav] -> suite.mp4 (avec le son, si on le donne : prologue/son/mixe.py) et suite.gif
Part des planche*.mp4 (les refaire d'abord : python3 prologue/planche11.py film)."""
import multiprocessing, os, subprocess, sys, tempfile
import numpy as np
from PIL import Image
ICI = os.path.dirname(os.path.abspath(__file__)); PLANCHES = range(1, 16); W, H = 480, 270
def morceau(n):
    """Une planche en gif : une image sur deux, une seule palette."""
    b = subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{ICI}/planche{n}.mp4', '-vf', f'fps=6.25,crop=1920:1080,scale={W}:{H}:flags=neighbor', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout
    A = np.frombuffer(b, np.uint8).reshape(-1, H, W, 3); k = len(A); q = [k // 6, k // 3, k // 2, k * 2 // 3, k - 6]; u, m = np.unique(np.concatenate([A[i] for i in q]).reshape(-1, 3) & 0xF8, axis=0, return_counts=True); u = u[m > 60] + 4; pal = Image.fromarray(np.repeat(u[None], 4, 0).astype(np.uint8)).quantize(250); G = [Image.fromarray(a).quantize(palette=pal, dither=0) for a in A]
    # dans la palette, chaque teinte compte autant, même les petites (les toits, les bannières)
    ou = os.path.join(tempfile.gettempdir(), f'suite-{os.getpid()}-{n}.gif'); G[0].save(ou, save_all=True, append_images=G[1:], duration=160, loop=0, optimize=False); return ou, k
def images(b):
    """Les images d'un gif, chacune avec sa palette : on peut alors les coller les unes derrière les autres."""
    i = 13; t = b[10]; g = b''; taille = t & 7
    if t & 128: k = 3 * 2 ** (taille + 1); g = b[i:i + k]; i += k
    def blocs(i):
        while b[i]: i += b[i] + 1
        return i + 1
    out = []
    while b[i] != 0x3B:
        if b[i] == 0x21: j = blocs(i + 2); (b[i + 1] == 0xF9) and out.append(b[i:j]); i = j
        else:
            d = bytearray(b[i:i + 10]); j = i + 10
            if d[9] & 128: k = 3 * 2 ** ((d[9] & 7) + 1); c = b[j:j + k]; j += k
            else: c = g; d[9] = (d[9] & 0x40) | 128 | taille
            e = blocs(j + 1); out.append(bytes(d) + c + b[j:e]); i = e
    return b''.join(out)
if __name__ == '__main__':
    with tempfile.NamedTemporaryFile('w', suffix='.txt') as f:
        f.writelines(f"file '{ICI}/planche{n}.mp4'\n" for n in PLANCHES); f.flush()
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', f.name, *(['-i', sys.argv[1], '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k'] if len(sys.argv) > 1 else ['-c', 'copy']), '-movflags', '+faststart', os.path.join(ICI, 'suite.mp4')], check=True)
    with multiprocessing.Pool() as p: M = p.map(morceau, PLANCHES, 1)
    with open(os.path.join(ICI, 'suite.gif'), 'wb') as f:
        f.write(b'GIF89a' + W.to_bytes(2, 'little') + H.to_bytes(2, 'little') + b'\x70\0\0' + b'\x21\xff\x0bNETSCAPE2.0\x03\x01\0\0\0')
        for ou, k in M: f.write(images(open(ou, 'rb').read())); os.remove(ou)
        f.write(b'\x3b')
    print(sum(k for _, k in M), 'images')
