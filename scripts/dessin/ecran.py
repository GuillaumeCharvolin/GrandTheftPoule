"""Ce qui s'affiche par-dessus le jeu, dans les mêmes pixels que lui (l'écran fait 640 × 360 pixels d'art, agrandis 3 fois en 1920 × 1080) : du bois pour ce qui reste à l'écran, du papier pour ce qu'on lit, l'écriture de `lettres.py`, les icônes de `objets.py`.
Tout est ce que le jeu montre déjà (`HudScene.ts`, `carnet.ts`, `panneaux.ts`) : rien n'est inventé. Une barre plutôt qu'une phrase (décidé après la V2).
python3 ecran.py jeu|serrure|choix|boutique|carnet <dossier de l'île>"""
import sys; sys.dont_write_bytecode = True
import functools, math, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import art_
from PIL import Image, ImageDraw
import arbres as A, meubles as M, objets as OB
from arbres import N, gam
from lettres import ecrit, largeur, coupe
from volumes import CHENE, FONCE, PIERRE, FER, OR, CUIR, ROUGE
LARGE, HAUT = 640, 360
ENCRE = (58, 34, 20, 255); PALE = (138, 106, 70, 255); CLAIR = (252, 240, 208, 255); SOMBRE = (34, 20, 14, 255); DORE = (248, 208, 96, 255)
PAPIER = gam('8a6a40 c8a870 ecd8a8 f6e8c4 fffae8'); BOIS_ = gam('24140c 3c2414 5a3820 7a5030 a4744a')
ROYAUME = {'plaines': gam('0c3418 1a5a2c 2c8444 58b868 f0c040'), 'port': gam('2a1048 48207c 6c38ac 9c68d8 40d8e8'), 'montagnes': gam('4a0c14 7c1820 b02c30 dc5c54 4878d8'), 'hors': gam('24180e 40301c 604a2c 8c7048 d8b878')}
# ─── les pièces ───
def coins(d, x0, y0, x1, y1, c, k=2): d.polygon([(x0+k, y0), (x1-k, y0), (x1, y0+k), (x1, y1-k), (x1-k, y1), (x0+k, y1), (x0, y1-k), (x0, y0+k)], fill=c)
def cadre(im, x0, y0, x1, y1, m=BOIS_, fond=None, k=2, e=2, ombre=True):
    """un cadre aux coins coupés : un trait noir, une moulure de e pixels (claire en haut et à droite, sombre en bas), un trait noir, le fond"""
    d = ImageDraw.Draw(im)
    if ombre: o = Image.new('RGBA', im.size); coins(ImageDraw.Draw(o), x0+1, y0+2, x1+1, y1+2, (0, 0, 0, 90), k); im.alpha_composite(o)
    coins(d, x0, y0, x1, y1, N, k); coins(d, x0+1, y0+1, x1-1, y1-1, m[2], k); d.line((x0+1+k, y0+1, x1-1-k, y0+1), fill=m[4]); d.line((x1-1, y0+1+k, x1-1, y1-1-k), fill=m[3]); d.line((x0+1+k, y1-1, x1-1-k, y1-1), fill=m[1]); d.line((x0+1, y0+1+k, x0+1, y1-1-k), fill=m[1])
    if fond is not None: coins(d, x0+1+e, y0+1+e, x1-1-e, y1-1-e, N, max(1, k-1)); coins(d, x0+2+e, y0+2+e, x1-2-e, y1-2-e, fond, max(1, k-1))
def feuille(im, x0, y0, x1, y1, ombre=True, k=3):
    """du papier : un trait noir, un bord plus sombre en bas et à gauche, un filet clair en haut"""
    d = ImageDraw.Draw(im)
    if ombre: o = Image.new('RGBA', im.size); coins(ImageDraw.Draw(o), x0+2, y0+3, x1+2, y1+3, (0, 0, 0, 90), k); im.alpha_composite(o)
    coins(d, x0, y0, x1, y1, N, k); coins(d, x0+1, y0+1, x1-1, y1-1, PAPIER[1], k); coins(d, x0+3, y0+1, x1-1, y1-3, PAPIER[2], k); d.line((x0+3+k, y0+2, x1-2-k, y0+2), fill=PAPIER[4])
def motif(t, **c):
    """un petit dessin en lettres : k le noir, les autres selon c"""
    R = t.split('/'); im = Image.new('RGBA', (max(map(len, R)), len(R))); [im.putpixel((i, j), N if q == 'k' else tuple(c[q])) for j, r in enumerate(R) for i, q in enumerate(r) if q not in '. ']; return im
def tons(p, lettres='abcde'): return dict(zip(lettres, p))
COEUR = motif('.kkk.kkk./kccdkcdek/kbccccdek/kbccccddk/kabccccdk/.kabcccк./..kabck../...kak.../....k....'.replace('к', 'k'), **tons(gam('5c0c18 981c24 d83438 f46858 ffc8b0')))
CUISSE = motif('.....kkkk./...kkcddek/..kbccddek/..kbcccddk/..kabbcckk/..kaabbk../.kkkakk.../kwwkk...../kwvk....../.kk.......', w=(252, 246, 232), v=(200, 184, 160), **tons(OB.CUIT))
LUNE = motif('...kkkk../.kkcddk../.kccdkk../kccdk..../kbcdk..../kbccdk.kk/.kbccdddk/.kkbbcck./...kkkk..', **tons(gam('4058a0 7c94d8 b4c8f8 ecf4ff ffffff')))
OEUF_ = motif('...kk.../..kdek../.kcddek./.kcdddk./kbccdddk/kbcccddk/kabccccк/.kabbck./..kkkk..'.replace('к', 'k'), **tons(M.POULE_))
ETOILE = motif('....k..../...kek.../kkkdekkkk/kccdddddk/.kbcccck./.kbccbck./kbbkkkbbk/.kk...kk.', **tons(gam('7a4a08 b87c10 f0b828 ffe060 fffbc8')))
CREUSE = motif('....k..../...kbk.../kkkbbkkkk/kbbbbbbbk/.kbbbbbk./.kbbbbbk./kbbkkkbbk/.kk...kk.', b=(70, 52, 40, 255))
OEIL = motif('...kkkkk.../.kkwwwwwkk./kwwwbbbwwwk/kwwbbkebwwk/kwwbbkkbwwk/.kkwbbbwkk./...kkkkk...', w=(255, 250, 236), b=(212, 64, 44), e=(255, 255, 255))
BULLE_ = motif('.kkkkkkk./kwwwwwwwk/kwkwkwkwk/kwwwwwwwk/.kkwkkkk./..kwk..../..kk.....', w=(255, 252, 240))
COLERE = motif('.....kkk/....kdk./...kdk../..kddkkk/.kccddk./kkkkck../..kck.../.kbk..../.kk.....', **tons(gam('5c0c18 981c24 d83438 f46858 ffc8b0')))
SOLEIL = motif('...kkkkk.../..kccdddk../.kccddddek./kbccdddeedk/kbccddddddk/kbcccdddddk/kbbcccdddck/kbbbcccccck/.kbbbccck./..kbbbbbk../...kkkkk...', **tons(gam('c85c10 f09020 ffc840 ffe880 fffbd8')))
LUNE2 = motif('...kkkk../.kkcddk../.kccdkk../kccdk..../kbcdk..../kbccdk.kk/.kbccdddk/.kkbbcck./...kkkk..', **tons(gam('5870b0 90a8d8 c4d4f4 f0f6ff ffffff')))
def touche(im, x, y, t, m=None):
    """une touche du clavier ; rend sa largeur"""
    w = max(9, largeur(t, True)+6); d = ImageDraw.Draw(im); h = 2 if any(c in 'ÉÈÊÀÔÎ' for c in t) else 0      # une majuscule accentuée : la touche est plus haute, l'accent est dessus
    coins(d, x, y-h, x+w, y+12, N, 1); coins(d, x+1, y+1-h, x+w-1, y+11, PAPIER[0], 1); coins(d, x+1, y+1-h, x+w-1, y+9, PAPIER[4], 1); ecrit(im, x+w/2+1, y+2, t, SOMBRE, gras=True, ou='c'); return w+1
def barre(im, x, y, v, m, l=52, seuil=None):
    """une jauge : trois tons, le vide sombre ; seuil : le petit trait sous lequel on est mal"""
    d = ImageDraw.Draw(im); coins(d, x, y, x+l+3, y+7, N, 1); d.rectangle((x+1, y+1, x+l+2, y+6), fill=(52, 34, 26, 255)); d.line((x+1, y+1, x+l+2, y+1), fill=(34, 20, 16, 255)); n = round(l*max(0, min(1, v)))
    if n: d.rectangle((x+1, y+1, x+n, y+6), fill=m[2]); d.line((x+1, y+1, x+n, y+1), fill=m[4]); d.line((x+1, y+2, x+n, y+2), fill=m[3]); d.line((x+1, y+6, x+n, y+6), fill=m[1])
    if seuil: q = x+1+round(l*seuil); d.line((q, y+1, q, y+2), fill=N); d.line((q, y+5, q, y+6), fill=N)
VIE, FAIM, REPOS, TRAVAIL = gam('5c0c18 981c24 d83438 f46858 ffa890'), gam('6a3408 a85c14 e8942c fcbc58 ffe0a0'), gam('1c2c70 3450a8 5c80e0 90b0fc c8dcff'), gam('28501c 4a8428 84c044 b0e068 dcfca4')
def cadran(im, x, y, h):
    """le ciel par la fenêtre : le soleil y passe de 6 h à 18 h, la lune de 18 h à 6 h"""
    nuit = h >= 20.5 or h < 5.5; soir = not nuit and (h >= 18 or h < 7); C = gam('0c1438 182458 283a80') if nuit else gam('7c3c78 d86c5c f8b468') if soir else gam('3c80cc 64a8e8 a0d4f8'); cadre(im, x, y, x+53, y+37, fond=C[0], k=5); L = Image.new('RGBA', (46, 30)); d = ImageDraw.Draw(L); d.rectangle((0, 0, 46, 11), fill=C[0]); d.rectangle((0, 12, 46, 20), fill=C[1]); d.rectangle((0, 21, 46, 30), fill=C[2])
    if nuit: [L.putpixel(p, (236, 240, 255, 255)) for p in ((6, 5), (15, 9), (23, 4), (33, 8), (40, 4), (29, 13), (10, 14))]
    jour = 6 <= h < 18; k = ((h-6) % 12)/12; a = math.pi*(1-k); cx, cy = 23+17*math.cos(a), 24-17*math.sin(a); o = SOLEIL if jour else LUNE2; L.alpha_composite(o, (max(0, round(cx)-5), max(0, round(cy)-4)))
    m = gam('0c2414 143a1e' if nuit else '3c4420 5c6428' if soir else '246030 3c8c3c'); d.polygon([(0, 26), (9, 23), (18, 25), (28, 22), (38, 25), (46, 23), (46, 30), (0, 30)], fill=m[1]); d.polygon([(0, 28), (12, 27), (24, 28), (36, 26), (46, 28), (46, 30), (0, 30)], fill=m[0])      # les collines
    q = Image.new('L', L.size); coins(ImageDraw.Draw(q), 0, 0, 45, 29, 255, 4); im.paste(L, (x+4, y+4), Image.composite(L.getchannel('A'), Image.new('L', L.size), q))
def etat(im, h, jour, vie=1., faim=.7, repos=.6, bourse=0, etoiles=0, pays='plaines', bat=False):
    """en haut à gauche : l'heure, le corps, la bourse ; dessous, si on est recherché ici"""
    cadre(im, 6, 6, 172, 60, BOIS_, k=3); d = ImageDraw.Draw(im); cadran(im, 10, 10, h); t = f'{int(h)} h {round(h % 1*60):02d}'; ecrit(im, 37, 50, t, DORE, ou='c', gras=False)
    for j, (o, v, m, s) in enumerate(((COEUR, vie, VIE, None), (CUISSE, faim, FAIM, .35), (LUNE, repos, REPOS, .25))): im.alpha_composite(o, (70, 11+12*j)); (bat and j == 1) or barre(im, 83, 12+12*j, v, m, 80, s)
    im.alpha_composite(OEUF_, (71, 47)); ecrit(im, 84, 49, f'{bourse:,}'.replace(',', ' '), CLAIR); ecrit(im, 166, 49, f'jour {jour}', (200, 168, 120, 255), ou='d')
    if etoiles:
        P = ROYAUME[pays]; cadre(im, 6, 65, 6+17+11*3, 81, P, k=3); [im.alpha_composite(ETOILE if i < etoiles else CREUSE, (12+13*i, 69)) for i in range(3)]
def bandeau(im, t, pays='plaines', x=LARGE//2, y=8):
    """le nom du lieu où l'on arrive : une bande de tissu aux couleurs du royaume"""
    P = ROYAUME[pays]; w = largeur(t, True)//2+14; d = ImageDraw.Draw(im)
    for s in (-1, 1): a = x+s*w; d.polygon([(a-s*8, y+5), (a+s*13, y+5), (a+s*7, y+13), (a+s*13, y+21), (a-s*8, y+21)], fill=P[0], outline=N)
    d.rectangle((x-w, y, x+w, y+17), fill=P[2], outline=N); d.line((x-w+1, y+1, x+w-1, y+1), fill=P[3]); [d.line((x-w+1, q, x+w-1, q), fill=P[4]) for q in (y+3, y+14)]; d.line((x-w+1, y+16, x+w-1, y+16), fill=P[1]); ecrit(im, x, y+6, t, CLAIR, contour=P[0], gras=True, ou='c')
def case(im, x, y, o=None, n=0, choisi=False, l=30, grise=False):
    """une case du sac ; choisie : son bord est doré"""
    d = ImageDraw.Draw(im); coins(d, x, y, x+l-1, y+l-1, N, 2); coins(d, x+1, y+1, x+l-2, y+l-2, (248, 208, 96, 255) if choisi else BOIS_[3], 2); coins(d, x+2+choisi, y+2+choisi, x+l-3-choisi, y+l-3-choisi, N, 1); coins(d, x+3, y+3, x+l-4, y+l-4, (66, 44, 30, 255), 1); d.line((x+4, y+l-4, x+l-5, y+l-4), fill=(90, 62, 42, 255)); d.line((x+4, y+3, x+l-5, y+3), fill=(46, 30, 22, 255))
    if o is not None:
        o = o if o.width <= l-2 else o.crop(((o.width-l+2)//2,)*2+((o.width+l-2)//2,)*2)
        if grise: a = o.getchannel('A').point(lambda v: v*90//255); o = o.copy(); o.putalpha(a)
        im.alpha_composite(o, (x+(l-o.width)//2, y+(l-o.height)//2))
    if n > 1: ecrit(im, x+l-3, y+l-10, str(n), (255, 255, 255, 255), contour=N, ou='d')
def ceinture(im, outil=None, porte=None, sac=(0, 6)):
    """en bas à droite : ce qu'on tient, ce qu'on porte, et la place qui reste dans le sac"""
    x, y = LARGE-130, HAUT-50; cadre(im, x, y, LARGE-7, HAUT-7, BOIS_, k=3)
    for i, (o, t) in enumerate(((outil, None), (porte, None), (OB.sac(1), 'I'))): case(im, x+6+38*i, y+5, o, l=34)
    ecrit(im, x+6+76+31, y+5+24, f'{sac[0]}/{sac[1]}', (255, 255, 255, 255), contour=N, ou='d')
def invite(im, t, y=HAUT-34, x=LARGE//2, rouge=False):
    """ce que fait la touche E, ici ; en rouge si c'est mal"""
    w = largeur(t)+26; x0 = x-w//2; cadre(im, x0-5, y, x0+w+4, y+19, gam('4a0c14 6c1820 902c28 c0584c f49c84') if rouge else BOIS_, k=3); touche(im, x0, y+3, 'E'); ecrit(im, x0+18, y+6, t, CLAIR)
def bulle(im, x, y, t, icone=None, dore=False, w=130):
    """au-dessus de quelqu'un : ce qu'il dit, ce qu'il fait (dorée : c'est avec toi) ; la pointe est en (x, y)"""
    L = coupe(t, w) if t else []; e = icone.width+4 if icone else 0; l = max([largeur(q) for q in L] or [-4])+e; h = max(10*len(L)-1, icone.height if icone else 0); x0 = max(3, min(im.width-l-15, x-l//2-6)); y0 = y-h-15; F = (255, 226, 130, 255) if dore else (255, 251, 238, 255); G_ = (222, 168, 56, 255) if dore else (206, 190, 160, 255); d = ImageDraw.Draw(im)
    coins(d, x0, y0, x0+l+11, y0+h+9, N, 3); coins(d, x0+1, y0+1, x0+l+10, y0+h+8, G_, 3); coins(d, x0+1, y0+1, x0+l+10, y0+h+6, F, 3); d.polygon([(x-4, y0+h+8), (x+4, y0+h+8), (x, y)], fill=N); d.polygon([(x-3, y0+h+7), (x+3, y0+h+7), (x, y-2)], fill=G_); 
    if icone: im.alpha_composite(icone, (x0+6, y0+5+(h-icone.height)//2))
    for j, q in enumerate(L): ecrit(im, x0+6+e, y0+6+10*j+(h-10*len(L)+1)//2, q, SOMBRE)
def geste(im, x, y, v): d = ImageDraw.Draw(im); barre(im, x-20, y, v, TRAVAIL, 36)
def messages(im, L, y=HAUT-10):
    for j, t in enumerate(reversed(L)): ecrit(im, 10, y-9-12*j, t, CLAIR, contour=(20, 12, 10, 255))
def serrure(im, x, y, curseur, cran, larg=.16, poussees=1, n=3):
    """crocheter : les goupilles à pousser, le curseur qui va et vient, le bon cran en vert"""
    w = 104; x0 = x-w//2; cadre(im, x0-9, y, x0+w+9, y+42, gam('141a24 2a3240 465264 6c7c90 a8b8c8'), fond=(34, 26, 26, 255), k=4); d = ImageDraw.Draw(im)
    for i in range(n):
        gx = x+round((i-(n-1)/2)*20); o = i < poussees; m = gam('6a4408 a87414 e8b030 ffdc68 fff8c0') if o else gam('2a323c 465260 6c7a8a 98a8b8 d8e4ec'); z = y+(5 if o else 9)
        d.rectangle((gx-4, y+4, gx+4, y+22), fill=(20, 14, 16, 255)); d.rectangle((gx-3, z, gx+3, z+11), fill=N); d.rectangle((gx-2, z+1, gx+2, z+10), fill=m[2]); d.line((gx+2, z+1, gx+2, z+9), fill=m[4]); d.line((gx-2, z+1, gx-2, z+10), fill=m[1]); d.polygon([(gx-2, z+11), (gx+2, z+11), (gx, z+13)], fill=m[1])
        if not o: [d.line((gx-2, y+q, gx+2, y+q+1), fill=(120, 130, 140, 255)) for q in (5, 7)]
    y1 = y+28; d.rectangle((x0-1, y1, x0+w, y1+8), fill=N); d.rectangle((x0, y1+1, x0+w-1, y1+7), fill=(74, 58, 48, 255)); d.line((x0, y1+1, x0+w-1, y1+1), fill=(50, 38, 32, 255)); a, b = x0+round(w*cran), x0+round(w*(cran+larg)); d.rectangle((a, y1+1, b, y1+7), fill=TRAVAIL[2]); d.line((a, y1+1, b, y1+1), fill=TRAVAIL[4]); d.line((a, y1+7, b, y1+7), fill=TRAVAIL[1]); c = x0+round((w-1)*curseur); d.rectangle((c-2, y1-3, c+2, y1+11), fill=N); d.rectangle((c-1, y1-2, c+1, y1+10), fill=(244, 236, 214, 255)); d.line((c+1, y1-2, c+1, y1+10), fill=(255, 255, 255, 255))
# ─── les vues ───
def vue(dossier, film, cx, cy, t, noir=0.):
    """un écran de la partie rejouée, centré en (cx, cy)"""
    import vivre as VI, ile as IL
    a, b = LARGE/IL.U/2, HAUT/IL.U/2; F = VI.Film(dossier, film, cx-a, cy-b, cx+a, cy+b); F.noir = noir; return F.image(t).resize((LARGE, HAUT), 0).convert('RGBA'), F
def sauve(im, nom, z=3): im.convert('RGB').resize((im.width*z, im.height*z), 0).save(art_(nom))
def piece(nom):
    """les pièces, à part, sur un fond uni"""
    im = Image.new('RGBA', (LARGE, HAUT), (84, 128, 72, 255)); etat(im, 18.33, 12, .8, .3, .55, 1240, 2, 'plaines'); bandeau(im, 'La taverne des plaines'); bandeau(im, 'Royaume du port', 'port', y=36); bandeau(im, 'Royaume des montagnes', 'montagnes', y=64); ceinture(im, OB.outil(3), OB.armure(2), (7, 12)); invite(im, 'Entrer dans la taverne'); invite(im, 'Crocheter la porte', y=HAUT-60, rouge=True)
    [cadran(im, 180+60*i, 100, h) for i, h in enumerate((6.5, 9, 12, 16, 19, 22, 3))]; bulle(im, 120, 190, 'Maude trinque avec Aldric', M_CHOPE()); bulle(im, 300, 190, "Tu tombes bien, j'ai besoin de six pains avant ce soir.", dore=True); bulle(im, 420, 190, '', COLERE); bulle(im, 470, 190, '', BULLE_); bulle(im, 520, 190, '', OEIL); geste(im, 560, 180, .6); serrure(im, 300, 220, .62, .55); messages(im, ['Tu vends 5 bûches (15 œufs d\'or).', 'Odile te salue.', '+1 pain']); return im
def portrait(im, x, y, id_, ou, vue='S', l=40, h=46):
    """quelqu'un, en entier, dans un petit cadre : on le reconnaît comme dans la rue"""
    import vie as V
    P = ROYAUME[ou if ou in ROYAUME else 'hors']; cadre(im, x, y, x+l-1, y+h-1, BOIS_, fond=P[1], ombre=False); d = ImageDraw.Draw(im); d.rectangle((x+4, y+h-14, x+l-5, y+h-5), fill=P[0]); d.line((x+4, y+4, x+l-5, y+4), fill=P[0]); c = V.corps(V.Q(id_), vue); o = Image.new('RGBA', c.size); ImageDraw.Draw(o).ellipse((8, 33, 25, 38), fill=(0, 0, 0, 80)); im.alpha_composite(o, (x+(l-32)//2, y+h-44)); im.alpha_composite(c, (x+(l-32)//2, y+h-44))
def choix(im, qui, ou, titre, texte, reponses, y=HAUT-112, w=330):
    """on te parle : qui, ce qu'il dit, ce que tu peux répondre (les touches 1, 2, 3)"""
    x = (LARGE-w)//2; L = coupe(texte, w-70); h = max(58, 20+11*len(L))+18; feuille(im, x, y, x+w, y+h); portrait(im, x+7, y+7, qui, ou); ecrit(im, x+56, y+8, titre, (110, 50, 16, 255), gras=True)
    for j, l in enumerate(L): ecrit(im, x+56, y+22+11*j, l, ENCRE)
    q = x+56
    for i, r in enumerate(reponses): e = touche(im, q, y+h-17, str(i+1)); q = ecrit(im, q+e+4, y+h-14, r, SOMBRE)+16
def boutique(im, nom, ou, bourse, vend, achete, sel=0):
    """le panneau d'échange : à gauche ce que la boutique vend, à droite ce qu'elle t'achète"""
    x, y, w, h = 110, 52, 420, 246; cadre(im, x-6, y-20, x+w+6, y+h+6, BOIS_, k=4); bandeau(im, nom, ou, y=y-29); feuille(im, x, y, x+w//2-3, y+h-18, ombre=False); feuille(im, x+w//2+3, y, x+w, y+h-18, ombre=False)
    for s, (t, L) in enumerate((('Acheter', vend), ('Vendre', achete))):
        x0 = x+8+s*(w//2+3); ecrit(im, x0, y+8, t, (110, 50, 16, 255), gras=True)
        for i, (o, n, p, k) in enumerate(L):
            v = y+22+33*i; c = i == sel and not s; 
            if c: coins(ImageDraw.Draw(im), x0-3, v-1, x0+w//2-17, v+32, (250, 214, 122, 255), 2)
            case(im, x0, v, o, k, choisi=c, l=32, grise=k == 0); ecrit(im, x0+38, v+6, n, ENCRE if k else PALE); im.alpha_composite(OEUF_, (x0+37, v+16)); ecrit(im, x0+49, v+18, str(p), ENCRE if k else PALE)
    im.alpha_composite(OEUF_, (x+4, y+h-12)); ecrit(im, x+16, y+h-10, bourse, CLAIR); q = x+w-196
    for t, m in (('E', 'un'), ('Maj', 'dix'), ('Échap', 'sortir')): e = touche(im, q, y+h-13, t); q = ecrit(im, q+e+3, y+h-10, m, CLAIR)+10
def M_CHOPE():
    P = M.CHOPE; x0, y0 = min(a for a, _ in P), min(b for _, b in P); w, h = max(a for a, _ in P)-x0+1, max(b for _, b in P)-y0+1; im = Image.new('RGBA', (w, h)); [im.putpixel((a-x0, b-y0), tuple(c)) for (a, b), c in P.items()]; return im
def scenes(dossier):
    """quelques moments : crocheter la nuit, la sommation d'un garde, une embuscade ; le même lieu que dans la partie rejouée"""
    import vie as V, nuit as NU, ile as IL
    def lieu(cx, cy, fort=0.):
        a, b = LARGE/IL.U/2, HAUT/IL.U/2; I = IL.Ile(dossier); L, P, c = I.coin(cx-a, cy-b, cx+a, cy+b, brut=True); im = L.rend(); return im.convert('RGBA'), [(x, y, r*IL.U) for x, y, r in L.feux], c, L
    def fin(im, feux, c, fort): im = NU.nuit(im, feux, fort) if fort else im; return im.crop(c).resize((LARGE, HAUT), 0).convert('RGBA')
    # crocheter : la porte d'une maison des plaines, à 1 h du matin
    im, F, c, L = lieu(88.6, 61.2); X, Y, p = min(((x, y, p) for x, y, p in L.bats if p and not isinstance(p[0][0], str) and c[0]+30 < x < c[2]-30 and c[1]+120 < y < c[3]-60), key=lambda q: abs(q[0]-(c[0]+c[2])/2)+abs(q[1]-(c[1]+c[3])/2)); r = p[0]; x, y = round(X+(r[0]+r[2])/2), round(Y+r[3]+7); V.pose_(im, x, y, V.Q('jehanne_labeche'), 'N'); o = fin(im, F+[(x, y-14, 62, .5)], c, 1.); x, y = x-c[0], y-c[1]
    serrure(o, max(70, min(LARGE-70, x)), y-94, .63, .55); etat(o, 1.4, 13, .85, .4, .2, 122, 1); ceinture(o, OB.outil(1), None, (4, 12)); invite(o, 'Pousser la goupille', rouge=True); messages(o, ['Une goupille cède. Encore deux.']); sauve(o, 'ecran-serrure.png')
    # la sommation : un garde devant soi, sur la place
    im, F, c, L = lieu(93.4, 59.6); x, y = c[0]+330, c[1]+200; [V.pose_(im, a, b, V.Q(i), v) for a, b, i, v in ((x, y, 'jehanne_labeche', 'E'), (x+34, y+1, 'hugo_ferrand', 'O'), (x-30, y+14, 'roland_grosbras', 'E'))]; o = fin(im, F, c, 0); etat(o, 11.2, 13, .6, .4, .7, 122, 2); ceinture(o, OB.outil(1), None, (6, 12))
    choix(o, 'hugo_ferrand', 'plaines', 'Hugo, garde des plaines', "« Au nom du royaume, rends-toi ! » Se rendre : on te prend tout ce que tu portes. Fuir : les gardes te poursuivront.", ['Se rendre', 'Fuir'], y=246, w=350); sauve(o, 'ecran-sommation.png')
    # au moulin : le panneau d'échange
    im, F, c, L = lieu(84.3, 45.2); o = fin(im, F, c, 0); o.alpha_composite(Image.new('RGBA', o.size, (12, 8, 14, 120))); O = lambda n: next(f for _, l in OB.OBJETS for k, f in l if k == n)()
    boutique(o, 'Le moulin', 'plaines', "122 œufs d'or", [(O('pain'), 'pain', 4, 9), (O('pain au mouton'), 'pain au mouton', 11, 3), (O('farine'), 'farine', 2, 0)], [(O('blé'), 'gerbe de blé', 1, 14), (O('viande de mouton'), 'viande de mouton', 5, 0)]); sauve(o, 'ecran-boutique.png')
    im, F, c, L = lieu(88.6, 60.6); fin(im, F, c, 0).convert('RGB').save(os.path.join(dossier, 'fond.png'))
if __name__ == '__main__':
    v = sys.argv[1:]
    if v[0] == 'pieces': sauve(piece(0), 'ecran-pieces.png')
    else: scenes(v[1])
