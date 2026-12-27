"""Le détecteur de « slop » : pixels isolés, damiers et rayures d'un pixel, traits noirs cassés. python3 scripts/dessin/slop.py [--images dossier] image.png... ; un compte par 1000 px, et (--images) l'image grise avec, en rose, ce qui cloche. L'eau, les planches et les marches comptent comme des rayures. Paquets noirs : des carrés de 3 × 3 tout noirs ; aplats cernés : plus de 6 pixels d'une seule couleur dans un cadre noir (R, 27/12) ; leur taille et leur place sont écrites : comparer une vue à elle-même, avant et après."""
import os, sys
import numpy as np
from PIL import Image
def aplats(c, mini=7):
    """les zones d'une seule couleur, cernées de noir de tous les côtés, de plus de 6 pixels : [(taille, x, y)]"""
    h,w=c.shape; ch=np.ones((h,w),bool); ch[:,1:]=c[:,1:]!=c[:,:-1]; ids=np.cumsum(ch.ravel()).reshape(h,w)-1; n=ids[-1,-1]+1; pere=np.arange(n)
    m=(c[1:]==c[:-1])&(c[1:]!=0); a,b=ids[:-1][m],ids[1:][m]; k=np.unique(a.astype(np.int64)*n+b); a,b=k//n,k%n
    for _ in range(200):      # chaque morceau prend le plus petit numéro de ses voisins
        q=pere.copy(); np.minimum.at(q,a,pere[b]); np.minimum.at(q,b,pere[a]); q=q[q]
        if (q==pere).all(): break
        pere=q
    z=pere[ids]; bon=np.ones(n,bool); bon[np.unique(z[c==0])]=False
    for v,o in (((slice(1,None),slice(None)),(slice(None,-1),slice(None))),((slice(None),slice(1,None)),(slice(None),slice(None,-1)))):
        for x,y in ((v,o),(o,v)): bon[np.unique(z[x][(z[x]!=z[y])&(c[y]!=0)])]=False
    t=np.bincount(z.ravel(),minlength=n); L=[]; ys,xs=np.unravel_index(np.unique(z.ravel(),return_index=True)[1],(h,w))
    for y,x in zip(ys,xs):
        i=z[y,x]
        if bon[i] and t[i]>=mini: L.append((int(t[i]),int(x),int(y)))
    return sorted(L)[::-1]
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
    global PAQUETS, APLATS; n0=np.pad(c==0,1); PAQUETS=np.all([n0[1+a:n0.shape[0]-1+a,1+b:n0.shape[1]-1+b] for a in (-1,0,1) for b in (-1,0,1)],0); APLATS=aplats(c)
    noir=c==0; nn=np.sum([v(*k)==0 for k in d8],0); casse=noir&(nn==0)
    return seul,dam,ray,casse
if __name__ == '__main__':
    v = sys.argv[1:]; ou = v.pop(1) if v[:1] == ['--images'] else None; v = v[1:] if ou else v
    for f in v:
        n = os.path.basename(f)[:-4]; im = Image.open(f); a, b, r, k = defauts(im); T = a.size/1000
        print(f"{n:18} seuls {a.sum()/T:6.2f}  damiers {b.sum()/T:6.2f}  rayures {r.sum()/T:6.2f}  noirs seuls {k.sum()/T:6.2f}  paquets noirs {PAQUETS.sum()/T:6.2f}  aplats cernés {len(APLATS):4}", APLATS[:4])
        if ou: g = np.asarray(im.convert('L').convert('RGB'))//2; g = g.copy(); g[a|b|r] = (255, 60, 220); g[k] = (255, 255, 0); Image.fromarray(g).save(os.path.join(ou, 'slop-'+n+'.png'))
