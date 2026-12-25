# Essai v0.4 (hors du jeu) : agrandit la maison du pack Tiny Farm RPG (largeur, profondeur, étages).
# Le pack n'est pas dans le dépôt (licence) : le décompresser dans x/ à côté de ce fichier.
from PIL import Image,ImageDraw
import random
b='x/Farm RPG FREE 16x16 - Tiny Asset Pack/'
o=lambda f:Image.open(b+f).convert('RGBA'); HO=o('Objects/House.png'); IN=o('Objects/Interior.png')
bb=lambda i:i.crop(i.getbbox()); base=HO.crop((0,0,80,96)); P=base.load(); M=90
def coupe():   # par rangée de tuiles : la ligne où le motif se répète le mieux tous les 12 px
    r={}
    for g in range(12):
        xs=[x for x in range(4,76) if (x-4)//6==g]; top=max(next(y for y in range(96) if P[x,y][3]) for x in xs); best=None
        for e in range(top+3,top+20):
            c=sum(abs(P[x,y][i]-P[x,y+12][i]) for x in xs for y in range(e-3,e+3) for i in range(3) if y+12<67)
            if best is None or c<best[0]: best=(c,e)
        r[g]=best[1]
    return r
COUPE=coupe()
def maison(n=0,prof=0,etages=1):
    """tout vient des pixels de l'artiste : n = largeur (+24 px), prof = profondeur du toit (+12 px), étages"""
    W,H=80+2*M,96+2*M+60; im=Image.new('RGBA',(W,H)); q=im.load()
    def roof(x,y):
        while x<10 and rl[0]>0: x+=12; y-=12; rl[0]-=1
        while x>69 and rl[0]>0: x-=12; y-=12; rl[0]-=1
        return x,y
    yE=64+12*n
    for y in range(41,58+12*n):
        s=P[40,41+(y-41)%7]
        for x in range(73-y,y+7): q[x+M,y+M]=s
    for y in range(6):
        for x in range(76-(58+12*n+y),58+12*n+y+4): q[x+M,58+12*n+y+M]=P[40,58+y]
    for x in range(-12*n+4,76+12*n):
        for y in range(3-12*prof,67+12*n):
            xx,yy,k=x,y,n
            while xx<10 and k: xx+=12;yy-=12;k-=1
            while xx>69 and k: xx-=12;yy-=12;k-=1
            if not(4<=xx<76): continue
            e=COUPE[(xx-4)//6] if not 35<=xx<=44 else 18
            for _ in range(prof):
                if yy<e: yy+=12
            if yy>=64 and 10<=xx<70:          # la planche de rive continue sous le raccord d'élargissement
                if k==n and not n or yy>=76: continue
                if k==0: continue
                xx+=12 if xx<40 else -12; yy-=12
                if not(10<=xx<70): continue
            if not 0<=yy<67: continue
            if 41<=yy<64 and 76-yy<=xx<=yy+3: continue
            c=P[xx,yy]
            if c[3]: q[x+M,y+M]=c
    # murs : poteaux, planches, poutre entre les étages
    yb=yE; xl,xr=10-12*n,69+12*n
    for et in range(etages):
        rows=list(range(64,89)) if et==etages-1 else list(range(64,83))+[58,59,60,61,62,63]
        for r in rows:
            for x in range(xl,xr+1):
                sx=x-xl+10 if x-xl<8 else 69-(xr-x) if xr-x<8 else 40
                if r<64: sx=40 if 1<=x-xl and x<xr else 10
                q[x+M,yb+M]=P[sx,r]
            yb+=1
    return im,yb      # yb = le sol, repère de la maison d'origine
def pose(im,i,cx,y): i=bb(i); im.alpha_composite(i,(int(cx+M+.5-i.width/2),y+M))
C=lambda *a:HO.crop(a)
FEN=C(80,7,96,22); FBL=C(80,31,96,48); FFL=C(96,31,111,48); RON=C(96,6,112,22); PORTE=C(127,2,144,27); MARCHE=C(111,40,128,51); CHEM=C(89,63,103,95)
def chem(im,cx,y): im.alpha_composite(bb(CHEM),(cx+M,y+M))
def ensemble(im,yb,e,xs,yy,k=FBL):
    for x in xs: pose(im,k,x,yy)
