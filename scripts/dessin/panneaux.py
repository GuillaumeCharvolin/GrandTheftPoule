"""Les autres panneaux du jeu (`src/game/panneaux.ts`), dans les pièces de `ecran.py` : parler, le coffre (à soi, à un autre), l'ardoise de la taverne, dormir, la pause. Les mots sont ceux du jeu.
python3 panneaux.py <dossier de l'île> [noms]"""
import sys; sys.dont_write_bytecode = True
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import art_
import numpy as np
from ecran import *
import meubles as MB
TITRE = (110, 50, 16, 255); CHOISI = (250, 214, 122, 255); O_ = lambda n: next(f for _, l in OB.OBJETS for k, f in l if k == n)()
def aide(im, x, y, L, encre=CLAIR, contour=None):
    """les touches, en une ligne centrée en x"""
    w = sum(max(9, largeur(t, True)+6)+4+largeur(m)+10 for t, m in L)-10; q = x-w//2
    for t, m in L: e = touche(im, q, y-3, t); q = ecrit(im, q+e+3, y, m, encre, contour=contour)+10
def voile(im, f=120): im.alpha_composite(Image.new('RGBA', im.size, (12, 8, 14, f)))
def rangee(im, x, y, w, t, choisi=False, raison=None):
    """une ligne qu'on choisit ; ce qui est impossible est pâle, avec sa raison dessous ; rend le y suivant"""
    h = 26 if raison else 16; d = ImageDraw.Draw(im)
    if choisi: coins(d, x, y, x+w, y+h, (196, 150, 74, 255), 2); coins(d, x+1, y+1, x+w-1, y+h-1, CHOISI, 2); d.polygon([(x+5, y+4), (x+5, y+12), (x+9, y+8)], fill=SOMBRE)
    ecrit(im, x+14, y+5, t, PALE if raison else ENCRE)
    if raison: ecrit(im, x+14, y+15, raison, (176, 92, 60, 255))
    return y+h+1
# ─── parler ───
def parler(im):
    x, y, w, h = 60, 200, 520, 150; feuille(im, x, y, x+w, y+h); portrait(im, x+9, y+10, QUI_, 'plaines', l=48, h=56); X = x+68; ecrit(im, X, y+10, NOM_, TITRE, gras=True); ecrit(im, X, y+22, 'Au moulin : elle moud le grain.', ENCRE)
    q = ecrit(im, X, y+36, 'Traits : ', PALE); ecrit(im, q, y+36, 'généreuse, bavarde', ENCRE); im.alpha_composite(COEUR, (X-1, y+46)); ecrit(im, X+13, y+48, "Elle t'aime bien (tu lui as livré du blé).", ENCRE)
    yy = y+74; d = ImageDraw.Draw(im); d.line((x+10, yy-5, x+w//2+22, yy-5), fill=PAPIER[1])
    for l in ('« Odon Farinier ? C’est quelqu’un de très cher. »', '« Il paraît que la garde du port cherche du monde. »'):
        for r in coupe(l, 262): ecrit(im, x+10, yy, r, ENCRE); yy += 11
        yy += 3
    X = x+w//2+34; d.line((X-6, y+9, X-6, y+h-22), fill=PAPIER[1]); q = y+9; W = x+w-9-X
    q = rangee(im, X, q, W, 'Commercer (le moulin)', True)
    for t, r in (("Acheter ce qu'elle porte", None), ('Donner quelque chose', None), ('Demander à manger', "tu n'as pas assez faim"), ('Demander en mariage', "elle ne t'apprécie pas assez")): q = rangee(im, X, q, W, t, False, r)
    aide(im, x+w//2, y+h-12, (('E', 'choisir'), ('Échap', 'partir'), ('Tab', 'le carnet')), ENCRE)
QUI_, NOM_ = 'marguerite_blutoir', 'Marguerite Blutoir, meunière des plaines'
# ─── le coffre ───
def coffre(im, a_moi=True):
    """à gauche ton sac, à droite ce qu'il y a dedans ; le coffre d'un autre a un bord rouge et le dit"""
    x, y, w, h = 104, 46, 432, 262; B_ = BOIS_ if a_moi else gam('4a0c14 6c1820 902c28 c0584c f49c84'); cadre(im, x-6, y-20, x+w+6, y+h+6, B_, k=4); bandeau(im, 'Ton coffre' if a_moi else 'Le coffre des Lecorce', 'plaines' if a_moi else 'hors', y=y-29)
    M_ = w//2; feuille(im, x, y, x+M_-3, y+h-32, ombre=False); feuille(im, x+M_+3, y, x+w, y+h-32, ombre=False)
    SAC = [('bûche', 5), ('bûche', 2), ('blé', 14), ('pain au mouton', 2), ('poisson', 3), None, None, None, None, None, None, None]; DED = [('farine', 6), ('pain', 9), ('minerai de fer', 2), ('potion', 1)]+[None]*8 if a_moi else [('pain', 3), ('laine', 5), ('outil de pierre', 1)]+[None]*9
    for s, (t, L, or_) in enumerate((('Ton sac', SAC, 122), ('Dedans', DED, 340 if a_moi else 86))):
        X = x+9+s*(M_+3); ecrit(im, X, y+8, t, TITRE, gras=True)
        for i, o in enumerate(L): case(im, X+50*(i % 4), y+22+46*(i//4), O_(o[0]) if o else None, o[1] if o else 0, choisi=(s, i) == (1, 1), l=44)
        Y = y+166; d = ImageDraw.Draw(im); coins(d, X, Y, X+194, Y+20, PAPIER[1], 2); coins(d, X+1, Y+1, X+193, Y+19, PAPIER[3], 2); im.alpha_composite(OEUF_, (X+7, Y+5)); ecrit(im, X+20, Y+7, f"{or_} œufs d'or", ENCRE); ecrit(im, X+188, Y+7, 'poser 10' if not s else 'prendre 10', PALE, ou='d')
        if s: ecrit(im, X, Y+30, 'pain' if a_moi else 'laine : la prendre est un vol', TITRE if a_moi else (168, 36, 28, 255), gras=True); ecrit(im, X, Y+42, 'Il nourrit un peu.' if a_moi else 'Si on te voit, on le saura.', ENCRE)
        else: ecrit(im, X, Y+30, '5 cases sur 12', PALE)
    aide(im, x+w//2, y+h-13, (('E', 'un'), ('Maj + E', 'tout'), ('Échap', 'fermer')))
# ─── l'ardoise ───
def cle():
    """une clé de maison : l'anneau percé, la tige, deux dents ; la lumière d'en haut à droite"""
    m = Image.new('L', (32, 32)); d = ImageDraw.Draw(m); d.ellipse((3, 17, 13, 27), fill=1); d.ellipse((6, 20, 10, 24), fill=0)
    for k in range(17): d.rectangle((11+k, 18-k, 12+k, 20-k), fill=1)
    for k in (9, 14): d.line((12+k, 20-k, 15+k, 23-k), fill=1, width=2)
    m = np.asarray(m) > 0; r = lambda dx, dy: np.roll(np.roll(m, dx, 1), dy, 0); o = np.zeros((32, 32, 4), np.uint8); o[(r(1, 0) | r(-1, 0) | r(0, 1) | r(0, -1)) & ~m] = N; o[m] = OR[2]; o[m & ~r(0, -1)] = OR[1]; o[m & (~r(0, 1) | ~r(-1, 0)) & r(0, -1)] = OR[4]; return Image.fromarray(o).crop((1, 0, 31, 30))
CRAIE = (232, 234, 226, 255); CRAIE_ = (150, 164, 164, 255); JAUNE = (246, 214, 124, 255); VERT = (164, 220, 150, 255); CORAIL = (240, 150, 116, 255)
def craie(im, x0, y0, x1, y1, c, g=0):
    """un trait de craie : il saute, il n'est pas tout à fait droit"""
    r = np.random.default_rng(x0*7+y0*13+g); n = max(abs(x1-x0), abs(y1-y0)); px = im.load()
    for i in range(n+1):
        x, y = round(x0+(x1-x0)*i/max(1, n)), round(y0+(y1-y0)*i/max(1, n))
        if r.random() > .1: px[x, y] = c
        if r.random() > .72: px[(x, y+1) if x0 != x1 else (x+1, y)] = tuple(v//2+30 for v in c[:3])+(255,)
def ardoise(im):
    x0, y0, x1, y1 = 44, 22, 596, 338; T = MB.ARDOISE; d = ImageDraw.Draw(im); o = Image.new('RGBA', im.size); coins(ImageDraw.Draw(o), x0+3, y0+4, x1+3, y1+5, (0, 0, 0, 110), 3); im.alpha_composite(o); C = [tuple(c) for c in CHENE]
    d.rectangle((x0, y0, x1, y1), fill=N)
    for (a, b, c, e), h in (((x0+1, y0+1, x1-1, y0+8), 1), ((x0+1, y1-8, x1-1, y1-1), 1), ((x0+1, y0+10, x0+8, y1-10), 0), ((x1-8, y0+10, x1-1, y1-10), 0)):      # quatre planches de chêne, chevillées
        d.rectangle((a, b, c, e), fill=C[2]); d.line((a, b, c, b), fill=C[4]); d.line((c, b, c, e), fill=C[3]); d.line((a, e, c, e), fill=C[1]); d.line((a, b, a, e), fill=C[1])
        for q in range(3): d.line((a+20+q*170, b+3+q % 2, a+90+q*170, b+3+q % 2), fill=C[1]) if h else d.line((a+3, b+20+q*92, a+3, b+70+q*92), fill=C[1])
    for a in (x0+4, x1-5):
        for b in (y0+4, y1-5): d.rectangle((a-1, b-1, a+1, b+1), fill=C[0])
    d.line((x0+1, y0+9, x1-1, y0+9), fill=N); d.line((x0+1, y1-9, x1-1, y1-9), fill=N); d.rectangle((x0+9, y0+10, x1-9, y1-10), fill=T[1], outline=N); r = np.random.default_rng(4); px = im.load()
    for _ in range(26):      # la craie mal effacée : de larges coups d'éponge, à peine plus clairs
        X, Y, l = int(r.integers(x0+20, x1-120)), int(r.integers(y0+20, y1-20)), int(r.integers(30, 100)); c = tuple(int(v+(w-v)*.3) for v, w in zip(T[1][:3], T[2][:3]))+(255,)
        for i in range(l): a, b = X+i, Y+round(i*.12); [px.__setitem__((a, b+k), c) for k in range(4) if b+k < y1-10 and (i > k*2 and i < l-k*2)]
    d.line((x0+10, y0+11, x1-10, y0+11), fill=T[0]); d.line((x0+10, y0+11, x0+10, y1-11), fill=T[0]); ecrit(im, (x0+x1)//2, y0+20, "L'ardoise de la taverne", CRAIE, gras=True, ou='c'); craie(im, 250, y0+31, 390, y0+31, CRAIE_); ecrit(im, x1-18, y0+20, 'jour 12, 9 h', CRAIE_, ou='d'); im.alpha_composite(OEUF_, (x0+18, y0+18)); ecrit(im, x0+30, y0+20, '122', CRAIE)
    M_ = (x0+x1)//2; craie(im, M_, y0+44, M_, y1-46, CRAIE_)
    def carte(x, y, w, o, t, gain, faut, non=None, etat_=None):
        c = JAUNE if etat_ == 'choisi' else CRAIE_
        for a in ((x, y, x+w, y), (x, y+45, x+w, y+45), (x, y, x, y+45), (x+w, y, x+w, y+45)): craie(im, *a, c)
        if etat_ == 'choisi': [craie(im, *a, c, 3) for a in ((x+2, y+2, x+w-2, y+2), (x+2, y+43, x+w-2, y+43), (x+2, y+2, x+2, y+43), (x+w-2, y+2, x+w-2, y+43))]
        im.alpha_composite(o, (x+22-o.width//2, y+23-o.height//2)); ecrit(im, x+44, y+7, t, CRAIE if not non else CRAIE_, gras=True); im.alpha_composite(OEUF_, (x+43, y+17)) if gain[0].isdigit() else None; ecrit(im, x+(54 if gain[0].isdigit() else 44), y+19, gain, VERT if not non else CRAIE_); ecrit(im, x+44, y+31, non or faut, CORAIL if non else CRAIE_)
        if etat_ == 'prise': ecrit(im, x+w-7, y+7, 'prise', JAUNE, ou='d'); L = largeur('prise'); [craie(im, x+w-11-L, y+q, x+w-4, y+q, JAUNE, q) for q in (4, 16)]
    xg, xd, w = x0+18, M_+8, M_-x0-26; ecrit(im, xg, y0+44, 'Les commandes', JAUNE, gras=True); ecrit(im, xd, y0+44, 'Les annonces', JAUNE, gras=True)
    for i, a in enumerate(((O_('bûche'), "12 bûches pour l'atelier", '42 à la livraison', "un outil ; avant le jour 14", None, 'choisi'), (O_('blé'), '20 gerbes pour le moulin', '30 à la livraison', 'avant le jour 13', None, 'prise'), (O_('minerai de fer'), "6 minerais pour l'atelier", '54 à la livraison', '', 'il te faut un outil de pierre'), (O_('poisson'), '8 poissons pour la taverne', '36 à la livraison', 'avant le jour 15'))): carte(xg, y0+57+49*i, w, *a)
    for i, a in enumerate(((OB.outil(2), 'Une place : bûcheron', 'payé à ce que tu coupes', 'à la louée, de 7 h à 8 h'), (OB.armure(2), 'Une place : garde', '14 par jour', '', "il faut 3 hauts faits"), (O_('bûche'), 'Le chantier du moulin', "2 l'heure, payés sur place", 'il manque 18 pierres'), (cle(), 'Une maison à vendre', '180, près de la rivière', '', "tu n'as pas assez d'or"))): carte(xd, y0+57+49*i, w, *a)
    ecrit(im, xg, y1-38, 'Pas de place : tu es journalier.', CRAIE_); q = ecrit(im, xg, y1-26, 'À livrer : ', CRAIE_); ecrit(im, q, y1-26, '20 gerbes au moulin', CRAIE)
    aide(im, xd+w//2, y1-28, (('E', 'prendre'), ('L', 'un lit (6)'), ('Échap', 'sortir')), CRAIE)
# ─── dormir, attendre, la pause ───
NUIT_ = gam('0c1230 182450 283c78 5470b4 a8c4f0')
def dormir(im):
    """combien d'heures ; la barre dit le repos d'avant, celui qu'on gagne, et ce que ce lit ne donnera jamais"""
    x, y, w, h = 170, 104, 300, 142; cadre(im, x, y, x+w, y+h, BOIS_, fond=NUIT_[1], k=4); d = ImageDraw.Draw(im); r = np.random.default_rng(9)
    for _ in range(26): a, b = int(r.integers(x+10, x+w-10)), int(r.integers(y+8, y+58)); d.point((a, b), fill=NUIT_[3] if r.random() < .7 else NUIT_[4])
    bandeau(im, 'Dormir dans ton lit', y=y-10); im.alpha_composite(LUNE2, (x+20, y+20)); ecrit(im, x+w//2, y+26, '8 heures', CLAIR, gras=True, ou='c', contour=NUIT_[0]); ecrit(im, x+w//2, y+42, 'réveil : 6 h', NUIT_[4], ou='c', contour=NUIT_[0])
    for s in (-1, 1): X = x+w//2+s*52; coins(d, X-9, y+22, X+9, y+38, N, 2); coins(d, X-8, y+23, X+8, y+37, BOIS_[3], 2); d.line((X-6, y+23, X+6, y+23), fill=BOIS_[4]); d.polygon([(X+s*3, y+30), (X-s*3, y+25), (X-s*3, y+35)], fill=CLAIR)
    X, Y, l = x+20, y+76, w-40; ecrit(im, X, Y-14, 'Repos', CLAIR); ecrit(im, X+l, Y-14, '32 % → 90 %', CLAIR, ou='d'); coins(d, X-2, Y-2, X+l+2, Y+10, N, 2); d.rectangle((X, Y, X+l, Y+8), fill=NUIT_[0])
    a, b = round(l*.32), round(l*.9); d.rectangle((X, Y, X+a, Y+8), fill=REPOS[2]); d.line((X, Y, X+a, Y), fill=REPOS[4]); d.line((X, Y+8, X+a, Y+8), fill=REPOS[1]); d.rectangle((X+a+1, Y, X+b, Y+8), fill=TRAVAIL[2]); d.line((X+a+1, Y, X+b, Y), fill=TRAVAIL[4]); d.line((X+a+1, Y+8, X+b, Y+8), fill=TRAVAIL[1])
    [d.point((q, Y+k), fill=(120, 60, 48, 255)) for q in range(X+b+2, X+l+1) for k in range(9) if (q+k) % 4 == 0]; d.line((X+b+1, Y-3, X+b+1, Y+11), fill=DORE); ecrit(im, X, Y+17, 'Ce lit ne repose pas plus que 90 %.', NUIT_[4]); aide(im, x+w//2, y+h-19, (('←', ''), ('→', 'les heures'), ('E', 'dormir'), ('Échap', 'annuler')))
def pause(im):
    x, y, w, h = 220, 92, 200, 150; cadre(im, x, y, x+w, y+h, BOIS_, k=4); bandeau(im, 'Pause', y=y-10); d = ImageDraw.Draw(im)
    for i, t in enumerate(('Reprendre', 'Recommencer la journée', 'Réglages', "Retour à l'écran-titre")):
        Y = y+22+i*25; c = i == 0; coins(d, x+14, Y, x+w-14, Y+20, N, 2); coins(d, x+15, Y+1, x+w-15, Y+19, BOIS_[3 if c else 1], 2); d.line((x+17, Y+1, x+w-17, Y+1), fill=BOIS_[4 if c else 2]); ecrit(im, x+w//2, Y+7, t, DORE if c else CLAIR, contour=N, ou='c')
    ecrit(im, x+w//2, y+h-20, 'ta partie : graine 4182', (196, 164, 120, 255), ou='c')
def salle(nom, t, dx=0, dy=0):
    im = Image.new('RGBA', (LARGE, HAUT), (10, 7, 12, 255)); g = Image.open(art_(nom)); g.seek(min(t, getattr(g, 'n_frames', 1)-1)); q = g.convert('RGBA'); q = q.resize((q.width//2, q.height//2), 0); im.alpha_composite(q, (max(0, (LARGE-q.width)//2+dx), max(0, (HAUT-q.height)//2+dy))) if q.width <= LARGE and q.height <= HAUT else im.paste(q.crop(((q.width-LARGE)//2, (q.height-HAUT)//2, (q.width+LARGE)//2, (q.height+HAUT)//2)), (0, 0)); return im
def lieu_(dossier):
    """devant le moulin : à qui on parle, et le joueur, tournés l'un vers l'autre"""
    import ile as IL, vie as V
    cx, cy = 84.9, 45.1; a, b = LARGE/IL.U/2, HAUT/IL.U/2; L, P, c = IL.Ile(dossier).coin(cx-a, cy-b, cx+a, cy+b, brut=True); im = L.rend().convert('RGBA'); x, y = c[0]+300, c[1]+186; V.pose_(im, x, y, V.Q('jehanne_labeche'), 'E'); V.pose_(im, x+36, y-1, V.Q(QUI_), 'O'); return im.crop(c).resize((LARGE, HAUT), 0)
def tous(dossier, noms=()):
    F = Image.open(os.path.join(dossier, 'fond.png')).convert('RGBA'); ok = lambda n: not noms or n in noms
    for n, f, b, v in (('parler', parler, lieu_(dossier), 0), ('coffre', coffre, F, 130), ('coffre-autre', lambda i: coffre(i, False), F, 130), ('ardoise', ardoise, None, 120), ('dormir', dormir, F, 0), ('pause', pause, F, 130)):
        if not ok(n): continue
        im = (b or salle('tavernier-de-cote.gif', 60)).copy()
        if n == 'dormir': import nuit as NU; im = NU.nuit(im, []).convert('RGBA')
        voile(im, v); f(im); sauve(im, f'ecran-{n}.png')
if __name__ == '__main__': tous(sys.argv[1], sys.argv[2:])
