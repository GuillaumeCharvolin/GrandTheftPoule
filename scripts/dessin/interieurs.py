"""Les plans d'intérieur des bâtiments à part des plaines (la place forte, la taverne du chêne), avant de les dessiner (R, 29/12 : « oublie pas de penser aussi à l'aspect interieur du batiment, […] faut quand même une certaine cohérence »).
Un schéma : chaque pièce est à l'endroit où on la voit de dehors. python3 interieurs.py → art/plan/interieurs-plaines.png"""
import sys; sys.dont_write_bytecode = True
import math, os
from PIL import Image, ImageDraw, ImageFont
ICI = os.path.dirname(os.path.abspath(__file__)); Z = 2; W, H = 1500, 2180
POL = next(p for p in ('/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf', '/usr/share/fonts/dejavu/DejaVuSans%s.ttf') if os.path.exists(p % '')); police = lambda t, g=0: ImageFont.truetype(POL % ('-Bold' if g else ''), t*Z)
FOND, PAPIER, ENCRE, PALE, MUR = '#1a1512', '#f3e6c4', '#2a1c10', '#8a7450', '#5a3a22'; SALLE, COUR, GARDE, OR, LIT, CELLULE, ESC, HERBE, FEU, TROU = '#dcc08c', '#d8cfb4', '#b9cfa6', '#f2c33c', '#a9c4e0', '#c9a7a0', '#ffffff', '#8fc06a', '#e8894a', '#3a2f2a'
I = Image.new('RGB', (W*Z, H*Z), FOND); D = ImageDraw.Draw(I); z = lambda *v: [q*Z for q in v]
def mot(x, y, t, c=ENCRE, s=15, g=0, a='mm'): D.multiline_text((x*Z, y*Z), t, fill=c, font=police(s, g), anchor=a, align='center' if a[0] == 'm' else 'left', spacing=3*Z)
def piece(x0, y0, x1, y1, c, t='', s=14, g=0, o=MUR, l=3): D.rectangle(z(x0, y0, x1, y1), fill=c, outline=o, width=l*Z); t and mot((x0+x1)/2, (y0+y1)/2, t, s=s, g=g)
def porte(x, y, l=26, bas=True): D.rectangle(z(x-l/2, y-3, x+l/2, y+3), fill='#c0542c')
def rond(x, y, r, t, c='#c0542c'): D.ellipse(z(x-r, y-r, x+r, y+r), fill=c); mot(x, y, t, 'white', 13, 1)
def fleche(x0, y0, x1, y1, c='#c0542c'):
    a = math.atan2(y1-y0, x1-x0); D.line(z(x0, y0, x1, y1), fill=c, width=4*Z); D.polygon(z(x1+6*math.cos(a), y1+6*math.sin(a), x1-9*math.cos(a-.6), y1-9*math.sin(a-.6), x1-9*math.cos(a+.6), y1-9*math.sin(a+.6)), fill=c)
def carte(y0, y1, titre, sous): D.rounded_rectangle(z(20, y0, W-20, y1), 14*Z, fill=PAPIER); mot(44, y0+30, titre, ENCRE, 25, 1, 'lm'); mot(44, y0+58, sous, PALE, 16, 0, 'lm')
def marches(x0, y0, x1, y1, n=6):
    piece(x0, y0, x1, y1, ESC, l=2)
    for i in range(1, n): D.line(z(x0+(x1-x0)*i/n, y0, x0+(x1-x0)*i/n, y1), fill=PALE, width=Z)
# ─── le trésor ───
carte(20, 540, 'Le grand trésor', "En bas on garde, en haut elle vit. Un seul chemin jusqu'à la poule : la grande porte, l'or, l'escalier, sa maison.")
mot(400, 112, 'EN BAS', ENCRE, 17, 1); piece(70, 200, 230, 400, GARDE, "l'armurerie\n\nles râteliers\nd'armes", g=1); piece(230, 215, 300, 260, SALLE, 'le pont', 13); piece(300, 140, 560, 450, OR, ''); mot(430, 330, "la salle de l'or\n(on le voit derrière\nles grilles)", g=1); marches(385, 150, 475, 190); mot(430, 206, "l'escalier", s=14); piece(560, 210, 720, 400, SALLE, 'la paie\n\nle comptoir\net ses coffres', g=1); porte(430, 450, 60); mot(430, 474, 'la grande porte', '#c0542c', 15, 1); porte(150, 400, 60); porte(640, 400, 60); fleche(430, 440, 430, 385); fleche(430, 275, 430, 224)
mot(150, 424, 'ouvert sur la cour', PALE, 14); mot(640, 424, 'ouvert sur la cour', PALE, 14)
mot(1080, 112, 'EN HAUT', ENCRE, 17, 1); piece(900, 140, 1260, 310, SALLE, ''); marches(1035, 150, 1125, 190); mot(1080, 206, "d'en bas", s=14); mot(980, 246, 'la maison\nde la poule', g=1, s=16); [D.ellipse(z(x-9, 222, x+9, 247), fill=OR, outline=ENCRE, width=Z) for x in (1160, 1184, 1208)]; mot(1184, 266, 'son nid', s=14); piece(900, 310, 1260, 450, HERBE, "sa cour à l'air libre\nl'herbe, le bain de\npoussière, le banc", g=1); porte(1080, 310, 50); porte(1000, 310, 22); fleche(1080, 224, 1080, 294)
mot(1080, 474, "une grande porte pour nous, une petite pour elle ; de la place, on la voit dehors", PALE, 15)
mot(44, 512, "Palier 1 : en bois, une remise à la place de la tour. Palier 2 : la pierre, la tour carrée, la galerie. Palier 3 : la pierre et le fer.", ENCRE, 15, 0, 'lm')
# ─── le dortoir ───
carte(560, 1080, 'Le dortoir des gardes', "En bas, une grande salle commune comme une taverne. Au-dessus, rien que des lits : une fenêtre = un lit.")
mot(330, 652, 'EN BAS', ENCRE, 17, 1); piece(70, 680, 590, 790, SALLE, ''); piece(70, 790, 200, 980, SALLE, 'la longue\ntable', g=1); piece(460, 790, 590, 980, SALLE, 'le feu', g=1); D.rectangle(z(73, 784, 197, 796), fill=SALLE); D.rectangle(z(463, 784, 587, 796), fill=SALLE); piece(200, 790, 460, 980, COUR, ''); mot(330, 905, 'la cour\ndeux tables dehors', g=1); mot(170, 735, 'la vaisselle', g=1); mot(490, 735, 'les tonneaux', g=1); piece(290, 690, 370, 810, ESC, "la tour :\nl'escalier", 13, 1); porte(330, 810, 40); piece(500, 940, 550, 972, FEU, l=2); porte(330, 980, 60); fleche(330, 1006, 330, 948); fleche(330, 866, 330, 826)
mot(960, 652, 'CHAQUE ÉTAGE : DIX LITS', ENCRE, 17, 1); piece(700, 680, 1220, 790, SALLE, ''); piece(700, 790, 830, 980, SALLE, ''); piece(1090, 790, 1220, 980, SALLE, ''); D.rectangle(z(703, 784, 827, 796), fill=SALLE); D.rectangle(z(1093, 784, 1217, 796), fill=SALLE); piece(920, 690, 1000, 810, ESC, "l'escalier", 13, 1); piece(830, 790, 920, 814, '#b98a54', 'la galerie', 12, l=2); piece(1000, 790, 1090, 814, '#b98a54', 'la galerie', 12, l=2)
L = [(712+k*66, 692) for k in range(3)]+[(1016+k*66, 692) for k in range(3)]+[(722, 900), (774, 900), (1112, 900), (1164, 900)]
for k, (x, y) in enumerate(L): piece(x, y, x+40, y+62, LIT, str(k+1), 15, 1, l=2); D.rectangle(z(x+4, y+(4 if k < 6 else 46), x+36, y+(16 if k < 6 else 58)), fill='white')
mot(960, 905, "la cour, en bas", PALE, 15); mot(1350, 750, 'Palier 1\n1 étage\n10 lits', s=17, g=1); mot(1350, 850, 'Palier 2\n2 étages\n20 lits', s=17, g=1); mot(1350, 950, 'Palier 3\n3 étages\n30 lits', s=17, g=1)
mot(44, 1050, "Tout en haut de la tour : le guet et sa cloche. L'escalier de la tour mène à tous les étages, puis à la plateforme.", ENCRE, 15, 0, 'lm')
# ─── le cachot ───
carte(1100, 1640, 'Le cachot', "Une fosse : on ne le construit pas plus haut, on creuse. Chaque palier, un anneau de huit cellules en dessous.")
def anneau(cx, cy, nom, entree):
    R, r = 165, 105; D.ellipse(z(cx-R, cy-R, cx+R, cy+R), fill=CELLULE, outline=MUR, width=4*Z); n = 0
    for k in range(10):
        a0, a1 = -108+36*k, -72+36*k; q = [math.radians(v) for v in (a0, a1)]
        if k in (0, 5): D.pieslice(z(cx-R+4, cy-R+4, cx+R-4, cy+R-4), a0, a1, fill=ESC if k == 0 else (COUR if entree else CELLULE))
        for v in q: D.line(z(cx+r*math.cos(v), cy+r*math.sin(v), cx+R*math.cos(v), cy+R*math.sin(v)), fill=MUR, width=3*Z)
    D.ellipse(z(cx-r, cy-r, cx+r, cy+r), fill='#e4d6b4', outline=MUR, width=3*Z); D.ellipse(z(cx-r+34, cy-r+34, cx+r-34, cy+r-34), fill=TROU if nom != 'au fond' else '#8a7a68')
    for k in range(10):
        a = math.radians(-90+36*k); x, y = cx+135*math.cos(a), cy+135*math.sin(a)
        if k not in (0, 5): n += 1; mot(x, y, str(n), s=17, g=1)
        elif k == 0: mot(x, y, 'escalier', s=12, g=1)
        elif entree: mot(x, y, 'entrée', '#c0542c', 13, 1)
        else: mot(x, y, 'mur', PALE, 13)
    mot(cx, cy, 'le vide' if nom != 'au fond' else 'le fond', 'white', 15, 1); mot(cx, cy-88, 'la galerie', PALE, 12)
for cx, t, s, e in ((370, 'AU SOL', 'palier 1 : 8 cellules', 1), (855, "UN ÉTAGE EN DESSOUS", 'palier 2 : 16', 0), (1275, 'DEUX ÉTAGES EN DESSOUS', 'palier 3 : 24', 0)): mot(cx, 1186, t, ENCRE, 17, 1); mot(cx, 1208, s, PALE, 15); anneau(cx, 1394, 'au fond' if cx > 1200 else 'x', e)
piece(300, 1553, 440, 1606, GARDE, 'le corps de garde\nle coffre des saisies', 12, 1); porte(370, 1606, 44); piece(60, 1330, 168, 1420, SALLE, 'la tour du\ngeôlier', 13, 1); piece(562, 1340, 664, 1420, SALLE, 'la grue et\nsa cage', 13, 1); D.line(z(168, 1375, 206, 1382), fill=MUR, width=6*Z); D.line(z(534, 1382, 560, 1378), fill=MUR, width=6*Z)
mot(700, 1590, "On entre par le corps de garde : impossible d'éviter les gardes. La grue descend dans sa cage\nun prisonnier assommé, ou la soupe. Au palier 1, c'est un simple treuil.", ENCRE, 15, 0, 'lm')
# ─── la taverne ───
carte(1660, 2160, 'La taverne du chêne', "Hors de la place forte, au-dessus du marché. On entre par l'arbre creux ; l'escalier tourne dans le tronc et mène aux chambres.")
def tronc(cx, cy, r, t): D.ellipse(z(cx-r, cy-r, cx+r, cy+r), fill='#a8743c', outline=MUR, width=5*Z); D.ellipse(z(cx-r+16, cy-r+16, cx+r-16, cy+r-16), fill=ESC, outline=MUR, width=2*Z); [D.line(z(cx+16*math.cos(a), cy+16*math.sin(a), cx+(r-16)*math.cos(a), cy+(r-16)*math.sin(a)), fill=PALE, width=Z) for a in (math.radians(36*k) for k in range(-7, 3))]; mot(cx, cy+r*.42, t, s=13, g=1)
mot(400, 1752, 'EN BAS', ENCRE, 17, 1); piece(70, 1780, 320, 2010, SALLE, ''); mot(172, 1896, 'la salle\nles tables, le feu', g=1); piece(110, 1786, 170, 1808, FEU, l=2); piece(256, 1810, 282, 1930, '#b98a54', 'c\no\nm\np\nt\no\ni\nr', 10, l=2); piece(480, 1800, 730, 2010, SALLE, ''); mot(600, 1896, 'la cuisine\nles tonneaux', g=1); piece(640, 1806, 700, 1830, FEU, l=2)
tronc(400, 1900, 92, "l'escalier"); porte(400, 1990, 44); fleche(400, 2030, 400, 1972); mot(400, 2044, "la porte, dans l'arbre creux", '#c0542c', 15, 1); [D.rectangle(z(x-5, 1940, x+5, 1972), fill='#c0542c') for x in (320, 480)]; fleche(346, 1956, 296, 1956); fleche(454, 1956, 504, 1956); [piece(x-50, 2036, x+50, 2062, '#b98a54', 'une table', 12, l=2) for x in (170, 640)]
mot(1040, 1752, 'EN HAUT', ENCRE, 17, 1); piece(770, 1780, 990, 2010, SALLE, '')
for k in range(3): piece(770+k*220/3, 1880, 770+(k+1)*220/3, 2010, SALLE, '', l=2); piece(788+k*220/3, 1930, 826+k*220/3, 1996, LIT, str(k+1), 15, 1, l=2); D.rectangle(z(792+k*220/3, 1980, 822+k*220/3, 1992), fill='white')
mot(880, 1830, 'le couloir', s=14); tronc(1075, 1900, 80, "l'escalier"); piece(985, 1974, 1180, 1998, '#b98a54', 'la passerelle, dehors', 12, l=2); piece(1180, 1880, 1290, 2010, SALLE, '', g=1); piece(1216, 1930, 1254, 1996, LIT, '4', 15, 1, l=2); D.rectangle(z(1220, 1980, 1250, 1992), fill='white'); mot(1235, 1904, 'la cabane', s=13, g=1); piece(1020, 1776, 1130, 1836, SALLE, ''); piece(1032, 1788, 1096, 1824, LIT, '5', 15, 1, l=2); mot(1212, 1794, "la cabane du haut\n(une échelle)", s=13, g=1)
mot(1395, 1810, 'Palier 1\nla soupente\nsous le toit', s=15, g=1); mot(1395, 1900, 'Palier 2\n3 chambres\n+ 1 cabane', s=15, g=1); mot(1395, 1990, 'Palier 3\n3 chambres\n+ 2 cabanes', s=15, g=1)
mot(44, 2116, "Une fenêtre là-haut = une chambre. Les murs de la salle, le tronc et la cuisine sont aux mêmes places que dehors.", ENCRE, 15, 0, 'lm')
if __name__ == '__main__': p = os.path.join(ICI, '..', '..', 'art', 'plan', 'interieurs-plaines.png'); I.resize((W, H), Image.LANCZOS).save(p); print(p)
