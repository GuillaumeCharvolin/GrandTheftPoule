"""Les coins de l'île qu'on montre à l'utilisateur (`art/kit/ile-*.png`), toujours cadrés pareil : on compare avant et après.
python3 scripts/dessin/vues.py [noms] ; quatre à la fois ; « vers=dossier » pour ne pas toucher à art/kit"""
import sys; sys.dont_write_bytecode = True
import os, subprocess, time
from concurrent.futures import ThreadPoolExecutor
ICI = os.path.dirname(os.path.abspath(__file__)); KIT = os.path.join(ICI, '..', '..', 'art', 'kit')
VUES = {'village-plaines': '82 48.4 90.6 57.4 1 agnes_rudebrise:88.6:52.35:S', 'moulins': '79.2 41.2 86 46.2 1 thibaut_lagrille:81.4:44.1:S agnes_rudebrise:84.2:44.3:S', 'champs': '72.8 44 82.2 51.6 1 martin_courtepaille:76.55:47.4:S', 'marecage': '40 57 47 63 1 hugo_ferrand:43.4:60:S',
        'carriere': '60.8 5.8 72 14.8 1 baudri_souche:64.55:10.7:S', 'chene-geant': '60.6 38.2 66.8 43 1 hugo_ferrand:63.4:42.4:S', 'cascade-village': '31.4 11 38.8 17.6 1 baudri_souche:35.6:13.1:S',
        'falaise-guilde': '49.6 61.8 58.4 69 1 agnes_rudebrise:54.2:66.9:S', 'porte-guilde-est': '57 53 64 60.4 1 hugo_ferrand:61.6:57.4:S', 'porte-guilde-nord': '50.6 47.6 57.8 53.4 1 hugo_ferrand:54.2:49.6:S',
        'porte-plaines': '96 59.8 102.6 65 1 aldric_plainval:97.2:64:S', 'place-forte': '96 53.4 109 69.4 1 aldric_plainval:103:62.4:S', 'porte-port': '27.6 46.6 35.4 52.8 1 mathilde_boncru:31.4:51.2:S', 'antre': '35.8 48.6 44.4 53.6 1 thibaut_lagrille:40.6:52.4:S',
        'porte-eau-montagnes': '46.4 20.4 53.6 24.2 1 baudri_souche:48.6:23.4:S', 'porte-montagnes-est': '59 14 66 21.6 1 baudri_souche:60.4:20.95:S', 'porte-montagnes-ouest': '38.4 14.6 45 21.6 1 baudri_souche:43.8:20.95:S', 'phare': '10.8 57.6 15.2 63.8 1 mathilde_boncru:12.8:63.05:S', 'cote-plage': '91.6 63 99.2 69.6 1 aldric_plainval:93.2:66:S', 'quai-port': '14.9 50.2 21.5 55.8 1 mathilde_boncru:17.3:52.5:S', 'phare-sud': '27.6 75.2 35.6 83.2 1 thibaut_lagrille:32.6:79.4:S', 'riviere-guilde': '56 56 64 69 1 hugo_ferrand:61.6:57.4:S'}
def rend(nom, vers=KIT):
    t = time.time(); p = os.path.join(vers, f'ile-{nom}.png'); n = '2' if nom == 'place-forte' else '1'
    q = subprocess.run([sys.executable, '-B', '-W', 'ignore', os.path.join(ICI, 'monde.py'), p, *VUES[nom].split()], capture_output=True, text=True, env={**os.environ, 'OMP_NUM_THREADS': n}, timeout=110); return f'{nom} {time.time()-t:.0f} s'+(' '+q.stderr[-300:] if q.returncode else '')
if __name__ == '__main__':
    v = next((a[5:] for a in sys.argv[1:] if a.startswith('vers=')), KIT); L = [a for a in sys.argv[1:] if '=' not in a] or list(VUES)
    with ThreadPoolExecutor(4) as e: print('\n'.join(e.map(lambda n: rend(n, v), L)))
