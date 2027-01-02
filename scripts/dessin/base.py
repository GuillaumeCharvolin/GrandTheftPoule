"""Les outils de toutes les pièces : couleurs, contour, lumière, collage, contrôle des traits. Une pièce est un tableau (hauteur, largeur, 4) : on fait la forme, puis la lumière, puis `cerne` pose le trait noir, `ferme` bouche ses trous, `affine` enlève les traits doublés."""
import sys; sys.dont_write_bytecode = True
import os, fnmatch
import numpy as np
from PIL import Image, ImageDraw, ImageFont
ICI = os.path.dirname(os.path.abspath(__file__)); ART = os.path.join(ICI, '..', '..', 'art')
hx = lambda t: [np.array([int(c[i:i+2], 16) for i in (0, 2, 4)]) for c in t.split()]
RENDUS = os.path.join(ART, 'patrons', 'rendus')      # les dessins de l'utilisateur : les lire, ne jamais y écrire
DONNEES = os.path.join(ICI, '..', '..', 'docs', 'donnees')
# chaque image a son dossier, d'après son nom : une nouvelle image se range toute seule
RANGEMENT = (
    # refusés ou remplacés (2/1/2027) : redessinés, ils retournent aux archives, pas chez les graphistes
    ('archives/refuses/batiments', 'facades-camps.png facades-de-cote.png facades-lieux.png facades-plaines.png poule-d-or-propositions.png tente.png parcelles.png facades-montagnes.png facades-port.png'),
    ('archives/refuses/gens', 'armures.png equipement.png'),
    ('archives/refuses/gestes', 'assomme.gif gestes-1.gif gestes-2.gif gestes-3.gif loup.gif loup.png monstre.gif part.gif adoubement.gif barque.gif echanges.gif embuscade.gif entrer.gif mariage.gif monter.gif poule-rendue.gif raid.gif veillee.gif voleur.gif'),
    ('archives/refuses/ecrans', 'titre.gif'),
    ('archives/refuses/nature', 'carriere.png decor-dehors.png'),
    ('archives/refuses/ile', 'ile-camp-foret.png ile-camp-lac.png ile-comptoir.png ile-entiere.png ile-montagnes.png ile-moulins.png ile-plaines.png ile-port.png paysage-* ile-vit-carriere.gif ile-vit-champs.gif ile-vit-herbes.gif ile-vit-lac.gif ile-vit-montagnes.gif ile-vit-moutons.gif ile-vit-nuit-montagnes.gif ile-vit-nuit.gif ile-vit-plaines.gif ile-vit-port.gif'),
    ('archives/choix', 'tetes-choix* tenues-*-ceinture.png tenues-1-terre.png tenues-2-matiere.png tenues-3-boutiques* tenues-3-herboriste* tenues-4-cour.png outils-choix* lambda.png lambda-grille.png lambda-rendus.png essai-rendus.html essai-variantes.html armures-choix.png armures-variantes.png'),
    ('archives/patrons', '[1-4]-*-vide.png [1-4]-*-brouillon.png [1-4]-*-guide.png scene.png declinaisons.png garde-a-modifier.png garde.png armure.png habillage.png revue-v04.html'),
    ('gens', 'lambda-final.png tetes* tenues-* bandes* combattants* equipement* sacs-* armures.png essai-garde.html essai-marche.html peinture-tempe.png scene-gardes.html revue-tetes.html'),
    ('nature', 'arbres-* rochers* carriere.png sols.png decor-dehors.png'),
    ('batiments', 'facades-* outilleur* meunier* tisserand* tavernier* taverne-* herboriste* maison* caserne* auberge.gif chateau.gif donjon.gif palais.gif guilde.png repaire-* tente.png meubles.png parcelles.png chantier.gif'),
    ('ile', 'ile-* paysage-* petite-carte-*'),
    ('ecrans', 'ecran-* titre.gif jeu.gif objets.png outil.png lettres.png'),
    ('gestes', '*.gif *.png'))      # tout le reste : ce que les gens et les bêtes font
def art_(nom):
    d = next(d for d, m in RANGEMENT if any(fnmatch.fnmatchcase(nom, k) for k in m.split())); f = os.path.join(ART, d, nom); os.makedirs(os.path.dirname(f), exist_ok=True); return f
lire = lambda f: np.array(Image.open(os.path.join(ART, f)).convert('RGB')).astype(int)
def nuance(a, m, k):
    """un cran d'ombre (vers le violet) ou de jour (vers le crème) : k = -2, -1, 1"""
    f = {-3: (.42, .4, .5), -2: (.6, .57, .68), -1: (.8, .78, .85), 1: (1.13, 1.12, 1.06), 2: (1.24, 1.22, 1.12)}[k]; a[m] = np.clip(a[m]*np.array(f), 0, 255).astype(int)
def cerne(a):
    """un seul trait noir autour de la forme, jamais dedans, jamais double"""
    p = np.pad(a[..., 3] > 0, 1); z = (p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]) & ~p[1:-1, 1:-1]; a[z] = (0, 0, 0, 255); return a
def ferme(a):
    """bouche les trous du contour : une couleur ne touche jamais le vide sans un trait noir (c'est ce que controle.sans_trait cherche). Laisser un pixel vide tout autour de la pièce, sinon le trait n'a pas la place"""
    c = np.pad((a[..., 3] > 0) & (a[..., :3].sum(-1) > 0), 1); z = (c[:-2, 1:-1] | c[2:, 1:-1] | c[1:-1, :-2] | c[1:-1, 2:]) & (a[..., 3] == 0); a[z] = (0, 0, 0, 255); return a
def colle(o, a, x, y):
    h, w = a.shape[:2]; X0, Y0, X1, Y1 = max(0, x), max(0, y), min(o.shape[1], x+w), min(o.shape[0], y+h)
    if X1 > X0 and Y1 > Y0: s = a[Y0-y:Y1-y, X0-x:X1-x]; m = s[..., 3] > 0; o[Y0:Y1, X0:X1][m] = s[m]
def plein(rgb): return np.dstack([rgb, np.full(rgb.shape[:2], 255)])
def doubles(a):
    """le contrôle : où un trait noir est-il épais de deux pixels ? (des carrés de quatre pixels noirs)"""
    a = np.array(a); n = (a[..., :3].astype(int).sum(-1) == 0) & (a[..., 3] > 0); q = n[:-1, :-1] & n[1:, :-1] & n[:-1, 1:] & n[1:, 1:]; return [(int(x), int(y)) for y, x in zip(*np.nonzero(q))]
def affine(a, d=None):
    """plus jamais de trait noir double : le pixel de trop, celui de l'intérieur, prend le ton sombre de la matière (`d`, ou le plus sombre des tons voisins)"""
    for x, y in doubles(a):
        u, v = max(((x, y+1), (x, y), (x+1, y+1), (x+1, y)), key=lambda q: (a[max(0, q[1]-1):q[1]+2, max(0, q[0]-1):q[0]+2, 3] > 0).sum())
        if a[v, u, :3].sum() == 0:
            q = a[max(0, v-2):v+3, max(0, u-2):u+3].reshape(-1, 4); q = q[(q[:, 3] > 0) & (q[:, :3].sum(-1) > 0), :3] if d is None else [d]
            if len(q): a[v, u, :3] = q[0] if d is not None else q[q.astype(int).sum(-1).argmin()]
    return a
def ecrit(o, x, y, t, taille=13):
    d = ImageDraw.Draw(o); f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', taille); l = d.textlength(t, font=f); d.rectangle((x, y, x+l+12, y+taille+7), fill=(20, 18, 24)); d.text((x+6, y+2), t, font=f, fill=(246, 238, 214))
def ombre(I, pts, f=.62):      # pts : une forme, ou plusieurs (une seule ombre, même là où elles se recouvrent)
    """l'ombre au sol : un seul ton, un bord net"""
    m = Image.new('L', I.size); [ImageDraw.Draw(m).polygon([tuple(map(round, p)) for p in q], fill=255) for q in (pts if isinstance(pts[0], list) else [pts])]; I.paste(Image.eval(I.convert('RGB'), lambda v: int(v*f)).convert('RGBA'), (0, 0), m)
