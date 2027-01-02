"""Le vrai sol de l'île sous le cachot des montagnes, AVANT de toucher au plan : la montagne avancée, le torrent qui va du pied de la cascade à la rivière (il passe sous la route par un ponceau), le chemin de la porte, la maison Martelot retirée. Rien n'est écrit dans plan.py tant que R n'a pas choisi.
python3 cachot_decor.py <png> : le décor (53 à 61,4 ; 3 à 16,2), dessiné par `monde.py` en quatre bandes"""
import sys; sys.dont_write_bytecode = True
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from multiprocessing import get_context
CADRE = (53, 3, 61.4, 16.2); PIED = (57.67, 11.72)      # la porte du cachot
ROCHE = [(57.7, 7.4, 2.7, 3.75)]
def regle():
    import plan as PL
    PL.B[:] = [q for q in PL.B if q['nom'] != 'Maison Martelot']; PL.ILOTS_ROCHE += ROCHE
    PL.MARES.append(PL.mare(56.52, 11.42, .64, .4)); PL.RUISSEAUX.append(PL.P_('56.3,11.5 56.05,11.7 55.7,11.75 54.4,11.75 53,11.75'))
    PL.PETITS = *PL.PETITS, 'le petit pont du cachot'; PL.PONTS.append((55.06, 11.75, 1, .94, 'v', 'le petit pont du cachot'))      # la route passe le torrent, comme les trois autres ruisseaux de l'île
    PL.R[:] = [(n, nom, PL.P_('57.5,17.2 57.48,16.2 57.5,15.2 57.6,14.2 57.67,13.4 58.1,12.85 58.9,12.45 59.7,12 60.6,11.2')) if nom == 'carrière' else (n, nom, p) for n, nom, p in PL.R]; PL.R.append((2, 'le chemin du cachot', PL.P_('57.67,11.8 57.67,12.5 57.67,13.4')))      # la route de la carrière passe devant la porte
def bande(k):
    regle(); import monde as M; x0, y0, x1, y1 = CADRE; h = (y1-y0)/4; return M.lieu(x0, y0+k*h, x1, y0+(k+1)*h).rend().convert('RGB')
if __name__ == '__main__':
    from PIL import Image
    if sys.argv[1] == 'pose':      # pose <ville.png> <décor.png> <pièce.png> <sortie> : la pièce sur son décor, le décor dans la ville, trois habitants pour l'échelle
        V, D, q = (Image.open(f) for f in sys.argv[2:5]); px, py = map(int, q.text['pied'].split(',')); q = q.convert('RGBA'); V = V.convert('RGBA'); V.paste(D, (round((CADRE[0]-40.5)*160), 0)); x, y = round((PIED[0]-40.5)*160), round((PIED[1]-3)*160)
        X, Y = x-px, y-py; V.alpha_composite(q.crop((0, max(0, -Y), q.width, q.height)), (X, max(0, Y))); import monde as M; [M.pose_(V, x+a, y+b, M.Q('hugo_ferrand'), 'S') for a, b in ((-46, 60), (34, 74), (4, 130))]; V.crop((1560, 0, 3460, 2000)).convert('RGB').save(sys.argv[5]); sys.exit()
    with get_context('fork').Pool(4) as P: L = P.map(bande, range(4), chunksize=1)
    o = Image.new('RGB', (L[0].width, sum(q.height for q in L))); y = 0
    for q in L: o.paste(q, (0, y)); y += q.height
    o.save(sys.argv[1]); print(o.size)
