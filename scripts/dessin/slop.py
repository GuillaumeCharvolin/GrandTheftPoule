"""Le détecteur de « slop » : pixels isolés, damiers et rayures d'un pixel, traits noirs cassés. python3 scripts/dessin/slop.py [--images dossier] image.png... ; un compte par 1000 px, et (--images) l'image grise avec, en rose, ce qui cloche. L'eau, les planches et les marches comptent comme des rayures : comparer une vue à elle-même, avant et après."""
import os, sys
import numpy as np
from PIL import Image
def defauts(im):
    A=np.asarray(im.convert('RGB')).astype(int); C=A[...,0]*65536+A[...,1]*256+A[...,2]; P=np.pad(C,2,mode='edge'); L=np.pad(A@np.array([3,6,1])/10,2,mode='edge')
    c=P[2:-2,2:-2]; v=lambda dy,dx,Q=P: Q[2+dy:Q.shape[0]-2+dy,2+dx:Q.shape[1]-2+dx]; l=v(0,0,L)
    n=[(0,1),(0,-1),(1,0),(-1,0)]; d8=n+[(1,1),(1,-1),(-1,1),(-1,-1)]
    fort=lambda dy,dx: np.abs(v(dy,dx,L)-l)>9
    seul=np.all([(v(*k)!=c)&fort(*k) for k in d8],0)
    # damier : mes 4 voisins sont d'une autre couleur, mes 4 diagonales de la mienne
    dam=(np.sum([(v(*k)!=c)&fort(*k) for k in n],0)>=4)&(np.sum([v(*k)==c for k in d8[4:]],0)>=3)
    # rayures : une ligne sur deux
    ray=np.zeros(c.shape,bool)
    for dy,dx in ((1,0),(0,1)):
        o=(v(dy,dx)!=c)&(v(-dy,-dx)!=c)&(v(2*dy,2*dx)==c)&(v(-2*dy,-2*dx)==c)&fort(dy,dx)&fort(-dy,-dx); ray|=o
    noir=c==0; nn=np.sum([v(*k)==0 for k in d8],0); casse=noir&(nn==0)
    return seul,dam,ray,casse
if __name__ == '__main__':
    v = sys.argv[1:]; ou = v.pop(1) if v[:1] == ['--images'] else None; v = v[1:] if ou else v
    for f in v:
        n = os.path.basename(f)[:-4]; im = Image.open(f); a, b, r, k = defauts(im); T = a.size/1000
        print(f"{n:18} seuls {a.sum()/T:6.2f}  damiers {b.sum()/T:6.2f}  rayures {r.sum()/T:6.2f}  noirs seuls {k.sum()/T:6.2f}")
        if ou: g = np.asarray(im.convert('L').convert('RGB'))//2; g = g.copy(); g[a|b|r] = (255, 60, 220); g[k] = (255, 255, 0); Image.fromarray(g).save(os.path.join(ou, 'slop-'+n+'.png'))
