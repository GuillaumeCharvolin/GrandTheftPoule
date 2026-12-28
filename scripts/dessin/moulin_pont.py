"""Le moulin-pont (R, 27/12 : « mets-les à droite de la rivière, avec une roue qui est dans l'eau, et le moulin est lui-même le pont … un truc un peu plus grandiose »).
Le corps est sur la rive droite ; une aile à colombages, portée au-dessus de l'eau, longe le tablier ; au bout, la roue à aubes. La rivière descend vers nous : la roue tourne donc dans le sens du courant, on la voit par la tranche, comme un tambour de planches.
piece(stade, var) → (image, ox, oy) ; (ox, oy) : la rive droite, au pied de la façade. python3 moulin_pont.py <png> : la planche"""
import sys; sys.dont_write_bytecode = True
import functools, math, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from facades import *
from facades import ICONES
from volumes import NOIR
SOMBRE, VERTE = cinq('plaines')      # la pierre de la muraille
import meubles as M, salle as SL, village as V
from PIL import ImageDraw
EAU_ = 200; R_ROUE, L_ROUE = 46, 46; X_ROUE = -EAU_+36; Y_ROUE, Z_ROUE = -66, 24      # la rivière fait 200 pixels de large ; la roue tient entre la rive gauche et l'aile
POULE = ('.kk.........krk...', 'kclk.......krrrk..', 'koclk.....kcclrk..', 'kdoclk....kclclk..', '.kdoclk..kcllNlkk.', '.kddoclkkcclllljjk', '..kddocccllllllkk.', '..kdkocllllllolrk.', '...kddlkkllloolk..', '...kdoolkkkooodk..', '....kddooooodck...', '.....kkdddddkk....', '.......kkFkk......', '.........F........')
def tambour(im, x, y, r=R_ROUE, l=L_ROUE, n=18, t=.3):
    """la roue vue par la tranche, comme celle d'un bateau à aubes : le tambour de planches, trois cercles, et les pales qui débordent de chaque côté ; elle prend la lumière comme un rouleau"""
    px = im.load(); D = r*math.sqrt(2); a, b = round(x-l/2)+4, round(x+l/2)-4; T = gam('1c120a 3a2411 5c3a1c 865628 b07c40 d8a866'); di = (r-9)*math.sqrt(2)
    for v in range(-round(di), round(di)+1):      # le tambour, au fond : sombre, un peu plus clair vers le haut
        q = 2 if -.75 < v/di < -.2 else 1
        for u in range(a+1, b): px[u, y+v] = T[q-(1 if (u-a) % 9 == 0 else 0)]
    for u in (a, b): [px.__setitem__((u, y+v), N) for v in range(-round(di), round(di)+1)]
    def ton_(c): return 5 if c < -.72 else 4 if c < -.3 else 3 if c < .3 else 2      # c : de -1, en haut, à 1, dans l'eau
    for u0 in (a+3, round(x)-2, b-7):      # les cercles
        for v in range(-round(D)+3, round(D)-2):
            for i in range(5): px[u0+i, y+v] = N if i in (0, 4) else T[max(1, ton_(v/D)-(i == 3)-1)]
    for k in range(n):
        phi = 2*math.pi*(k+t)/n
        if not 0 < phi < math.pi: continue
        c = math.cos(phi); y0, y1 = sorted((-(r-10)*math.sqrt(2)*c, -D*c)); e = max(4, y1-y0); m = (y0+y1)/2; y0, y1 = round(m-e/2), round(m+e/2); q = ton_(m/D); L = round(x-l/2), round(x+l/2)
        for v in range(y0-1, y1+1):
            for u in range(L[0], L[1]+1):
                if (v in (y0-1, y1) and u in L): continue
                px[u, y+v] = N if v in (y0-1, y1) or u in L else T[min(5, q+1) if v == y0 else max(1, q-1) if v == y1-1 or (u-L[0]) % 16 == 15 else q]
def poule(im, x, y):
    """la girouette : une poule blanche, la crête au vent (seule la poule d'or est dorée : R, 28/12), sur sa tige et sa flèche de fer ; (x, y) : là où la tige est plantée"""
    d = im.load(); C = dict(k=N, c=(255, 252, 240, 255), l=(232, 226, 212, 255), o=(196, 186, 172, 255), d=(142, 130, 122, 255), r=(206, 46, 32, 255), j=(238, 150, 40, 255), N=N, F=FER[2])
    for j in range(17): d[x-1, y-j] = d[x+1, y-j] = N; d[x, y-j] = FER[3 if j % 5 else 1]
    for i in range(-10, 12): d[x+i, y-9] = d[x+i, y-7] = N; d[x+i, y-8] = FER[3 if i > 0 else 2]
    for i, h in ((-12, 3), (-11, 3), (-10, 2), (12, 3), (13, 2), (14, 1), (15, 0)):
        for j in range(-h-1, h+2): d[x+i, y-8+j] = N if abs(j) == h+1 else FER[3]
    d[x+16, y-8] = N; [d.__setitem__((x-13, y-8+j), N) for j in range(-3, 4)]; [d.__setitem__((x+i, y-8+j), N) for i, k in ((-9, 2), (11, 2), (11, 3)) for j in (-k, k)]
    for j, l in enumerate(POULE):
        for i, q in enumerate(l):
            if q != '.': d[x-9+i, y-16-len(POULE)+j] = C[q]
# le sac de farine de l'atelier (validé : `meubles.SAC`), fermé : le col froncé, noué d'une corde ; c'est lui que la poulie monte
SAC_FERME = M.grille(('.....kkkkkkkkkk.....', '....kcdkedekdeek....', '....kbddedeeddek....', '.....kbcddedddk.....', '......krRrRrRk......', '.....kkaakaakkk.....', '....kbcdbdedcddk....', '...kbbcdccdeccddk...', '..kbbccdccddcddcck..', '..kbbcdccddeccddck..', '.kbbccdccdeecddcdck.', '.kbbcddccdeecddecdk.', '.kabccdccddeccdecdk.', 'kabbccdbccdecbcddcdk', 'kabbcccbccddcbcdddck', 'kabbbccbbcddcbccddck', 'kaabbbccbccccbbcccbk', 'kaaabbbbbbccccbbccbk', '.kaaabbbbbbbcccbbbk.', '..kkaaaaabbbbbbbkk..', '....kkkkkkkkkkkk....'), dict(zip('abcde', M.TOILE), r=(122, 74, 34, 255), R=(190, 136, 70, 255)))
BLES = [SL.botte(g) for g in range(4)]      # le blé coupé de l'atelier
@functools.lru_cache(None)
@usage('recolte')
def piece(stade=2, var=0):
    P = 'plaines'; w = 66+2*stade; x0, x1 = 38, 38+2*w; xc = (x0+x1)/2; h, B_ = 88, 41; D = 74; T_ = PAYS[P]['tissu']; to = stade == 3; s = 1 if var % 2 == 0 else -1
    a, b, z, h2, D2 = -EAU_+68, x0+2, 36, 54, 62; pe = []
    # l'aile, au-dessus de l'eau : sur ses poutres, deux larges fenêtres, chacune au milieu de sa travée ; au-dessus de la rive, une travée pleine (la lanterne du pont passe devant)
    p1, p2 = a+69, a+138; larges = [round((a+5+p1-2.5)/2), round((p1+p2)/2)]
    L = murs(a, b, h2, D2, P, stade, z=z, poteaux=(p1, p2))+toit(a, b, D2, z+h2, P, stade=stade)+[pave(q, q+5, -D2, 3.5, z-6, z, FONCE, 'uni', g=groupe(), dt=1) for q in range(a+2, b-6, 21)]+[pave(a-1, b, -2, 2.4, z-1, z+3, FONCE, g=groupe(), dt=1)]+[pave(q, q+5, -3, 2, 0, z-6, FONCE, axe='z', g=groupe(), dt=1) for q in (a+2, a+44, a+86, b-9)]
    m_ = (h2-9)/(b-p2-5); c_ = z+3.4-m_*(p2+2.5); L.append(taille([(-m_, 0, 1, c_+2.5*math.hypot(1, m_)), (m_, 0, -1, -c_+2.5*math.hypot(1, m_)), (0, 1, 0, 1.3), (0, -1, 0, 0), (1, 0, 0, b-3), (-1, 0, 0, -p2-3), (0, 0, 1, z+h2-5), (0, 0, -1, -z-3)], FONCE, 'bois', groupe(), axe=(1/math.hypot(1, m_), 0, m_/math.hypot(1, m_)), dt=1))      # une écharpe de bois dans la travée pleine
    for x in larges: L += fenetre(x, z+21, h=15, stade=stade, T=T_, torchis=to, forme='large')+jardiniere(x, z+23, w=31)
    # le corps, d'aplomb : la porte sous la poulie, au milieu ; de chaque côté une travée, sa fenêtre du haut juste au-dessus de celle du bas (ou de la pancarte)
    milieux = [round(xc-16-2.5-(xc-x0-16-7.5)/2), round(xc+16+2.5+(xc-x0-16-7.5)/2)]; o, e = milieux[::s][1], milieux[::s][0]
    L += (murs(x0, x1, h, D, P, stade, poteaux=(xc-16, xc+16), bas=B_) if to else murs(x0, x1, B_, D, P, stade, sauf=[(xc, 14)], poteaux=())+murs(x0, x1, h-B_, D, P, stade, z=B_, poteaux=(xc-16, xc+16)))+pignon(x0, x1, D, h, P, stade=stade)+porte(xc, w=26, h=34, stade=stade, double=True)+trappe(xc, h+7)
    haut = L[-1].get('haut_') or 0; L += fenetre(o, 14, h=15, stade=stade, T=T_)+jardiniere(o, 16)+sum((fenetre(x, 56, h=15, stade=stade, T=T_, torchis=to) for x in milieux), [])
    L += [pave(xc-2.5, xc+2.5, 0, 10, h+34, h+39, FONCE, g=groupe(), dt=1)]
    # la rive gauche : la pile de pierre où tourne l'arbre de la roue
    L += [pave(-EAU_-36, -EAU_-9, Y_ROUE-13, Y_ROUE+13, 0, Z_ROUE+14, SOMBRE, 'maconne', h=7, l=15, g=groupe(), dt=1), pave(-EAU_-38, -EAU_-7, Y_ROUE-15, Y_ROUE+15, Z_ROUE+14, Z_ROUE+18, VERTE, 'maconne', h=15, l=16, g=groupe(), dt=1), pave(-EAU_-38, -EAU_-7, Y_ROUE-15, Y_ROUE+15, 0, 6, VERTE, 'uni', g=groupe(), dt=0), rondin(-EAU_-9, a+2, Y_ROUE, Z_ROUE, 4.2, FONCE, 'bois', g=groupe())]      # toute sur la berge, jamais dans l'eau (R, 28/12)
    def f(im, ox, oy):
        d = im.load()
        for j in range(oy-z-6, oy-3):      # sous l'aile, l'eau est à l'ombre
            for i in range(ox+a-10, ox-0):
                if d[i, j][3] == 0: d[i, j] = (0, 0, 0, 92)
        tambour(im, ox+X_ROUE, oy+Y_ROUE-Z_ROUE); d = im.load(); D_ = round(R_ROUE*math.sqrt(2)); Y = oy+Y_ROUE-Z_ROUE+D_
        for i in range(-L_ROUE//2-7, L_ROUE//2+8):      # elle brasse l'eau : une ligne d'écume au pied
            k = (i*37+11) % 7
            for j in range(-3-(k > 3)*2, 2+k % 3): d[ox+X_ROUE+i, Y+j] = (EAU[4] if j < -1 or (i+j) % 3 == 0 else EAU[3])
        for i, j in ((-18, -10), (-6, -13), (9, -11), (20, -8), (-27, -6), (27, -5)): d[ox+X_ROUE+i, Y+j] = d[ox+X_ROUE+i+1, Y+j] = EAU[4]
        cx, cy = round(ox+xc), oy-h-34+10      # la corde de la poulie, et le sac qui monte
        for j in range(0, 42): d[cx, cy+j-2] = (176, 144, 84, 255); d[cx-1, cy+j-2] = N; d[cx+1, cy+j-2] = N
        SL.colle(im, cx, cy+57, SAC_FERME); affiche(e, 12, 'epi')(im, ox, oy); SL.tas(im, round(ox+(x1+16 if var % 2 == 0 else x1+24)), oy+(15 if var % 2 == 0 else 3), BLES, (2, 1))      # le blé qui attend d'être moulu, toujours à droite : à gauche, il touchait le pont (R, 28/12) (la vieille meule contre le mur : « super moche », R, 28/12)
        for dx, dy in ((5, 3), (20, 11)): SL.pose_ombre(im, round(ox+(x0+dx if var % 2 == 0 else x1-dx)), oy+dy, M.SAC, 20)
        for x in larges: fleurs(im, round(ox+x), oy-z-10, 31)
        fleurs(im, round(ox+o), oy-3, 21)
        poule(im, round(ox+xc), oy-round(haut_())-D-4)      # au bout du faîte, sur le ciel : au milieu du toit, on ne la lisait pas (R, 28/12)
    def haut_(): return max((q.get('haut_', 0) for q in L), default=0)
    return rends(L, 2*(EAU_+60), 370, bas=40, peint=[f])
CHOIX = {'1': (3, 0), '2': (1, 1), '3': (2, 0)}      # sur la grand-route, en pierre et en fer ; aux champs, en torchis ; chez les bûcherons, en moellons
def poser(s):
    """chaque moulin, contre le bord de son pont : l'aile s'y appuie"""
    for nom, k, X, Y, ux, uy, long, hw in s.lesponts:
        if not nom.startswith('le moulin-pont'): continue
        im, ox, oy = piece(*CHOIX[nom[-1]]); s.image(im, round(X)+EAU_//2, round(Y-hw)-4, ox, oy)
if __name__ == '__main__':
    from PIL import Image
    I = [piece(s, v) for s, v in ((1, 1), (2, 0), (3, 1))]; o = Image.new('RGB', (sum(i[0].width for i in I)//2*2, 370), (60, 110, 50)); x = 0
    for i, ox, oy in I: ImageDraw.Draw(o).rectangle((x+ox-EAU_, 0, x+ox, 370), fill=(36, 112, 148)); o.paste(i, (x, 0), i); x += i.width
    o.save(sys.argv[1]); print(o.size)
