"""La halle de la guilde, au carrefour des trois royaumes : on la traverse, une porte à gauche, une porte à droite. Un comptoir et une bannière par royaume (la quatrième est celle de la guilde), la grande carte de l'île au milieu, la grande balance ; le coffre de la guilde derrière. À personne : les couleurs du bois et de l'or.
python3 guilde.py -> guilde.png (stade 2, comme dans le jeu)"""
import sys; sys.dont_write_bytecode = True
import functools, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import art_
from salle import *
from volumes import ROUGE, BLEU, VIOLET, CYAN
import taverne as TA
W, H_ = 560, 240; COULEURS = ((VIOLET, CYAN), (ROUGE, BLEU), (VERT, OR)); GENS = ('pacome_batier', 'ysengrin_bonmarche', 'ermeline_colporte'); TISSU, ACCENT = TA.PAYS['hors']['tissu'], TA.PAYS['hors']['accent']; X_ = (104, 280, 456)
@functools.lru_cache(None)
def piece(stade=2):
    R = lambda L: M.renforce(L, stade); S = Salle(W, H_, (W, W), [30, W-30], [11, 62, 206, 354, 498, W-11], [], TISSU, ACCENT, stade, cote=[('G', 172, 216), ('D', 172, 216)])
    S.pose(0, M.ardoise(280, FOND, 8, w=88, h=48)); S.peint(lambda im, _: M.grande_carte(im, 280, FOND-54), .1)
    for x, (T, A_) in zip(X_, COULEURS): S.pose(148, R(M.comptoir(x-46, x+46, 148, tissu=T, accent=A_)))
    for x, (T, A_) in zip((88, 144, 416, 472), COULEURS+((TISSU, ACCENT),)): S.pose(0, M.banniere(x, FOND+3, 52, T, A_, w=24, h=42))      # les trois royaumes, et la guilde
    S.pose(93, R(M.coffre(172, 93))); S.pose(93, R(M.coffre(388, 93)))
    for x in (62, 206, 354, 498): S.pose(0, M.lanterne(x, FOND+3, 30))
    S.pose(152, M.romaine(192, 152)); S.pose(152, M.romaine(368, 152))
    for x in (104, 456): S.pose(226, R(M.banc(x-30, x+30, 226)))
    S.tapis(); return S
def image(t=0, stade=2):
    f = lambda im, x, y, i: (im.alpha_composite(A.ombre(), (x-9, y-2)), im.alpha_composite(B.corps(*TA.metier(i), 'S', None, qui=i), (x-16, y-36)))
    return piece(stade).image([(124, lambda im, x=x, i=i: f(im, x+4, 124, i)) for x, i in zip(X_, GENS)])
if __name__ == '__main__': a = image(); a.resize((a.width*2, a.height*2), 0).convert('RGB').save(sys.argv[1] if sys.argv[1:] else art_('guilde.png'))
