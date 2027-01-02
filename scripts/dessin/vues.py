"""Les coins de l'île qu'on montre à l'utilisateur (`art/kit/ile-*.png`), toujours cadrés pareil : on compare avant et après.
python3 scripts/dessin/vues.py [noms] ; quatre à la fois ; « vers=dossier » pour ne pas toucher à art/kit"""
import sys; sys.dont_write_bytecode = True
import os, subprocess, tempfile, threading, time
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
ICI = os.path.dirname(os.path.abspath(__file__)); KIT = os.path.join(ICI, '..', '..', 'art', 'kit')
VUES = {'village-plaines': '82 48.4 90.6 57.4 1 agnes_rudebrise:88.6:52.35:S', 'moulins': '79.2 41.2 86 46.2 1 thibaut_lagrille:81.4:44.1:S agnes_rudebrise:84.2:44.3:S', 'champs': '72.8 44 82.2 51.6 1 martin_courtepaille:76.55:47.4:S', 'marecage': '40 57 47 63 1 hugo_ferrand:43.4:60:S',
        'carriere': '60.8 5.8 72 14.8 1 baudri_souche:64.55:10.7:S', 'chene-geant': '60.6 38.2 66.8 43 1 hugo_ferrand:63.4:42.4:S', 'cascade-village': '31.4 11 38.8 17.6 1 baudri_souche:35.6:13.1:S',
        'falaise-guilde': '49.6 61.8 58.4 69 1 agnes_rudebrise:54.2:66.9:S', 'porte-guilde-est': '57 53 64 60.4 1 hugo_ferrand:61.6:57.4:S', 'porte-guilde-nord': '50.6 47.6 57.8 53.4 1 hugo_ferrand:54.2:49.6:S',
        'taverne-chene': '90 54.2 97 60.2 1 aldric_plainval:92.55:57.72:E agnes_rudebrise:94.62:57.74:O hugo_ferrand:93.55:57.7:N josselin_piedferme:93.8:57.75:O', 'porte-plaines': '96 59.8 102.6 65 1 aldric_plainval:97.2:64:S', 'place-forte': '97 53.6 112.4 74.4 1 aldric_plainval:104.42:66.24:E ermengarde_comptebien:104.78:66.3:O helene_lafronde:99.3:61.72:S josselin_piedferme:100.32:62.1:O hugo_ferrand:105.14:65.0:S agnes_rudebrise:106.36:65.0:S beatrix_plainval:101.655:58.62:N isaure_plainval:105.75:59.3:S godefroy_briseserpolet:105.46:70.14:E thibaut_lagrille:102.3:71.66:S aymeric_hautepierre:106.06:70.14:O yolande_fierlance:107.6:66.3:O clemence_hautepierre:108.6:71.62:S gautier_roussel:103.4:72.64:S:1:M roland_grosbras:108.6:72.64:S:1:M martin_courtepaille:111.19:62.2:E:1:M', 'porte-port': '27.6 46.6 35.4 52.8 1 mathilde_boncru:31.4:51.2:S', 'antre': '35.8 48.6 44.4 53.6 1 thibaut_lagrille:40.6:52.4:S',
        'porte-eau-montagnes': '46.4 20.4 53.6 24.2 1 baudri_souche:48.6:23.4:S', 'porte-montagnes-est': '59 14 66 21.6 1 baudri_souche:60.4:20.95:S', 'porte-montagnes-ouest': '38.4 14.6 45 21.6 1 baudri_souche:43.8:20.95:S', 'phare': '10.8 57.6 15.2 63.8 1 mathilde_boncru:12.8:63.05:S', 'cote-plage': '91.6 63 99.2 69.6 1 aldric_plainval:93.2:66:S', 'quai-port': '14.9 50.2 21.5 55.8 1 mathilde_boncru:17.3:52.5:S', 'phare-sud': '27.6 75.2 35.6 83.2 1 thibaut_lagrille:32.6:79.4:S', 'riviere-guilde': '56 56 64 69 1 hugo_ferrand:61.6:57.4:S'}
PLACES = threading.Semaphore(4)
def bande(p, v, gens):
    """une bande d'une vue, avec les seules personnes qui s'y voient (quelqu'un sur un rempart est dessiné plus haut que son pied)"""
    y0, y1 = float(v[1]), float(v[3]); q = [g.split(':') for g in gens]; G = [':'.join(g) for g in q if y0-.1 < float(g[2])-(.52 if len(g) > 4 else 0) < y1+.2]
    with PLACES: q = subprocess.run([sys.executable, '-B', '-W', 'ignore', os.path.join(ICI, 'monde.py'), p, *v, *G], capture_output=True, text=True, env={**os.environ, 'OMP_NUM_THREADS': '1'}, timeout=110)
    return q.stderr[-300:] if q.returncode else ''
def rend(nom, vers=KIT):
    """une grande vue se peint en quatre bandes à la fois, recollées : le même dessin, quatre fois plus vite"""
    t = time.time(); p = os.path.join(os.path.join(KIT, '..', 'archives', 'refuses', 'kit') if vers == KIT and nom in ('taverne-chene', 'porte-guilde-nord') else vers, f'ile-{nom}.png'); x0, y0, x1, y1, e, *gens = VUES[nom].split(); a, b = float(y0), float(y1); n = 4 if b-a > 9 else 1; Y = [round((a+(b-a)*k/n)*10)/10 for k in range(n+1)]
    if n == 1: err = bande(p, [x0, y0, x1, y1, e], gens); return f'{nom} {time.time()-t:.0f} s '+err
    with tempfile.TemporaryDirectory() as d, ThreadPoolExecutor(n) as ex:
        L = [os.path.join(d, f'{k}.png') for k in range(n)]; err = ''.join(ex.map(lambda k: bande(L[k], [x0, str(Y[k]), x1, str(Y[k+1]), e], gens), range(n)))
        if not err:
            I = [Image.open(q).convert('RGB') for q in L]; o = Image.new('RGB', (I[0].width, sum(i.height for i in I))); y = 0
            for i in I: o.paste(i, (0, y)); y += i.height
            o.save(p, optimize=True)
    return f'{nom} {time.time()-t:.0f} s '+err
if __name__ == '__main__':
    v = next((a[5:] for a in sys.argv[1:] if a.startswith('vers=')), KIT); L = [a for a in sys.argv[1:] if '=' not in a] or list(VUES)
    with ThreadPoolExecutor(4) as e: print('\n'.join(e.map(lambda n: rend(n, v), L)))
