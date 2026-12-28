"""Un essai de méthode : un bout de monde fait seulement de pièces dessinées une fois et posées droites. python3 essai_kit.py → art/kit/essai-muraille.png"""
import sys; sys.dont_write_bytecode = True
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import communes as CO, monde as M, plan as PL, fort as FO
from plan import P_
import porte34 as Q
from PIL import Image
from base import ombre
D = os.path.join(CO.D, '..', 'kit')
def muraille():
    CO.vide(); PL.R = [(3, 'a', P_('14.5,17.6 14.5,20 14.5,27'))]; PL.PLACES = [('la cour', 12.6, 17.5, 16.4, 19)]; T = [(11.6, 16.9), (17.4, 16.9), (17.4, 18), (18.7, 18), (18.7, 20.6), (17.1, 20.6), (17.1, 21.5), (11.9, 21.5), (11.9, 20.6), (10.3, 20.6), (10.3, 18), (11.6, 18)]
    PL.MURS = [('essai', T+T[:1], [(14.5, 21.5)], [])]; M.Coin.remparts = lambda s: None; M.relie(); PL.PASSAGES.clear(); PL.aimante_passages(); cadre = 9.4, 15.2, 19.6, 22.8
    c = M.lieu(*cadre, [('ysengrin_bonmarche', 14.5, 22.3, 'N'), ('hugo_ferrand', 14.24, 22.36, 'N'), ('agnes_rudebrise', 14.78, 22.36, 'N'), ('guillemette_sillon', 14.05, 18.95, 'O')]); q = lambda x, y: tuple(map(round, c.P(x, y)))
    px, y1 = q(14.5, 21.5); x0 = q(11.9, 0)[0]; FO.Fort([q(*a) for a in T], [(px, y1)], [(*q(12.6, 16.9), 'face'), (*q(15.9, 16.9), 'long')]).pose(c); c.bat('puits', *q(13.3, 18.6), 2, 'plaines')
    for i, x, y in (('thibaut_lagrille', px-60, y1-111), ('roland_grosbras', x0+110, y1-83)): c.mets(y1+3, lambda I, i=i, x=x, y=y: M.pose_(I, x, y, M.Q(i), 'S'))
    os.makedirs(D, exist_ok=True); im = c.rend().convert('RGB'); im.save(os.path.join(D, 'essai-muraille.png')); print(im.size)
def falaise():
    import kit_falaise as KF, sols
    CO.vide(); PL.R = [(2, 'b', P_('14.5,14.5 14.5,18.5 14.2,19.6 13.2,20.3 9,20.5')), (1, 'c', P_('17.3,12.5 17.3,18 17.6,19.4 19,20.6 21,20.9'))]; M.Coin.pousse = lambda s: None; M.Coin.bornes = lambda s: None; M.relie(); PL.PASSAGES.clear(); PL.aimante_passages(); cadre = 9.4, 14.4, 19.6, 22
    c = M.lieu(*cadre, [('ysengrin_bonmarche', 13.9, 19.9, 'O'), ('hugo_ferrand', 14.5, 17.2, 'S'), ('guillemette_sillon', 17.35, 16.9, 'S'), ('alan_comptoir', 12, 20.45, 'E')]); q = lambda x, y: tuple(map(round, c.P(x, y)))
    c.mets(-1000, lambda I: KF.butte(I, [q(*a) for a in ((10.6, 14.2), (12.4, 12), (16.6, 12), (18.6, 14), (18.9, 16.4), (17.6, 17.6), (15.2, 18), (12.6, 17.8), (10.7, 17.1), (10.2, 16))], g=2, escaliers=[(q(14.5, 0)[0], 122), (q(17.3, 0)[0], 64)], marche='1')); c.mets(-1000, lambda I: KF.butte(I, [q(*a) for a in ((15.4, 19.9), (16.4, 19.7), (17.1, 20.1), (17, 20.8), (16, 21), (15.2, 20.6))], g=1, h=56))
    [c.image(M.arbre_(k), *q(x, y), M.A.CX, M.A.SOL) for k, x, y in (('1a', 11.6, 16.2), ('1d', 12.7, 15.6), ('1e', 16.2, 16.1), ('2E', 18.1, 16.2), ('1a', 10, 19.7), ('2E', 18.6, 18.6), ('1d', 19, 21.7), ('1a', 12.4, 21.7), ('2E', 10.6, 21.6), ('1e', 16.2, 20.4))]; [c.bat('buisson', *q(x, y), 1, 'plaines', 0) for x, y in ((13.3, 17), (18.9, 19.4), (11.2, 19.4), (14.7, 21.4))]
    os.makedirs(D, exist_ok=True); im = c.rend().convert('RGB'); im.save(os.path.join(D, 'essai-falaise.png')); print(im.size)
def porte34(k, sortie, pays='montagnes'):
    """la porte de trois quarts entre deux murs, avec sa route et du monde ; k = 1 : elle regarde le sud-ouest, -1 : le sud-est"""
    s=FO.STYLE; EP=FO.EP
    CO.vide(); cx,cy=16,16; U=160; r=lambda *p: ' '.join(f'{cx+k*a:.2f},{cy+b:.2f}' for a,b in p)
    PL.R=[(3,'a',P_(r((-9,1.6),(-6,1.65),(-4,1.5),(-2.4,.95),(-1.2,.55),(-.6,.3),(0,0),(.6,-.3),(1.2,-.5),(2.4,-.75),(5,-.8),(9,-.8))))]; PL.PLACES=[]
    PL.MURS=[('essai',P_(f'{cx-k*.75},{cy-6} {cx-k*.75},{cy-.45} {cx+k*.75},{cy+.4} {cx+k*.75},{cy+8}'),[(cx,cy)],[])]; M.Coin.remparts=lambda z:None; M.Coin.bornes=lambda z:None; M.relie(); PL.PASSAGES.clear(); PL.aimante_passages()
    g=lambda q,a,b,v: (q, cx+k*a, cy+b, v if k>0 else v.replace('E','*').replace('O','E').replace('*','O'))
    c=M.lieu(cx-4.1,cy-2.55,cx+4.1,cy+2.55,[g('ysengrin_bonmarche',-2.2,.95,'E'),g('hugo_ferrand',-2.6,1.2,'E'),g('agnes_rudebrise',-.42,.33,'NE'),g('guillemette_sillon',1.9,-.6,'O')])
    x,y=map(round,c.P(cx,cy)); p=Q.Porte(k,pays); im=lambda q,I,u,v:c.mets(q,lambda K:K.alpha_composite(I.crop((max(0,-int(u)),max(0,-int(v)),I.width,I.height)),(max(0,int(u)),max(0,int(v)))))
    mx,my=p.ou(100,18); ox,oy=x-mx,y-my; pt=lambda a,b,z=0:(lambda q:(q[0]+ox,q[1]+oy))(p.ou(a,b,z)); La,Lb=pt(-20,20),pt(220,20)
    O=[]; c.mets(-999,lambda K:ombre(K,O))
    for X,q in (La,Lb): O.append([(X,q+22),(X-42,q+1),(X-94,q-33),(X-52,q-54),(X,q-20)])
    A,B=pt(0,20),pt(200,20); O.append([(A[0],A[1]),(B[0],B[1]),(B[0]-44,B[1]-40),(A[0]-44,A[1]-40)])
    c.mets(-900,lambda K:None); hN=La[1]-66+20; O.append([(La[0]-EP,-10),(La[0]-EP,La[1]),(La[0]-62,La[1]-30),(La[0]-62,-10)]); im(La[1]-60,FO.cote(s,hN+40),La[0]-EP,-40)
    F,Mu,Av=p.couches(); im(La[1]-30,F,ox,oy); im(pt(100,0)[1]+30,Mu,ox,oy); im(pt(100,0)[1]+31,Av,ox,oy)
    gx,gy=pt(74,22,Q.H_P); c.mets(pt(100,0)[1]+30.5,lambda K:M.pose_(K,gx,gy,M.Q('thibaut_lagrille'),'S'))
    y0=Lb[1]+20-66-11; h=c.h-y0+30; im(Lb[1]+40,Q.cote_dessous(h),Lb[0]-EP,y0); O.append([(Lb[0]-EP,Lb[1]),(Lb[0]-EP,c.h+9),(Lb[0]-62,c.h+9),(Lb[0]-62,Lb[1]-6)])
    c.rend().convert('RGB').save(sortie)
def portes34():
    d = os.path.join(CO.D, '..', 'kit'); a, b = (os.path.join(d, f'essai-porte34-{n}.png') for n in ('so', 'se')); porte34(1, a); porte34(-1, b)
if __name__ == '__main__': [globals()[n]() for n in sys.argv[1:] or ['muraille']]
