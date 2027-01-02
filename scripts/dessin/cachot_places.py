"""Les six esquisses du cachot des montagnes, posées sur la vraie ville : python3 cachot_places.py <ville.png> <dossier des pièces> <sortie> [lettres]. ville.png : `monde.py ville.png 40.5 3 63.5 23.5 1`"""
import sys; sys.dont_write_bytecode = True
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import sols as SO
V = Image.open(sys.argv[1]).convert('RGBA'); D, O = sys.argv[2:4]; K = 2.3
P = {'a': (1120, 430), 'b': (1120, 590), 'c': (185, 470), 'd': (1160, 560), 'e': (185, 440), 'f': (1335, 940), 'g': (1130, 440), 'h': (185, 490), 'i': (1128, 818), 'j': (1145, 615), '1': (1143, 640), '2': (1142, 640), '3': (1150, 640), '4': (1142, 648), '5': (1160, 606), '6': (1160, 606)}      # le pied, sur la ville réduite à 1600 de large
def eau(im, pts):
    m = Image.new('L', im.size); ImageDraw.Draw(m).polygon(pts, fill=255); m = np.array(m) > 0; t = np.asarray(SO.matiere('eau'))[..., :3].astype(np.uint8); Y, X = np.nonzero(m); a = np.array(im); b = m.copy()
    for d in range(1, 5): b |= np.roll(m, d, 0) | np.roll(m, -d, 0) | np.roll(m, d, 1) | np.roll(m, -d, 1)
    a[b & ~m, :3] = (96, 58, 34); a[Y, X, :3] = t[Y % t.shape[0], X % t.shape[1]]; return Image.fromarray(a)
def rond(x, y, rx, ry): return [(x+rx*np.cos(t)*(1+.05*np.sin(3*t)), y+ry*np.sin(t)*(1+.06*np.sin(2*t+1))) for t in np.linspace(0, 6.28, 90)]
W = []
for k in (sys.argv[4] if len(sys.argv) > 4 else 'abcdef'):
    x, y = P[k]
    q = Image.open(f'{D}/p{"t" if k in "123456" else ""}{k}.png'); px, py = map(int, q.text['pied'].split(',')); q = q.convert('RGBA'); x, y = round(x*K), round(y*K); im = V.copy()
    if k in '123456':      # la maison Martelot, à déplacer : de l'herbe à sa place
        m = Image.new('L', (290, 250)); ImageDraw.Draw(m).rounded_rectangle((16, 16, 274, 234), 60, fill=255); h_ = im.crop((2460, 1620, 2750, 1870)); im.paste(h_, (2535, 1240), m)
    if k == 'b': im = eau(im, rond(x-5, y-60, 262, 170))
    if k == 'h': im = eau(im, rond(x, y-110, 340, 170))
    if k == 'c': im = eau(im, rond(x, y-60, 330, 130))
    X, Y = x-px, y-py; c = q.crop((max(0, -X), max(0, -Y), q.width, q.height)); im.alpha_composite(c, (max(0, X), max(0, Y)))
    if k in '123456':
        import monde as M; [M.pose_(im, x+a, y+b, M.Q('hugo_ferrand'), 'S') for a, b in ((-60, 70), (70, 84), (10, 120))]
    w, h = 1900, 1500; u = min(max(0, x-(w//2 if x < 1500 else 1150)), V.width-w); v = min(max(0, y-(1180 if k in '56' else 1000)), V.height-h); im.crop((u, v, u+w, v+h)).resize((w//2, h//2), Image.BOX).convert('RGB').save(f'{O}/cachot-place-{k}.png')
M = V.resize((1600, round(V.height*1600/V.width)), Image.BOX).crop((0, 0, 1600, 1080)); Z = Image.new('RGBA', M.size); d = ImageDraw.Draw(Z); f = ImageFont.load_default(44)
for nums, (x0, y0, x1, y1) in (('8', (12, 180, 385, 490)), ('7', (935, 150, 1350, 430)), ('10', (1035, 440, 1290, 625)), ('9', (1020, 635, 1236, 850))):      # la carte des emplacements
    d.rounded_rectangle((x0, y0, x1, y1), 18, fill=(255, 220, 60, 70), outline=(0, 0, 0, 255), width=10); d.rounded_rectangle((x0+3, y0+3, x1-3, y1-3), 15, outline=(255, 214, 40, 255), width=4)
    w = d.textlength(nums, font=f); cx, cy = (x0+x1)/2, (y0+y1)/2; d.rounded_rectangle((cx-w/2-16, cy-32, cx+w/2+16, cy+32), 12, fill=(0, 0, 0, 255)); d.text((cx, cy), nums, font=f, fill=(255, 226, 90, 255), anchor='mm')
M.alpha_composite(Z); M.convert('RGB').save(f'{O}/cachot-carte-2.png')
