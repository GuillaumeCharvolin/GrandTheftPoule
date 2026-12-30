"""Les planches faites, à la suite, comme au lancement du jeu. python3 prologue/suite.py -> suite.mp4
Met bout à bout les planche*.mp4 (les refaire d'abord : python3 prologue/planche11.py film)."""
import os, subprocess, tempfile
ICI = os.path.dirname(os.path.abspath(__file__)); PLANCHES = range(4, 12)
if __name__ == '__main__':
    with tempfile.NamedTemporaryFile('w', suffix='.txt') as f:
        f.writelines(f"file '{ICI}/planche{n}.mp4'\n" for n in PLANCHES); f.flush()
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', f.name, '-c', 'copy', '-movflags', '+faststart', os.path.join(ICI, 'suite.mp4')], check=True)
