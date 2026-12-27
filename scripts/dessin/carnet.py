"""Le carnet du joueur : un vrai livre ouvert, une couverture de cuir, sept rubans en haut (les pages d'aujourd'hui, avec leur touche). Le contenu est celui de `carnet.ts` ; la carte est dessinée à l'encre à partir du vrai sol de l'île.
python3 carnet.py <dossier de l'île> <page|toutes> [sortie.png]"""
import sys; sys.dont_write_bytecode = True
import json, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from ecran import *
import vie as V
X0, Y0, X1, Y1 = 26, 30, 613, 350; MIL = (X0+X1)//2; G_, D_ = (X0+20, MIL-14), (MIL+16, X1-20); HP = Y0+18
PAGES = (('Moi', 'Tab'), ('Sac', 'I'), ('Fabriquer', 'F'), ('Carte', 'M'), ('Commandes', 'C'), ('Les gens', 'G'), ('Le savoir', 'K'))
TITRE = (110, 50, 16, 255); RUBAN = [gam(c) for c in ('4a0c14 7c1820 b02c30 dc5c54', '4a2c08 86561a bc862e e4b458', '0c3418 1a5a2c 2c8444 58b868', '0c2c4c 1a4c80 2c74b4 60a8e0', '2a1048 48207c 6c38ac 9c68d8', '4a1c08 8a3c14 c4642c ec9858', '143c3c 1c6460 2c948c 60c8bc')]
def livre(im, page):
    d = ImageDraw.Draw(im); im.alpha_composite(Image.new('RGBA', im.size, (12, 8, 14, 120))); x = X0+14
    for i, (n, t) in enumerate(PAGES):      # les rubans dépassent du livre ; celui de la page ouverte est plus haut
        ici = n == page; m = RUBAN[i]; w = largeur(n, ici)+largeur(t)+19; y = Y0-(20 if ici else 14); coins(d, x, y, x+w, Y0+8, N, 2); d.rectangle((x+1, y+2, x+w-1, Y0+8), fill=m[2]); d.line((x+2, y+1, x+w-2, y+1), fill=m[3]); d.rectangle((x+1, y+2, x+2, Y0+8), fill=m[1]); q = ecrit(im, x+7, y+5, n, CLAIR, contour=m[0] if ici else None, gras=ici)
        ecrit(im, q+4, y+5, t, m[3] if not ici else (255, 226, 150, 255)); x += w+5
    cadre(im, X0, Y0, X1, Y1, CUIR, k=5, e=1); [cadre(im, a, b, a+9, b+9, OR, k=2, ombre=False) for a in (X0-1, X1-8) for b in (Y0-1, Y1-8)]
    for s, (a, b) in enumerate(((X0+7, MIL), (MIL, X1-7))):
        for k in (3, 2, 1, 0): e = k*(-1 if s == 0 else 1); d.rectangle((a+min(0, e)*(s == 0), Y0+6+k, b+max(0, e)*(s == 1), Y1-7+k-3), fill=PAPIER[1] if k % 2 else PAPIER[2], outline=N if k == 3 else PAPIER[0])
        d.rectangle((a, Y0+6, b, Y1-10), fill=PAPIER[2], outline=PAPIER[0]); d.line((a+1, Y0+7, b-1, Y0+7), fill=PAPIER[3])
    for k, c in ((9, (226, 204, 154)), (5, (208, 182, 128)), (2, (176, 146, 96))): d.rectangle((MIL-k, Y0+7, MIL+k, Y1-11), fill=c)      # le pli
    d.line((MIL, Y0+6, MIL, Y1-10), fill=(96, 70, 42, 255)); return im
def titre(im, x, y, t): ecrit(im, x, y, t, TITRE, gras=True); w = largeur(t, True); ImageDraw.Draw(im).line((x, y+10, x+w, y+10), fill=PAPIER[1]); return y+18
def para(im, x, y, w, t, encre=ENCRE, pas=11):
    for l in coupe(t, w): ecrit(im, x, y, l, encre); y += pas
    return y
def encart(im, x, y, w, t, l):
    """ce qu'on peut faire maintenant : un titre, une phrase"""
    L = coupe(l, w-14); h = 21+11*len(L); d = ImageDraw.Draw(im); coins(d, x, y, x+w, y+h, PAPIER[0], 2); coins(d, x+1, y+1, x+w-1, y+h-1, PAPIER[3], 2); ecrit(im, x+7, y+6, t, TITRE, gras=True); [ecrit(im, x+7, y+18+11*i, q, ENCRE) for i, q in enumerate(L)]; return y+h+7
def moi(im, _):
    x, w = G_[0], G_[1]-G_[0]; y = titre(im, x, HP, 'Ton état'); portrait(im, x, y, 'enguerrand_lecorce', 'plaines', l=40, h=50)
    for j, (o, n, v, m, s) in enumerate(((COEUR, 'vie', .85, VIE, None), (CUISSE, 'faim', .3, FAIM, .35), (LUNE, 'fatigue', .5, REPOS, .25))): im.alpha_composite(o, (x+50, y+1+13*j)); ecrit(im, x+63, y+3+13*j, n, ENCRE); barre(im, x+100, y+2+13*j, v, m, 96, s)
    im.alpha_composite(OEUF_, (x+51, y+39)); ecrit(im, x+63, y+41, "124 œufs d'or", ENCRE); y = titre(im, x, y+66, 'Qui tu es')
    for a, b in (('Ta place', 'aucune : tu es journalier'), ('Ta maison', 'aucune')): q = ecrit(im, x, y, a+' : ', PALE); ecrit(im, q, y, b, ENCRE); y += 12
    q = ecrit(im, x, y, 'Recherché : ', PALE); im.alpha_composite(ETOILE, (q, y-1)); ecrit(im, q+13, y, 'au port', ENCRE); y = titre(im, x, y+22, 'Tes traits')
    for t, e in (('Matinal', 'tu te réveilles reposé plus tôt'), ('Bûcheron', "tu y es presque habile")): q = ecrit(im, x, y, t, ENCRE, gras=True); ecrit(im, q+3, y, ': '+e, ENCRE); y += 12
    barre(im, x, y+1, .72, TRAVAIL, 96); x, w = D_[0], D_[1]-D_[0]; y = titre(im, x, HP, 'Où aller ensuite')
    for t, l in (('Tu as faim', 'R : manger ce que tu portes. Sinon, achète à manger (la taverne, le marché).'), ('Livrer 5 bûches à l’atelier', "Tu en as 7 : va les livrer. Avant la fin du jour 13."), ('Prendre une place : bûcheron', "60 œufs d'or, à la louée (7 h, l'ardoise de la taverne). Une place, c'est une paie et un lit.")): y = encart(im, x, y, w, t, l)
O_ = lambda n: next(f for _, l in OB.OBJETS for k, f in l if k == n)()
def sac(im, _):
    x, w = G_[0], G_[1]-G_[0]; titre(im, x, HP, 'Ton sac'); ecrit(im, G_[1], HP, '7 cases sur 18', PALE, ou='d'); L = [('bûche', 5), ('bûche', 2), ('gerbe', 14), ('pain au mouton', 2), ('poisson', 3), ('potion', 1), ('laine', 4)]
    for i in range(18): n, k = L[i] if i < len(L) else (None, 0); case(im, x+41*(i % 6), HP+20+41*(i//6), O_({'gerbe': 'blé'}.get(n, n)) if n else None, k, i == 3, l=38)
    y = HP+158; case(im, x, y, O_('pain au mouton'), l=38, choisi=True); ecrit(im, x+48, y+4, 'Pain au mouton', TITRE, gras=True); para(im, x+48, y+17, w-50, 'Il nourrit mieux que le pain. Le mouton vient des montagnes.'); e = touche(im, x+48, y+44, 'E'); ecrit(im, x+48+e+5, y+47, 'manger', ENCRE)
    im.alpha_composite(OEUF_, (x, Y1-30)); ecrit(im, x+13, Y1-28, "124 œufs d'or", ENCRE); x, w = D_[0], D_[1]-D_[0]; y = titre(im, x, HP, "Ce que tu as sur toi")
    P_ = ROYAUME['plaines']; import protections as PR; cadre(im, x, y, x+w, y+58, BOIS_, fond=P_[1], ombre=False); d = ImageDraw.Draw(im); d.rectangle((x+4, y+44, x+w-4, y+54), fill=P_[0])
    for i, v in enumerate(('S', 'SE', 'E', 'NE', 'N')): c = PR.porte('bûcheron', 'plaines', v, 2, 2, qui='enguerrand_lecorce'); a = x+w//2+(i-2)*42-16; o = Image.new('RGBA', c.size); ImageDraw.Draw(o).ellipse((8, 33, 25, 38), fill=(0, 0, 0, 90)); im.alpha_composite(o, (a, y+13)); im.alpha_composite(c, (a, y+13))
    y += 70
    for o, t, n, l in ((OB.outil(2), 'Outil et arme', 'Outil de pierre', 'Il sert tout seul, pour récolter comme pour se battre. Encore 40 coups.'), (OB.armure(2), 'Équipement', 'Armure de laine et de lin', 'Elle amortit les coups, et se voit sur toi.'), (OB.sac(2), 'Sac', 'Coffre ferré', '18 cases.')):
        case(im, x, y, o, l=38); ecrit(im, x+48, y+2, t, PALE); ecrit(im, x+48, y+13, n, TITRE, gras=True); para(im, x+48, y+25, w-52, l); y += 56
def fabriquer(im, _):
    x, w = G_[0], G_[1]-G_[0]; titre(im, x, HP, 'Fabriquer'); L = [('farine', 1), ('pain', 1), ('pain au mouton', 1), ('brochette', 1), ('outil de bois', 1), ('outil de pierre', 1), ('sac', 0), ('armure 1', 0)]; NOM = {'armure 1': 'armure de laine'}
    for i, (n, k) in enumerate(L):
        y = HP+18+30*i
        if i == 5: coins(ImageDraw.Draw(im), x-3, y-1, x+w, y+30, (250, 214, 122, 255), 2)
        case(im, x, y, O_(n), l=30, grise=not k, choisi=i == 5); ecrit(im, x+38, y+11, NOM.get(n, n), ENCRE if k else PALE)
    x, w = D_[0], D_[1]-D_[0]; y = titre(im, x, HP, 'Outil de pierre'); d = ImageDraw.Draw(im); q = x+30
    for i, (n, k) in enumerate((('bûche', 2), ('pierre', 2))):
        case(im, q, y+4, O_(n), k, l=38); q += 38
        if i == 0: ecrit(im, q+7, y+20, '+', ENCRE, gras=True); q += 21
    ecrit(im, q+10, y+20, '→', ENCRE, gras=True); case(im, q+28, y+4, O_('outil de pierre'), l=38, choisi=True); y += 56
    for a, b, ok in (('2 bûches', 'tu en as 7', 1), ('2 pierres', 'tu en as 2', 1)): e = ecrit(im, x, y, a, ENCRE, gras=True); ecrit(im, e+5, y, b, (60, 110, 40, 255) if ok else (160, 40, 30, 255)); y += 12
    y = para(im, x, y+6, w, "Tout le monde peut tout faire, lentement : c'est le métier de l'outilleur. À un établi, tu irais deux fois plus vite.")+8; barre(im, x, y, .45, TRAVAIL, 150); e = touche(im, x, y+18, 'E'); ecrit(im, x+e+5, y+21, 'fabriquer (bouger arrête)', ENCRE)
def carte(im, dossier):
    """l'île à l'encre : la mer hachurée au bord, une couleur légère par royaume, de petits dessins pour les bois, les monts et les maisons"""
    I = json.load(open(os.path.join(dossier, 'ile.json'))); n = I['n']+200; G = __import__('ile').agrandit(np.fromfile(os.path.join(dossier, 'sol.bin'), np.uint8).reshape(I['n'], I['n']), I, ((100, 100), (100, 100))); I['x0'] -= 5; I['y0'] -= 5; d = ImageDraw.Draw(im)
    w, h = X1-X0-40, Y1-Y0-40; ax, ay = 14, 1.6; k = h/(84-ay); w = min(w, round(k*(111-ax))); ox, oy = MIL-w//2, Y0+15; yy, xx = np.mgrid[0:h, 0:w]; ux, uy = ax+(xx+.5)/k, ay+(yy+.5)/k; q = G[((uy-I['y0'])/I['tuile']).astype(int).clip(0, n-1), ((ux-I['x0'])/I['tuile']).astype(int).clip(0, n-1)]
    terre = ~np.isin(q, (0, 10, 11, 17, 18)); mer = q == 0; T = np.zeros((h, w, 3)); T[:] = PAPIER[3][:3]
    for s, c in (((2, 3, 9, 14, 21), (226, 226, 172)), ((5, 6), (190, 208, 136)), ((7,), (140, 160, 100)), ((8,), (178, 184, 140)), ((4, 27), (218, 206, 184)), ((16,), (240, 212, 118))): T[np.isin(q, s)] = c
    eau = ~terre; T[eau] = (168, 200, 208); M_ = mer.copy()
    for _i in range(3):
        v = np.zeros_like(M_); v[1:] |= ~M_[:-1]; v[:-1] |= ~M_[1:]; v[:, 1:] |= ~M_[:, :-1]; v[:, :-1] |= ~M_[:, 1:]; M_ &= ~v
        if _i == 2: T[M_] = (148, 184, 198)
    b = np.zeros_like(eau); b[1:] |= terre[:-1]; b[:-1] |= terre[1:]; b[:, 1:] |= terre[:, :-1]; b[:, :-1] |= terre[:, 1:]; T[eau & b] = (74, 54, 40)
    ch = np.isin(q, (13, 28, 15)); T[ch & ((xx+yy) % 4 < 3)] = (150, 104, 60); T[np.isin(q, (22, 23))] = (84, 66, 56); T[np.isin(q, (17, 18))] = (150, 104, 60)
    im.paste(Image.fromarray(T.astype(np.uint8)), (ox, oy)); d.rectangle((ox-2, oy-2, ox+w+1, oy+h+1), outline=(74, 54, 40, 255)); d.rectangle((ox-4, oy-4, ox+w+3, oy+h+3), outline=PAPIER[0]); P = lambda x, y: (round(ox+(x-ax)*k), round(oy+(y-ay)*k))
    for x, y in ((a, b) for b in range(8, h-6, 13) for a in range(6+(b//13 % 2)*11, w-8, 23)):
        if mer[y-4:y+5, x-5:x+8].all(): d.line([(ox+x, oy+y), (ox+x+1, oy+y-1), (ox+x+2, oy+y), (ox+x+3, oy+y-1), (ox+x+4, oy+y)], fill=(108, 150, 172, 255))
    E = (74, 54, 40, 255); GL = [(p['y'], 'mont', p['x']) for p in I['pics'][::3]]+[(a['y'], ('arbre', 'arbre', 'noir')[a['sorte']], a['x']) for a in I['arbres'][::9]]; pris = [P(b['x'], b['y']) for b in I['batiments']]
    for y, g, x in sorted(GL):
        a, b = P(x, y)
        if not (ox+4 < a < ox+w-5 and oy+8 < b < oy+h-3) or any(abs(a-u) < 9 and abs(b-v) < 9 for u, v in pris): continue
        if g == 'mont': d.polygon([(a-4, b), (a, b-7), (a+4, b)], fill=(196, 184, 168, 255)); d.polygon([(a-4, b), (a, b-7), (a-1, b)], fill=(150, 136, 126, 255)); d.line([(a-4, b), (a, b-7), (a+4, b)], fill=E); pris.append((a, b-3))
        else: c = (94, 134, 62, 255) if g == 'arbre' else (56, 86, 52, 255); d.rectangle((a-1, b-5, a+1, b-1), fill=c); d.rectangle((a-2, b-4, a+2, b-2), fill=c); d.point((a+1, b-5), fill=(146, 184, 92, 255) if g == 'arbre' else (90, 122, 76, 255)); d.line((a, b-1, a, b), fill=E)
    for b in sorted(I['batiments'], key=lambda b: b['y']):
        x, y = P(b['x'], b['y']); g = b['type'] in ('chateau', 'palais', 'trone'); P_ = ROYAUME[b['carte'] if b['carte'] in ROYAUME else 'hors']
        if g: d.rectangle((x-6, y-6, x+6, y+3), fill=E); d.rectangle((x-5, y-5, x+5, y+2), fill=P_[2]); [d.rectangle((x+u-1, y-9, x+u+1, y-6), fill=P_[2], outline=E) for u in (-5, 0, 5)]; d.rectangle((x-1, y, x+1, y+2), fill=E)
        else: r = 3 if b['type'] not in ('maison', 'cabane') and 'aison' not in b['nom'] else 2; d.polygon([(x-r-1, y-1), (x, y-r-2), (x+r+1, y-1), (x+r+1, y+r), (x-r-1, y+r)], fill=E); d.rectangle((x-r, y, x+r, y+r-1), fill=(244, 232, 200, 255)); d.polygon([(x-r+1, y-1), (x, y-r), (x+r-1, y-1)], fill=P_[3])
    for t, x, y, r in (('Montagnes', 50, 6.6, 'montagnes'), ('Plaines', 97, 49, 'plaines'), ('Port', 27.5, 52.2, 'port'), ('La guilde', 63.6, 45.5, 'hors')): x, y = P(x, y); ecrit(im, x, y, t, ROYAUME[r][0], contour=PAPIER[4], gras=True, ou='c')
    x, y = P(88.6, 60.6); d.ellipse((x-5, y-5, x+5, y+5), outline=N); d.ellipse((x-4, y-4, x+4, y+4), outline=(255, 250, 230, 255)); d.rectangle((x-2, y-2, x+2, y+2), fill=N); d.rectangle((x-1, y-1, x+1, y+1), fill=(216, 40, 40, 255)); ecrit(im, x, y+8, 'toi', (150, 20, 20, 255), contour=PAPIER[4], gras=True, ou='c')
    x, y = P(84.24, 43.9); ecrit(im, x, y-17, '!', (190, 90, 0, 255), contour=PAPIER[4], gras=True, ou='c')
    x, y = ox+24, oy+h-24; [d.polygon(p, fill=c, outline=E) for p, c in (([(x, y-15), (x-4, y), (x, y)], (190, 60, 44, 255)), ([(x, y-15), (x+4, y), (x, y)], (246, 232, 196, 255)), ([(x, y+15), (x-4, y), (x, y)], (246, 232, 196, 255)), ([(x, y+15), (x+4, y), (x, y)], (190, 60, 44, 255)), ([(x-15, y), (x, y-4), (x, y)], (190, 60, 44, 255)), ([(x-15, y), (x, y+4), (x, y)], (246, 232, 196, 255)), ([(x+15, y), (x, y-4), (x, y)], (246, 232, 196, 255)), ([(x+15, y), (x, y+4), (x, y)], (190, 60, 44, 255)))]; ecrit(im, x+1, y-24, 'N', E, gras=True, ou='c')
    x = X0+18; y = titre(im, x, HP, 'La carte'); L = ((lambda a, b: (d.ellipse((a-3, b-3, a+3, b+3), fill=N), d.rectangle((a-1, b-1, a+1, b+1), fill=(216, 40, 40, 255))), 'toi'), (lambda a, b: ecrit(im, a, b-3, '!', (190, 90, 0, 255), gras=True, ou='c'), 'à livrer'), (lambda a, b: im.alpha_composite(ETOILE, (a-5, b-4)), 'recherché'))
    for f, t in L: f(x+5, y+4); ecrit(im, x+16, y+1, t, ENCRE); y += 15
    for r in ('plaines', 'port', 'montagnes'): coins(d, x, y, x+10, y+8, E, 1); coins(d, x+1, y+1, x+9, y+7, ROYAUME[r][2], 1); ecrit(im, x+16, y+1, r, ENCRE); y += 15
    im.alpha_composite(ETOILE, tuple(np.array(P(27.5, 52.2))+(18, -2))); x = ox+w+12; y = titre(im, x, HP, 'Le moulin'); y = para(im, x, y, X1-20-x, "Tu dois y livrer 5 gerbes. On y vend de la farine et du pain, de 6 h à 18 h.")
    y += 8; e = 0
    for t, m in (('Z', 'grossir'), ('S', 'réduire')): e = touche(im, x, y, t); ecrit(im, x+e+4, y+3, m, PALE); y += 17
def petite(dossier, h):
    """la vraie île en tout petit, une couleur par royaume : pour la carte au mur de la halle et celle des tables"""
    I = json.load(open(os.path.join(dossier, 'ile.json'))); n = I['n']+200; G = __import__('ile').agrandit(np.fromfile(os.path.join(dossier, 'sol.bin'), np.uint8).reshape(I['n'], I['n']), I, ((100, 100), (100, 100))); I['x0'] -= 5; I['y0'] -= 5; ax, ay, k = 14, 1.6, h/81; w = round(k*95); yy, xx = np.mgrid[0:h, 0:w]; ux, uy = ax+(xx+.5)/k, ay+(yy+.5)/k; q = np.zeros((h, w), int); terre = np.zeros((h, w)); m = 3
    for a in range(m):
        for b in range(m): g = G[((uy+((a+.5)/m-.5)/k-I['y0'])/I['tuile']).astype(int).clip(0, n-1), ((ux+((b+.5)/m-.5)/k-I['x0'])/I['tuile']).astype(int).clip(0, n-1)]; q = np.maximum(q, np.where(np.isin(g, (5, 6, 7, 4, 27)), 1, 0)); terre += ~np.isin(g, (0, 10, 18))
    ile = terre > m*m/2; C = {'port': (28, 60), 'plaines': (95, 60), 'montagnes': (50, 13)}; r = np.argmin([np.hypot(ux-x, uy-y) for x, y in C.values()], 0); P = [gam(c) for c in ('4c3c9c 6a58c4 8a7ae0', '2c7a2c 48a040 70c45c', '9c3428 c0503c e07860')]; im = Image.new('RGBA', (w, h)); im.info['k'] = k
    for j in range(h):
        for i in range(w):
            a = ile[max(0, j-1):j+2, i].any() or ile[j, max(0, i-1):i+2].any(); f = (r[max(0, j-1):j+1, max(0, i-1):i+1] != r[j, i]).any()
            if ile[j, i]: im.putpixel((i, j), gam('f0e0b4')[0] if f else P[r[j, i]][0 if q[j, i] else 1])
            elif a: im.putpixel((i, j), gam('5a4024')[0])
    x, y = round((63.4-ax)*k), round((54-ay)*k)
    if h > 20: [im.putpixel((x+u, y+v), gam('fff4d8')[0]) for u in (-1, 0, 1, 2) for v in (-1, 0, 1, 2)]; [im.putpixel((x+u, y+v), gam('c02818')[0]) for u in (0, 1) for v in (0, 1)]
    else: im.putpixel((x, y), gam('fff4d8')[0])
    return im
def tete(id_):
    c = V.corps(V.Q(id_), 'S').crop((4, 0, 28, 25)); a = np.array(c); a[21:] = 0; return Image.fromarray(a)
def gens(im, _):
    """ceux qu'on a rencontrés : on reconnaît leur visage ; un trait d'une couleur par lien"""
    L = {'mathilde_boncru': (210, 95, 'Mathilde', 'tavernière'), 'jeannot_verseau': (252, 140, 'Jeannot', ''), 'enguerrand_lecorce': (150, 150, 'Enguerrand', 'bûcheron'), 'aldric_plainval': (90, 80, 'Aldric', 'roi des plaines'), 'aymeric_hautepierre': (75, 165, 'Aymeric', 'capitaine'), 'odon_farinier': (120, 236, 'Odon', 'meunier'), 'aude_petrin': (206, 246, 'Aude', ''), 'bonaventure_relais': (380, 210, 'Bonaventure', "tient le comptoir"), 'morgane_brisevague': (420, 90, 'Morgane', 'reine du port'), 'bleuenn_gosier': (520, 118, 'Bleuenn', 'tavernière'), 'jopic_ecaille': (470, 180, 'Jopic', 'pêcheur'), 'fanch_bigorneau': (560, 200, 'Fanch', ''), 'ursule_carpe': (450, 272, 'Ursule', 'chef de bande'), 'rosalie_ablette': (540, 280, 'Rosalie', '')}
    AMI, ENNEMI, FAM = (70, 140, 60, 255), (190, 50, 40, 255), (200, 140, 30, 255); d = ImageDraw.Draw(im)
    for a, b, c in (('enguerrand_lecorce', 'mathilde_boncru', AMI), ('mathilde_boncru', 'jeannot_verseau', FAM), ('enguerrand_lecorce', 'aymeric_hautepierre', ENNEMI), ('odon_farinier', 'aude_petrin', FAM), ('enguerrand_lecorce', 'odon_farinier', AMI), ('aldric_plainval', 'aymeric_hautepierre', AMI), ('bleuenn_gosier', 'jopic_ecaille', AMI), ('jopic_ecaille', 'fanch_bigorneau', FAM), ('morgane_brisevague', 'bleuenn_gosier', AMI), ('ursule_carpe', 'rosalie_ablette', AMI), ('ursule_carpe', 'jopic_ecaille', ENNEMI)): p, q = L[a][:2], L[b][:2]; [d.line((p[0]+u, p[1]+v, q[0]+u, q[1]+v), fill=c) for u, v in ((0, 0), (0, 1))]
    for i, (x, y, n, r) in L.items():
        ou = V.TA.metier(i)[1]; P = ROYAUME[ou if ou in ROYAUME else 'hors']; ch = i == 'mathilde_boncru'; coins(d, x-14, y-14, x+13, y+13, N, 4); coins(d, x-13, y-13, x+12, y+12, DORE if ch else P[2], 4); coins(d, x-11, y-11, x+10, y+10, N, 3); coins(d, x-10, y-10, x+9, y+9, P[1], 3); c = tete(i); b = c.getbbox(); im.alpha_composite(c.crop(b), (x-(b[2]-b[0])//2, y-(b[3]-b[1])//2)); ecrit(im, x, y+17, 'toi' if i == 'enguerrand_lecorce' else n, ENCRE, contour=PAPIER[2], gras=ch, ou='c'); r and i != 'enguerrand_lecorce' and ecrit(im, x, y+27, r, PALE, contour=PAPIER[2], ou='c')
    x, y = G_[0], Y1-30
    for t, c in (('ami', AMI), ('ennemi', ENNEMI), ('famille', FAM)): d.rectangle((x, y+3, x+11, y+4), fill=c); x = ecrit(im, x+15, y, t, ENCRE)+12
def commandes(im, _):
    x, w = G_[0], G_[1]-G_[0]; y = titre(im, x, HP, 'En cours')
    for o, n, a, b, p in (('bûche', '5 bûches', "l'atelier des plaines", 'tu en as 7 : va les livrer', "15 œufs d'or · avant la fin du jour 13"), ('poisson', '10 poissons', 'la taverne du port', "il t'en manque 7", "30 œufs d'or · avant la fin du jour 14")): case(im, x, y, O_(o), l=38); ecrit(im, x+48, y+1, n, TITRE, gras=True); ecrit(im, x+48, y+13, 'pour '+a, ENCRE); ecrit(im, x+48, y+24, p, PALE); ecrit(im, x+48, y+35, b, (60, 110, 40, 255) if 'livrer' in b else (160, 40, 30, 255)); y += 58
    para(im, x, Y1-44, w, "Une commande se prend sur l'ardoise de la taverne, le matin, à la louée.", PALE); x = D_[0]; y = titre(im, x, HP, 'Terminées')
    for j, o, t in ((11, 'blé', '20 gerbes de blé, au moulin'), (9, 'pierre', '5 pierres, à la caserne'), (8, 'bûche', "5 bûches, à l'atelier"), (6, 'laine', '4 laines, au tissage')): case(im, x, y, O_(o), l=30, grise=True); ecrit(im, x+38, y+4, t, ENCRE); ecrit(im, x+38, y+16, f'jour {j}', PALE); y += 36
def savoir(im, _):
    x, w = G_[0], G_[1]-G_[0]; y = titre(im, x, HP, 'Les lieux que tu connais')
    for t, l in (('La taverne des plaines', 'tu y es allé'), ('Le bois des plaines', 'lu sur un panneau : on y coupe du bois'), ('La guilde', "Bonaventure t'en a parlé"), ('Le lac', 'on y pêche ; une bande y rôde')): ecrit(im, x, y, t, ENCRE, gras=True); ecrit(im, x+8, y+11, l, PALE); y += 27
    x, w = D_[0], D_[1]-D_[0]; y = titre(im, x, HP, 'Ce que tu as appris')
    for t, l in (("L'impôt", "Tous les sept jours, à 18 h, les gardes passent aux portes. L'or est porté au trésor : c'est lui qui paie les gardes."), ('La louée', "De 7 h à 8 h, à la taverne : les commandes, et les places libres."), ('Le métier de bûcheron', "On coupe l'arbre qui montre son bois nu. Une bûche se vend à l'atelier et au tissage.")): y = encart(im, x, y, w, t, l)
FAIRE = dict(zip([p[0] for p in PAGES], (moi, sac, fabriquer, carte, commandes, gens, savoir)))
def page(nom, dossier, fond=None): im = (fond or Image.new('RGBA', (LARGE, HAUT), (84, 128, 72, 255))).copy(); livre(im, nom); FAIRE[nom](im, dossier); return im
if __name__ == '__main__':
    v = sys.argv[1:]
    if v[1] == 'petites': [petite(v[0], h).save(os.path.join(A.D, f'petite-carte-{h}.png')) for h in (46, 11)]; sys.exit()
    if v[1] == 'toutes':
        for n, _ in PAGES: sauve(page(n, v[0], Image.open(v[2]).convert('RGBA').resize((LARGE, HAUT), 0) if len(v) > 2 else None), f"ecran-carnet-{n.lower().replace(' ', '-')}.png")
    else: im = page(v[1], v[0]); im.convert('RGB').resize((im.width*3, im.height*3), 0).save(v[2])
