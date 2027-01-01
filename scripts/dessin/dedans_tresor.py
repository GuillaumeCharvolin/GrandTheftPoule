"""L'intérieur du trésor des plaines, palier 3 : trois directions à choisir (esquisses, montées avec les meubles déjà dessinés).
A la salle des coffres (une seule grande salle) ; B les trois portes (trois salles à la suite) ; C la cage (la chambre forte au milieu, la ronde des gardes autour).
python3 dedans_tresor.py [A B C] -> art/batiments/esquisse-dedans-tresor-{a,b,c}.png"""
import sys; sys.dont_write_bytecode = True
import functools, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import salle as S_
from salle import *
import dehors as DH, taverne as TA
ICI = os.path.dirname(os.path.abspath(__file__))
# la brique et la pierre claire de la muraille des plaines, celles du dehors
S_.MOELLON = gam('2a1a12 3e281a 583a28 684632 78543c'); CLAIRE = gam('3a3020 5c4c34 8c7a58 b8a67c e0d2a8'); S_.PIERRE = M.PIERRE = CLAIRE; S_.DALLE = gam('3c342a 5e5240 82735a a2916f c4b48c')
K = dict(tissu=VERT, accent=OR, stade=3); GARDES = ('hugo_ferrand', 'agnes_rudebrise', 'martin_courtepaille', 'mahaut_tournevent'); CLERC = 'ermengarde_comptebien'
def garde(x, y, i, vue='S'):
    def f(im): im.alpha_composite(A.ombre(), (x-9, y-2)); im.alpha_composite(B.corps(*TA.metier(i), vue, None, qui=i), (x-16, y-36))
    return y, f
def tapis(S, c, y0, y1, l=15):
    for q, (m, d, dt) in enumerate(((VERT, 0, -1), (OR, 2, 0), (VERT, 4, 0))): S.L.append(pave(c-l+d, c+l-d, y0, y1, 0, .5+q*.2, m, 'uni' if q < 2 else 'laine', g=1, pied=0, dt=dt))
def mur(S, a, b, y, z=S_.HAUT):
    """un mur en travers, vu de face, coiffé de sa pierre claire"""
    S.pose(y, [pave(a, b, y-9, y, 0, z, S_.MOELLON, 'maconne', g=(g := M.groupe()), h=9, l=21, graine=int(a+y) % 9), pave(a, b, y-9, y+2, 0, 13, CLAIRE, 'maconne', g=g, h=7, l=19, graine=11), pave(a-1, b+1, y-10, y+1.5, z-5, z, CLAIRE, 'maconne', g=M.groupe(), h=15, l=27, dt=1)])
def pilier(S, x, y): S.pose(y, [pave(x-8, x+8, y-12, y, 0, 64, S_.MOELLON, 'maconne', g=(g := M.groupe()), h=9, l=14, graine=3), pave(x-10, x+10, y-14, y+2, 0, 10, CLAIRE, 'maconne', g=g, h=9, l=17), pave(x-10, x+10, y-14, y+2, 57, 65, CLAIRE, 'maconne', g=g, h=9, l=17, dt=1)])
def coffres(S, X, y): [S.pose(y, M.coffre(x, y)) for x in X]
def mannequins(S, P): [S.peint(lambda im, _, x=x, y=y: pose_ombre(im, x, y, M.mannequin(M.ACIER_), 18), y) for x, y in P]
def bannieres(S, X): [S.pose(0, M.banniere(x, FOND+3, 52, VERT, OR, h=42)) for x in X]
def grand_escalier(S, c, l=64): S.pose(FOND+32, M.escalier(c, FOND, 3, w=l))
def brasier(S, *P): [DH.pose_en(S, DH.brasero(), x, y) for x, y in P]
def salle_des_coffres():
    """A : on entre, tout est là ; les coffres des deux côtés derrière leurs grilles (comme aux fenêtres de la façade), l'escalier de la poule au fond, au milieu"""
    W, H, c = 620, 430, 310; S = Salle(W, H, (c-24, c+24), [34, 560+26], [11, W-11], [(c-62, 150, 44), (c+62, 150, 44)], cote=[('G', 300, 344), ('D', 300, 344)], **K)
    tapis(S, c, FOND+34, H-11, 19); grand_escalier(S, c); bannieres(S, (c-62, c+62)); brasier(S, (c-62, 150), (c+62, 150))
    for a, b, s in ((MUR, c-100, 1), (c+100, W-MUR, -1)):
        x = b if s > 0 else a; [S.pose(e, M.barreaux_cote(x, y0, e)) for y0, e in ((FOND+4, 130), (130, 196))]; S.pose(198, M.barreaux(a, b, 198, porte=((a+b)//2-16, (a+b)//2+16)))
        m = (a+b)//2; coffres(S, [m-69, m-23, m+23, m+69], FOND+28); coffres(S, [m-69, m+69], 149)
    for y in (262, 372): [S.pose(y, M.colonne(x, y)) for x in (c-76, c+76)]
    S.pose(262, M.renforce(M.comptoir(W-190, W-82, 262, tissu=VERT, accent=OR), 3)); mannequins(S, [(40+30*k, 250) for k in range(4)]+[(40+30*k, 400) for k in range(4)])
    S.tapis(); return S, [garde(c-44, 190, GARDES[0]), garde(c+44, 190, GARDES[1]), garde(W-136, 238, CLERC), garde(c-50, 410, GARDES[2]), garde(c+50, 410, GARDES[3])]
def trois_portes():
    """B : la salle des gardes, puis les coffres, puis l'escalier ; une grille à passer à chaque fois"""
    W, H, c = 400, 640, 200; S = Salle(W, H, (c-24, c+24), [60, W-60], [11, W-11], [(60, 150, 44), (W-60, 150, 44)], cote=[('G', 540, 584), ('D', 540, 584)], **K)
    tapis(S, c, FOND+34, H-11, 15); grand_escalier(S, c); bannieres(S, (c-60, c+60)); brasier(S, (60, 150), (W-60, 150))
    for y in (246, 446): mur(S, MUR, c-34, y); mur(S, c+34, W-MUR, y); S.pose(y-3, M.barreaux(c-34, c+34, y-3, h=56, porte=(c-17, c+17)))
    for s in (-1, 1): coffres(S, [c+s*(66+44*k) for k in range(3)], 276); coffres(S, [c+s*(66+44*k) for k in range(3)], 352); S.pose(0, [])
    S.pose(520, M.renforce(M.comptoir(W-128, W-MUR-4, 520, tissu=VERT, accent=OR), 3)); mannequins(S, [(34+32*k, 494) for k in range(4)])
    S.tapis(); return S, [garde(c-52, 484, GARDES[0]), garde(c+40, 484, GARDES[1]), garde(c-40, 172, GARDES[2]), garde(c+40, 172, GARDES[3]), garde(W-68, 497, CLERC)]
def cage():
    """C : la chambre forte au milieu de la salle, on tourne autour ; les gardes font la ronde ; l'escalier derrière elle"""
    W, H, c = 560, 520, 280; S = Salle(W, H, (c-24, c+24), [56, 130, W-130, W-56], [11, W-11], [(c-150, 380, 44), (c+150, 380, 44)], cote=[('G', 300, 344), ('D', 300, 344)], **K)
    grand_escalier(S, c); bannieres(S, (c-58, c+58)); a, b, y0, y1 = c-120, c+120, 196, 372
    S.L.append(pave(a-16, b+16, y0-14, y1+12, 0, .8, CLAIRE, 'maconne', g=1, pied=0, h=14, l=29, dt=0)); S.L.append(pave(a-4, b+4, y0-4, y1, .8, 1, VERT, 'laine', g=1, pied=0, dt=-1)); S.L.append(pave(a+4, b-4, y0+4, y1-8, 1, 1.2, OR, 'uni', g=1, pied=0, dt=-1)); S.L.append(pave(a+7, b-7, y0+7, y1-11, 1.2, 1.4, VERT, 'laine', g=1, pied=0))
    S.pose(y0, M.barreaux(a, b, y0)); [S.pose(e, M.barreaux_cote(x, d, e)) for x in (a, b) for d, e in ((y0, 256), (256, 314), (314, y1-2))]; S.pose(y1, M.barreaux(a, b, y1, porte=(c-18, c+18)))
    [pilier(S, x, y+3) for x in (a, b) for y in (y0, y1)]
    for y in (252, 318): coffres(S, [c-84, c-42, c+42, c+84], y)
    tapis(S, c, y1+14, H-11, 15); brasier(S, (c-150, 396), (c+150, 396)); mannequins(S, [(30, 180+34*k) for k in range(3)]+[(30+30*k, 470) for k in range(4)]); S.pose(470, M.renforce(M.comptoir(W-140, W-MUR-4, 470, tissu=VERT, accent=OR), 3))
    S.tapis(); return S, [garde(c-34, 410, GARDES[0]), garde(c+34, 410, GARDES[1]), garde(c-190, 250, GARDES[2], 'N'), garde(c+180, 320, GARDES[3]), garde(W-74, 447, CLERC)]
IDEES = dict(A=salle_des_coffres, B=trois_portes, C=cage)
if __name__ == '__main__':
    for k in sys.argv[1:] or 'ABC': S, gens = IDEES[k](); im = S.image(gens); im.resize((im.width*2, im.height*2), 0).convert('RGB').save(os.path.join(ICI, '..', '..', 'art', 'batiments', f'esquisse-dedans-tresor-{k.lower()}.png')); print(k, im.size)
