"""Les pièces communes de l'île, hors de l'île : un petit plan inventé, peint par les mêmes règles (`monde.py`). Rien n'y est dessiné à part : ce qu'on voit ici est ce qu'on aura partout.
python3 communes.py → art/pieces/routes.png, remparts.png, parois.png"""
import sys; sys.dont_write_bytecode = True
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import monde as M, plan as PL
from plan import P_
from PIL import Image, ImageDraw, ImageFont
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'art', 'pieces')
REFUSEES = ('foret-noire', 'guilde-porte-sud', 'montagnes-ponts', 'parois', 'pont-de-corde', 'remparts')      # refusées par lui : redessinées, elles retournent aux archives
def vide():
    """une plaine sans rien : tout ce que le plan y mettait est retiré"""
    PL.COTE = P_('0,0 60,0 60,60 0,60'); PL.ILOT = P_('70,70 71,70 71,71'); PL.MOLE = P_('80,80 81,81'); PL.LACS = {'rien': P_('70,75 71,75 71,76')}; PL.RIV = {}; PL.RUISSEAUX = []; PL.MARES = [P_('80,75 81,75 81,76')]; PL.MONT = P_('80,65 81,65 81,66'); far = P_('90,65 91,65 91,66')
    PL.FORETS = [(k, n, far) for k, n, _ in PL.FORETS]; PL.MARAIS = PL.PATURE = PL.VILLE = PL.CARRIERE = far; PL.PRES = PL.VALLONS = PL.CHAMPS = [far]; PL.PLAGES = [(n, far) for n, _ in PL.PLAGES]; PL.ILOTS_ROCHE = []; PL.HAIES = PL.FALAISES = []; PL.ETAGES = [('le rocher de la guilde', 1, .1, 'roche', 0, far)]; PL.R = []; PL.PONTS = []; PL.MURS = []; PL.QUAIS = []; PL.PLACES = []; PL.B = []; PL.TOURS = []; PL.OBJETS = []; PL.POSTES = []; PL.GARDES_G = []; PL.BARQUES = []; PL.FONDU = {}
def texte(im, mots):
    d = ImageDraw.Draw(im); f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 17)
    for x, y, t in mots: l = d.textlength(t, font=f); x = x-l/2; d.rounded_rectangle((x-9, y-14, x+l+9, y+13), 6, fill=(24, 22, 26, 235)); d.text((x, y), t, font=f, fill=(244, 236, 214), anchor='lm')
    return im
def sort(nom, cadre, gens, mots=(), objets=(), a_part=False):
    if a_part: M.relie(); PL.PASSAGES.clear(); PL.aimante_passages()      # la vraie île est déjà redressée
    c = M.lieu(*cadre, gens); [c.bat(q, *map(round, c.P(x, y)), *a) for q, x, y, *a in objets]; im = c.rend().convert('RGB'); texte(im, [((x-cadre[0])*160, (y-cadre[1])*160, t) for x, y, t in mots]); d = os.path.join(D, '..', 'archives', 'refuses', 'pieces') if nom[:-4] in REFUSEES else D; os.makedirs(d, exist_ok=True); im.save(os.path.join(d, nom)); print(nom, im.size)
def sort_(*a, **k): sort(*a, a_part=True, **k)
def routes():
    vide(); PL.R = [(3, 'a', P_('9,20.9 13,20.9 16,21.3 19,20.9 23,20.9')), (2, 'b', P_('9,23 12.5,23 15.4,23.35 18,22.9 23,23')), (1, 'c', P_('9,24.8 12,24.7 14.6,25.1 17.5,24.7 23,24.8')), (2, 'd', P_('19.6,20.9 19.7,22 19.6,23')), (1, 'e', P_('12.4,23 12.2,24 12.3,24.75'))]; PL.PLACES = []
    G = lambda x, y, v, l: [(i, x+a, y+b, v, p) for i, a, b, p in l]
    gens = G(12.2, 20.76, 'E', [('ysengrin_bonmarche', 0, 0, 2), ('hugo_ferrand', -.05, -.26, 5), ('agnes_rudebrise', .05, .26, 1)])+G(14.4, 21.05, 'O', [('alan_comptoir', 0, .1, 3), ('soazig_rivage', .4, -.16, 6), ('tanguy_recif', .4, .3, 1)])+G(15.4, 23.36, 'E', [('perrine_troquet', 0, 0, 2), ('thibaut_lagrille', 0, -.23, 6), ('gautier_roussel', 0, .23, 3)])+[('mordrec_sombrelame', 14.3, 24.98, 'E', 2), ('jeannot_verseau', 15.0, 25.18, 'O', 5)]
    sort_('routes.png', (10.2, 20, 21.2, 25.6), gens, [(16.6, 20.2, 'La route : pierre, bois et fer. Deux convois s\'y croisent'), (17, 22.35, 'Le chemin : bois et pierre. Un marchand et ses deux gardes'), (18, 24.35, 'Le sentier : terre battue. Deux personnes s\'y croisent')])
def remparts():
    vide(); PL.R = [(3, 'a', P_('14.5,18.6 14.5,20 14.5,27'))]; PL.PLACES = [('la cour', 12.4, 17.7, 16.6, 19.4)]; PL.MURS = [('la place forte', P_('11.6,16.6 10.3,17.9 10.3,20 11.8,21.5 17.4,21.5 18.9,20 18.9,17.9 17.6,16.6 11.6,16.6'), [(14.5, 21.5)], [])]
    sort_('remparts.png', (9.4, 15.2, 19.8, 22.6), [('ysengrin_bonmarche', 14.5, 22, 'N'), ('hugo_ferrand', 14.24, 22.06, 'N'), ('agnes_rudebrise', 14.78, 22.06, 'N'), ('thibaut_lagrille', 14.3, 21.52, 'S', None, 'P'), ('roland_grosbras', 12.9, 21.5, 'O', None, 'M'), ('guillemette_sillon', 14.05, 18.95, 'O')], objets=[('puits', 13.6, 18.75, 2, 'plaines')])
def parois():
    vide(); PL.ETAGES += [('roche', 1, .75, 'roche', 0, P_('9,14 9,18.5 11,19.1 13,19.2 15,18.9 16.6,18 16.8,16 16.4,14')), ('terre', 1, .4, 'terre', 0, P_('18,15 18.2,18 19.6,19 22,19.1 24,18.4 24.4,16 24,14 20,13.6')), ('pierre', 1, .5, 'taille', 0, P_('9,20.95 9,22.4 16.4,22.4 16.4,20.95')), ('sable', 1, .3, 'sable', 0, P_('19.2,21.2 19.3,22 20.3,22.7 22,22.8 24.2,22.2 25.4,20.6 25,19.9 22,20.2 20.2,20.5'))]
    PL.R = [(2, 'pente', P_('12,14 12,18 12,20.05')), (2, 'bas', P_('8,20.05 12,20.1 15,20.05 17,20.3 17.5,21.2 17.5,25')), (1, 'escalier', P_('14.6,14 14.6,18 14.7,20.05')), (1, 'e2', P_('20.4,14 20.4,18.6 20.5,20.1 21.4,20.9 22,21.6 22,22.4 22,25')), (1, 'e3', P_('12.4,20.05 12.4,22 12.4,25'))]
    sort_('parois.png', (9.6, 16.4, 24, 24), [('mathilde_boncru', 12, 18.6, 'N'), ('gilles_lepierre', 14.6, 18.95, 'S'), ('josse_sillon', 20.45, 18.75, 'S')], [(13.3, 17.2, 'La roche : une pente, un escalier'), (21.2, 17.3, 'La terre'), (14.7, 21.7, 'La pierre taillée'), (20, 21.4, 'Le sable')])
# des coins de la vraie île : (cadre, les gens, les objets)
VUES = {'guilde-porte-sud': ((50, 61.5, 58.5, 70.6), [('ysengrin_bonmarche', 54.2, 67.7, 'N', 2), ('hugo_ferrand', 53.93, 67.75, 'N', 5), ('agnes_rudebrise', 54.47, 67.75, 'N', 1), ('thibaut_lagrille', 53.95, 64.12, 'S', None, 'P'), ('gautier_roussel', 52.6, 64.1, 'S', None, 'M'), ('perrine_troquet', 52.3, 70.25, 'E', 3), ('roland_grosbras', 52.35, 69.98, 'E', 6), ('pacome_batier', 55.6, 70.35, 'O', 2)]),
        'montagnes-ponts': ((41, 7.6, 50, 14.4), [('mahiet_bourse', 47.05, 13.2, 'E', 2), ('odo_tranchemont', 46.98, 12.96, 'E', 5), ('ida_roide', 46.98, 13.46, 'E', 1)]),
        'pont-du-port': ((34.6, 63.8, 43.2, 70), [('alan_comptoir', 38.4, 67.15, 'O', 2), ('soazig_rivage', 38.75, 67.4, 'O', 5)]),
        'pont-de-corde': ((72.5, 27, 79, 32), [('mordrec_sombrelame', 75.6, 29.65, 'E', 3)]),
        'port-barques': ((21.5, 68, 32, 72.6), [('yannick_maree', 28.2, 69, 'E', 2)]),
        'lac-pontons': ((33.5, 36, 42.5, 42.5), [('gaston_brochet', 39.9, 37.6, 'O'), ('rosalie_ablette', 38.3, 39.2, 'E', 2)]),
        'foret-noire': ((43, 73, 51, 78.6), [('jeannot_verseau', 48.7, 75.0, 'S', 2)]),
        'montagne': ((20.5, 13, 28, 18.5), [])}
if __name__ == '__main__': [sort(k+'.png', *VUES[k]) if k in VUES else globals()[k]() for k in sys.argv[1:] or ('routes', 'remparts', 'parois')]
