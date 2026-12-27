"""La loupe : regarder un dessin comme l'utilisateur le regarde, de tout près, avant de le montrer.
python3 loupe.py image.png sortie.png 432,380 862,663 … [cote=70] [zoom=8] : un carré autour de chaque point, agrandi, avec sa croix. Sans point : l'image découpée en carreaux (cote=160 zoom=4), pour tout passer en revue, coin par coin."""
import sys; sys.dont_write_bytecode = True
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image
from base import ecrit
def loupe(im, P, cote=70, zoom=8, large=4):
    im = im.convert('RGBA'); f = Image.new('RGBA', im.size, (200, 60, 200, 255)); f.alpha_composite(im); c = cote*zoom; o = Image.new('RGBA', (min(large, len(P))*(c+8), -(-len(P)//large)*(c+8)), (20, 18, 24, 255))      # le vide se voit en rose
    for k, (x, y) in enumerate(P):
        a, b = max(0, min(im.width-cote, x-cote//2)), max(0, min(im.height-cote, y-cote//2)); q = f.crop((a, b, a+cote, b+cote)).resize((c, c), 0); X, Y = k % large*(c+8), k//large*(c+8); o.paste(q, (X, Y)); ecrit(o, X+4, Y+4, f'{x},{y}', 14)
    return o
if __name__ == '__main__':
    v = sys.argv[1:]; k = dict(a.split('=') for a in v if '=' in a); P = [tuple(map(int, a.split(','))) for a in v[2:] if ',' in a]; im = Image.open(v[0])
    cote, zoom = int(k.get('cote', 70 if P else 160)), int(k.get('zoom', 8 if P else 4)); P = P or [(x+cote//2, y+cote//2) for y in range(0, im.height, cote) for x in range(0, im.width, cote)]
    for n in range(0, len(P), 12): f = v[1] if len(P) <= 12 else v[1].replace('.png', f'-{n//12+1}.png'); loupe(im, P[n:n+12], cote, zoom).convert('RGB').save(f); print(f)
