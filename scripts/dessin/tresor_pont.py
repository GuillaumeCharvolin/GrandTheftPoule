"""Le trésor-pont des montagnes, ESQUISSE (30/12, à juger) : un trésor bâti sur ses arches au-dessus de la rivière. python3 tresor_pont.py <png> (son pied est dans le texte `pied`)"""
import sys; sys.dont_write_bytecode=True; import os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import trone as T
from trone import *
import sols as SO, copies_mur as CM, poule_d_or as PO, reserve as RE
TR=module('tresor','montagnes',S_=SOMBRE,C_=CREME)
Z=120
def corps(signe,w=92,h=158,D=120):
    p=.95; s=h+p*w; g_=groupe(); L=[mur(-w,w,-D,0,0,h,g=g_),pave(-w-1.6,w+1.6,-D,3,0,14,CREME,'maconne',h=14,l=25,g=groupe(),dt=0)]+chaine(-w,w,0,14,h)
    L+=[taille([(p,0,1,s),(-p,0,1,s),(0,1,0,0),(0,-1,0,4),(0,0,-1,-h)],SOMBRE,'maconne',g_,dt=1,h=7,l=19,x0=-w)]+CH.dorer(pignon(-w,w,D,h,'roi_m',0,p=p,e=8,dx=8,mur=False,stade=3))+CH.boule(0,4,s+14)
    L+=pose_tampon(RP.arche(88,96,'vantaux','haute','montagnes',ep=12,k=.8),0,0,0,4)+pose_tampon(verriere(19,44,5),0,150,0)
    for x in (-60,60): L+=pose_tampon(verriere(13,30,4),x,122,0)
    def f(im,ox,oy): CM.accroche(im,ox,oy-112,signe)
    return L,f
def tablier(w=172,D=176):
    L=[pave(-w,w,-D,0,0,Z,SOMBRE,'maconne',g=groupe(),dt=1,h=7,l=19),pave(-w,w,0,2,Z-14,Z-8,CREME,'maconne',h=6,l=23,g=groupe(),dt=1)]+RP.crenele(-w,w,0,Z,CREME)
    for x in (-104,0,104):
        a=np.array(RP.arche(82,74,'ombre',None,'montagnes',ep=10,k=.8)); H_,W_=a.shape[:2]; Y,X=np.mgrid[:H_,:W_]; d=(np.abs(X-W_/2+.5)<41)&(Y>=H_-30); e=np.array(SO.matiere('eau'))[...,:3]; k=np.clip((Y-H_+30)/30,.3,1)[...,None]; a[d,:3]=(e[Y%256,X%256]*k)[d]; a[d,3]=255; L+=pose_tampon(a,x,0,0,4)
    for x in (-156,-52,52,156): L+=RP.contrefort(x,0,58,CREME,CREME,l=18,e=12)
    a,b,c,d_=-128,128,-62,-12; L+=[pave(a-4,b+4,c-4,d_+4,Z,Z+2.5,CREME,'bord',g=groupe(),dt=1),pave(a,b,c,d_,Z+2.5,Z+2.8,TR.HERBE_,'uni',g=groupe(),dt=-1)]
    return L,lambda im,ox,oy: TR.jardin(im,ox,oy,a,b,c,d_,Z+3,True)
def centrale(r=60,h=250,t=128):
    def f(im,ox,oy):
        CH.colombage(im,ox,oy,0,0,r+3,h-34,h,postes=(-78,-52,-26,0,26,52,78))
        for a in (-39,-13,13,39): RP.sur_rond(im,ox,oy,0,0,r+3,a,h-29,MR.fenetre_bois(13,17))
        RP.sur_rond(im,ox,oy,0,0,r,0,Z+0,RP.arche(38,44,'vantaux',None,'montagnes',ep=7,k=.8),.62)
        RP.sur_rond(im,ox,oy,0,0,r,0,Z+54,verriere(19,34,5),.62)
        for a in (-38,38): T.sur_flanc(im,ox,oy,r,r*math.sin(math.radians(a)),Z+36,verriere(11,32,4),.62)
        CH.gonfanon(im,ox,oy-round(h+t)-6)
    return ronde_(r,h,t),f
W,H=1000,640; I=Image.new('RGBA',(W,H)); OX,OY=500,590; C=[]
def b(t,x,y): im,ox,oy=t; I.alpha_composite(ombre_nue(im),(round(OX+x-ox),round(OY+y-oy)))
def R(L,f,l=300,h=560): return rend(L,l,h,peint=f if isinstance(f,list) else [f])
L,f=centrale(); 
L2,f2=tablier(); 
for s in (-1,1): b(R(ronde_(24,322,58),etages(24,322,46)),s*186,-120)
# l'ordre : la tour du milieu et ses galeries, le tablier, les corps des rives
b(R(L2,[lambda im,ox,oy:None],460,360),0,0)
b(R(L,f,300,600),0,-118)
for s in (-1,1): b(rend(MR.pont_(54,170,0,24,196,n=2)+MR.galerie_(54,170,0,24,196,vu=(60,160)),460,360) if s>0 else (lambda q:(q[0].transpose(Image.FLIP_LEFT_RIGHT),q[0].width-q[1],q[2]))(rend(MR.pont_(54,170,0,24,196,n=2)+MR.galerie_(54,170,0,24,196,vu=(60,160)),460,360)),0,-124)
for s in (-1,1): b(R(ronde_(24,322,58),etages(24,322,46)),s*186,-120)
g=R(L2,f2,460,360); m=np.array(g[0]); m[:g[2]-Z-78]=0; b((Image.fromarray(m),g[1],g[2]),0,0)
for s,q in ((-1,'coffre'),(1,'epee')):
    b(R(ronde_(30,236,64),etages(30,236,46)),s*372,-40); L3,f3=corps(q); b(R(L3,f3,300,460),s*264,0); b(R(ronde_(28,262,62),etages(28,262,46)),s*168,2)
from PIL import PngImagePlugin as PP
B=I.getbbox(); t=PP.PngInfo(); t.add_text('pied',f'{OX-B[0]},{OY-B[1]}'); I.crop(B).save(sys.argv[1],pnginfo=t)
