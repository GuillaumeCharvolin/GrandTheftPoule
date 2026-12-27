# Les patrons à remplir par l'utilisateur pour la scène « le château des plaines, avec des gardes devant ».
# Chaque planche existe en trois versions, exactement superposables : vide, brouillon (mes dessins dans les mêmes cases), guide (agrandi, avec les noms).
# Ses planches rendues vont dans art/patrons/rendus/ sous le même nom (1-gens.png...). La scène prend sa case si elle est remplie, sinon mon brouillon.
# Tout ce qui est hors des cases est ignoré ; les ombres au sol sont posées par le script.
# python3 scripts/dessin/patrons.py -> art/patrons/*.png et art/archives/patrons/scene.png
import os, sys; sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')]      # archivé : lit les scripts du dossier d'au-dessus
from base import RENDUS, art_
import sys; sys.dont_write_bytecode = True
import os, random
from PIL import Image, ImageDraw, ImageFont
from pieces import hx, N, coupe
import archi, batir, ville, heros8, humains, capitaines
try: import siens                       # déclinés de son garde, une fois sa planche rendue
except FileNotFoundError: siens = None
G, G2 = hx('4fb8ff'), hx('ffb000')      # les repères : cadre et sol, trait du cou

def net(im):
    """sans les ombres ni les halos : seulement les pixels pleins"""
    p = im.load()
    for y in range(im.height):
        for x in range(im.width):
            if p[x, y][3] < 255: p[x, y] = (0, 0, 0, 0)
    return im
def cale(im, ax, sol, w, h, s): c = Image.new('RGBA', (w, h)); c.paste(im, (w//2-ax, s-sol)); return net(c)
def teinte(im, m):
    m = {hx(a): hx(b) for a, b in m.items()}; p = im.load()
    for y in range(im.height):
        for x in range(im.width): p[x, y] = m.get(p[x, y], p[x, y])
    return im
VERT = {'e02010': '58a030', 'b80c04': '3a7a20', '7c0402': '235010', '480000': '143208'}
def garde(v):
    if siens and v in siens.DOS: return siens.perso(v)                         # ses trois vues, complétées de dos
    im = heros8.vue(v, casque=True); p = im.load()                             # le casque du garde, sans le plumet du capitaine
    for y in range(heros8.PIED-13-len(capitaines.BARBUTE)):
        for x in range(im.width): p[x, y] = (0, 0, 0, 0)
    return cale(im, heros8.C, heros8.PIED, 32, 40, 36)
def homme(v): return siens.perso(v, **siens.GENS['paysan']) if siens else cale(teinte(heros8.vue(v), VERT), heros8.C, heros8.PIED, 32, 40, 36)
def femme(v): return cale(humains.humain('paysanne', sens={'S': 0, 'SE': 6, 'E': 6, 'NE': 5, 'N': 4}[v], ombre=False), humains.C, humains.PIED, 32, 40, 36)

def tour(): im = Image.new('RGBA', (56, 120)); archi.tour(im, 28, 110); return net(im)
def mur():
    im = Image.new('RGBA', (240, 72)); archi.briques(im, 0, 24, 239, 64, 'clair', 2); archi.socle(im, 0, 57, 239, 64); archi.dessus(im, 0, 10, 239, 24, 4); archi.creneaux(im, 0, 239, 24); return net(im.crop((96, 0, 144, 72)))
def porte():
    im = Image.new('RGBA', (80, 96)); cx, p = 40, 86; d = ImageDraw.Draw(im); archi.briques(im, cx-32, p-56, cx+32, p, 'clair', 9); archi.socle(im, cx-32, p-7, cx+32, p); archi.dessus(im, cx-35, p-76, cx+35, p-56, 5); archi.creneaux(im, cx-35, cx+35, p-56); d = ImageDraw.Draw(im)
    d.polygon(coupe(cx-19, p-42, cx+19, p, 7, False), fill=archi.BLOC, outline=N); d.polygon(coupe(cx-15, p-38, cx+15, p, 5, False), fill=N)
    for x in range(cx-10, cx+11, 5): d.line((x, p-36, x, p-13), fill=hx('8c8c8c')); d.point((x, p-12), fill=hx('ffffff'))
    for y in (p-31, p-24, p-17): d.line((cx-14, y, cx+14, y), fill=hx('595f61'))
    return net(im)
def donjon():
    im = Image.new('RGBA', (160, 184)); cx, k = 80, 174; x0, x1 = cx-66, cx+66; archi.briques(im, x0, k-52, x1, k, 'clair', 3); archi.socle(im, x0, k-7, x1, k)
    for x in (cx-25, cx+25): archi.lumiere(im, x, k-38, 13, 16)
    archi.porte(im, cx, k, 17, 30); archi.toit(im, x0-6, k-134, x1+6, k-51, 'rouge', 'plaques'); y = k-134
    archi.briques(im, cx-30, y+10, cx+30, y+36, 'clair', 5); archi.lumiere(im, cx, y+17, 17, 14); archi.toit(im, cx-35, y-26, cx+35, y+12, 'nuit', 'plaques'); return net(im)
def cote(): im = Image.new('RGBA', (16, 160)); archi.dessus(im, 0, 0, 15, 159, 8); return im.crop((0, 56, 16, 104))
def banniere(): im = Image.new('RGBA', (20, 36)); batir.banniere(im, 10, 3, 28); return net(im)
def herbe(g):
    r = random.Random(g); im = Image.new('RGBA', (16, 16), hx('2e6a22')); d = ImageDraw.Draw(im)
    for _ in range((0, 2, 1)[g]): x, y = r.randrange(1, 12), r.randrange(1, 12); c = hx('3c822c'); d.line((x, y, x, y+2), fill=c); d.line((x+2, y+1, x+2, y+2), fill=c)
    if g == 0: d.point([(4, 5), (11, 12)], fill=hx('357626'))
    if g == 2: d.point([(8, 7), (7, 8), (9, 8), (8, 9)], fill=hx('ffce00')); d.point((8, 8), fill=hx('e89a00'))
    return im
def chemin():
    r = random.Random(3); im = Image.new('RGBA', (48, 48), hx('2e6a22')); d = ImageDraw.Draw(im); d.polygon(coupe(4, 4, 43, 43, 5), fill=hx('8a6238'), outline=hx('1a4010')); d.line((9, 5, 38, 5), fill=hx('6a4826'))
    for _ in range(16): x, y = r.randrange(9, 36), r.randrange(9, 38); d.line((x, y, x+r.randrange(1, 4), y), fill=hx(r.choice(('a47a4a', '6a4826'))))
    return im
def cour(): im = Image.new('RGBA', (144, 144)); archi.dalles(im, 0, 0, 143, 143, 'jour', 4); return im.crop((48, 48, 96, 96))
def lance(): return trait(Image.new('RGBA', (48, 16)), [t[:6]+t[1:16]+t[6:] for t in humains.OBJET['lance'][1]], 2, 5, {'V': 'e02010', 'U': '7a0000', 'p': 'a05a24', 'q': '6e3c14', 'A': 'dfe3e8', 'B': 'a4aab2', 'E': '6c727c'}, 8)
def epee(): return trait(Image.new('RGBA', (32, 16)), capitaines.EPEE, 4, 4, {}, 5)
def trait(im, d, x, y, m, main):
    p = im.load(); c = {**capitaines.P, **m}
    for g, a, b, k in ((d, x, y, c), (capitaines.MAIN, main, 6, capitaines.P)):
        for j, t in enumerate(g):
            for i, l in enumerate(t):
                if l != '.' and 0 <= a+i < im.width and b+j < im.height: p[a+i, b+j] = hx(k[l])
    return im
def rocher(): im = Image.new('RGBA', (32, 24)); ville.boule(im, 16, 12, 8, 6, (hx('3c4048'), hx('6c727c'), hx('a4aab2')), 4); return net(im)

VUES = ('S', 'SE', 'E', 'NE', 'N'); DIT = ('de face', 'face-droite', 'à droite', 'dos-droite', 'de dos')
def gens(clef, nom, f): return [(f'{clef}-{v}', f'{nom} {d}', 32, 40, 36, (lambda v=v: f(v)), v == 'S' and clef == 'garde', 22) for v, d in zip(VUES, DIT)]
# (clef, nom, largeur, hauteur, rang du sol ou None, brouillon, prioritaire, rang du cou ou None) : une liste par rangée
PLANCHES = {
 '1-gens': [gens('garde', 'garde', garde), gens('homme', 'habitant', homme), gens('femme', 'habitante', femme)],
 '2-chateau': [[('tour', 'tour', 56, 120, 110, tour, True, None), ('porte', 'porte fortifiée', 80, 96, 86, porte, True, None), ('mur', 'muraille (se répète)', 48, 72, 64, mur, True, None), ('cote', 'mur de côté (se répète)', 16, 48, None, cote, False, None), ('banniere', 'bannière', 20, 36, None, banniere, False, None)],
               [('donjon', 'donjon', 160, 184, 174, donjon, True, None)]],
 '3-sol': [[('herbe1', 'herbe', 16, 16, None, lambda: herbe(0), True, None), ('herbe2', 'herbe 2', 16, 16, None, lambda: herbe(1), False, None), ('herbe3', 'herbe à fleur', 16, 16, None, lambda: herbe(2), False, None)],
           [('chemin', 'chemin et ses bords', 48, 48, None, chemin, True, None), ('cour', 'dalles de la cour', 48, 48, None, cour, True, None)]],
 '4-decor': [[('arbre', 'arbre', 56, 72, 68, lambda: cale(*ville.arbre(17), 56, 72, 68), True, None), ('lanterne', 'lanterne', 24, 56, 52, lambda: cale(ville.lampe()[0], 22, 52, 24, 56, 52), False, None), ('buisson', 'buisson', 32, 24, 20, lambda: cale(*ville.buisson(1), 32, 24, 20), False, None), ('rocher', 'rocher', 32, 24, 20, rocher, False, None), ('caisse', 'caisse', 24, 24, 21, lambda: cale(ville.caisse()[0], 11, 23, 24, 24, 21), False, None)],
             [('lance', 'lance + sa main', 48, 16, None, lance, True, None), ('epee', 'épée + sa main', 32, 16, None, epee, False, None)]],
}
CHIFFRE = {'0': '777 7.7 7.7 7.7 777', '1': '.7. 77. .7. .7. 777', '2': '77. ..7 .7. 7.. 777', '3': '77. ..7 .7. ..7 77.', '4': '7.7 7.7 777 ..7 ..7', '5': '777 7.. 77. ..7 77.', '6': '.77 7.. 777 7.7 777', '7': '777 ..7 .7. .7. .7.', '8': '777 7.7 777 7.7 777', '9': '777 7.7 777 ..7 77.'}
E, HAUT = 12, 12       # l'espace entre les cases, la place du numéro

def cases(nom):
    """où est chaque case : (numéro, case, x, y), et la taille de la planche"""
    s, y, n, L = [], HAUT, 1, 0
    for rang in PLANCHES[nom]:
        x = E
        for c in rang: s.append((n, c, x, y)); x += c[1+1]+E; n += 1
        L = max(L, x); y += max(c[3] for c in rang)+E+14
    return s, (L, y)
def planche(nom, brouillon):
    s, taille = cases(nom); im = Image.new('RGBA', taille); d = ImageDraw.Draw(im)
    for n, (_, _, w, h, sol, f, prio, cou), x, y in s:
        d.rectangle((x-1, y-1, x+w, y+h), outline=G)
        for k, c in enumerate(str(n)):
            for j, t in enumerate(CHIFFRE[c].split()):
                for i, q in enumerate(t):
                    if q == '7': d.point((x+k*4+i, y-8+j), fill=G)
        for a in (x+w//2-1, x+w//2): d.line((a, y-4, a, y-2), fill=G); d.line((a, y+h+1, a, y+h+3), fill=G)      # l'axe
        for r, c in ((sol, G), (cou, G2)):
            if r is not None: d.line((x-5, y+r, x-2, y+r), fill=c); d.line((x+w+1, y+r, x+w+4, y+r), fill=c)
        if brouillon: im.paste(f(), (x, y))
    return im
def police(t):
    for p in ('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', '/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf', 'arial.ttf'):
        if os.path.exists(p) or p == 'arial.ttf': return ImageFont.truetype(p, t)
def guide(nom, k=5):
    s, (w, h) = cases(nom); im = Image.new('RGBA', (max(w*k, 840), h*k+70), hx('3a4a40')); im.alpha_composite(planche(nom, True).resize((w*k, h*k), 0), (0, 0)); d = ImageDraw.Draw(im); f = police(17)
    for n, (_, t, a, b, sol, _, prio, _), x, y in s:
        mots = (('★ ' if prio else '')+t).split(' '); l = ['']
        for m in mots: l = l[:-1]+[(l[-1]+' '+m).strip()] if d.textlength(l[-1]+' '+m, font=f) < (a+E-1)*k else l+[m]
        for j, q in enumerate([v for v in l if v]+[f'{a} x {b}']): d.text((x*k, (y+b+4)*k+j*18), q.replace('★', '*'), fill=hx('ffd800') if prio else 'white', font=f)
    d.text((10, h*k+8), '* = à faire en premier.   Bleu, sur les bords : le sol (les pieds) et le milieu.   Orange : le cou.', fill='white', font=f); d.text((10, h*k+34), 'Dessine dans les cases. Tout ce qui est en dehors est ignoré. Pas d\'ombre au sol : je la pose.', fill='white', font=f); return im

def lire():
    """les dessins de la scène : la case rendue si elle est remplie, sinon le brouillon ; et la liste de ce qui vient de lui"""
    s, faits = {}, []
    for nom in PLANCHES:
        p = os.path.join(RENDUS, nom+'.png'); r = Image.open(p).convert('RGBA') if os.path.exists(p) else None; c, taille = cases(nom)
        if r and r.size != taille:
            q = r.width/taille[0]; assert q == int(q) and r.height == taille[1]*q, f'{nom} : {r.size} au lieu de {taille}'; r = r.resize(taille, 0)
        for _, (clef, _, w, h, _, f, _, _), x, y in c:
            b = f(); a = r.crop((x, y, x+w, y+h)) if r else None
            if a and a.getchannel('A').getbbox(): s[clef] = a; faits += [clef] if a.tobytes() != b.tobytes() else []
            else: s[clef] = b
    return s, faits
SOLS = {c[0]: c[4] for p in PLANCHES.values() for l in p for c in l}

def scene(s):
    W, H = 416, 416; cx = W//2; im = Image.new('RGBA', (W, H)); r = random.Random(7); g, dr, fond, av = 64, W-64, 118, 328
    for y in range(0, H, 16):
        for x in range(0, W, 16): im.paste(s[r.choice(['herbe1']*9+['herbe2']*5+['herbe3'])], (x, y))
    for y in range(fond, av, 48):                                                  # la cour, coupée aux murs
        for x in range(g, dr, 48): im.paste(s['cour'].crop((0, 0, min(48, dr-x), min(48, av-y))), (x, y))
    t = s['chemin']                                                                 # le chemin : des carreaux de 16 pris dans le bloc de 3 x 3
    for y in range(av, H, 16):
        for k, x in enumerate((cx-24, cx-8, cx+8)): im.paste(t.crop((k*16, 16, k*16+16, 32)), (x, y))
    def ombre(x0, x1, y, e): o = Image.new('RGBA', im.size); ImageDraw.Draw(o).rectangle((x0, y, x1, y+e-1), fill=(0, 0, 0, 161)); im.alpha_composite(o)
    def rond(x, y, l):
        o = Image.new('RGBA', im.size); ImageDraw.Draw(o).polygon(coupe(x-l, y-3, x+l-1, y+4, 3), fill=(0, 0, 0, 161)); im.alpha_composite(o)
    def bati(c, x, y, e=5):
        i = s[c]; b = i.crop((0, max(0, SOLS[c]-3), i.width, SOLS[c]+1)).getbbox()
        if b: ombre(x-i.width//2+b[0], x-i.width//2+b[2]-1, y+1, e)
        im.alpha_composite(i, (x-i.width//2, y-SOLS[c]))
    def pose(c, x, y, l=8):
        b = s[c].crop((0, SOLS[c]-3, s[c].width, SOLS[c]+1)).getbbox(); rond(x+((b[0]+b[2])//2-s[c].width//2 if b else 0), y, l); im.alpha_composite(s[c], (x-s[c].width//2, y-SOLS[c]))
    def murs(y):
        for x in range(g, dr, 48): p = s['mur'].crop((0, 0, min(48, dr-x), 72)); im.alpha_composite(p, (x, y-SOLS['mur']))
    for x in (24, 392): pose('arbre', x, 60, 14)
    ombre(g, dr, fond+1, 4); murs(fond)
    for x in (g, dr): bati('tour', x, fond+4)
    for x in (g-8, dr-8):
        for y in range(fond+6, av-56, 48): im.alpha_composite(s['cote'].crop((0, 0, 16, min(48, av-54-y))), (x, y))
    bati('donjon', cx, fond+100, 6)
    for x in (cx-46, cx+46): im.alpha_composite(s['banniere'], (x-10, fond+54))
    def soldat(x, y): pose('garde-S', x, y); l = s['lance'].rotate(90, expand=True); im.alpha_composite(l, (x-15, y-44))
    pose('homme-E', cx-88, fond+128); pose('femme-S', cx+70, fond+130); pose('caisse', cx+104, fond+90, 9); pose('caisse', cx+112, fond+104, 9); pose('homme-S', cx, fond+132)
    ombre(g, dr, av+1, 6); murs(av)
    for x in (cx-86, cx+86): im.alpha_composite(s['banniere'], (x-10, av-38))
    for x in (g, dr): bati('tour', x, av+2)
    bati('porte', cx, av+3); pose('garde-E', cx-110, av+38); pose('garde-SE', cx+116, av+36)
    for x in (cx-52, cx+52): soldat(x, av+24)
    for x in (cx-32, cx+36): pose('lanterne', x, av+48, 5)
    for c, x, y, l in (('arbre', 26, 366, 14), ('buisson', 74, 362, 9), ('rocher', 340, 374, 9), ('arbre', 388, 380, 14), ('buisson', 110, 396, 9), ('femme-NE', cx-10, av+70, 8)): pose(c, x, y, l)
    return im

if __name__ == '__main__':
    os.makedirs(art_('rendus'), exist_ok=True)
    for n in PLANCHES:
        for suffixe, i in (('vide', planche(n, False)), ('brouillon', planche(n, True)), ('guide', guide(n))): i.save(art_(f'{n}-{suffixe}.png'))
        print(n, i.size, cases(n)[1])
    s, faits = lire(); scene(s).save(art_('scene.png')); print('cases dessinées par lui :', faits or 'aucune')
