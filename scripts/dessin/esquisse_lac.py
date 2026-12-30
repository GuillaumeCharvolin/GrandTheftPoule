# ESQUISSE (30/12) : le lac et la cathédrale, montés sur des vues de la ville rendues à part (dossier S ; cath4 = cathedrale.dessine(False, -508, False)) ; à remplacer par le vrai plan
import sys; sys.dont_write_bytecode=True; sys.path.insert(0,'/home/user/GrandTheftPoule/scripts/dessin')
import cathedrale as Q
from cathedrale import *
from PIL import ImageDraw, ImageFont, ImageFilter
import protections as PR, copies as K, barques as BA
v=sys.argv[1]; S='/tmp/claude-0/s/817795955648/scratchpad/nuit/'
L=np.array(Image.open(S+'L0.png').convert('RGB')); HH,W=L.shape[:2]; H=640; C=1532; N=np.zeros((HH+H,W,3),np.uint8); N[:C]=L[:C]; N[C+H:]=L[C:]
Y,X=np.mgrid[:N.shape[0],:W]; tuile=lambda t,dx=0,dy=0: np.asarray(t)[...,:3][(Y+dy)%len(t),(X+dx)%len(t[0])]
tot=lambda nom: tuile(np.array(SO.matiere(nom)),7136,736)
z=(Y>=C)&(Y<C+H); G=tot('herbe').astype(float); q=L[1470:1530,1660:1720].reshape(-1,3); G=np.clip(G*(np.median(q,0)/np.median(G.reshape(-1,3),0)),0,255).astype(np.uint8); N[z]=G[z]
def M_(*P): m=Image.new('L',(W,N.shape[0]),0); [ImageDraw.Draw(m).polygon(p,fill=255) for p in P]; return m
def gr(M,r):
    for ax in (0,1):
        c=np.cumsum(M.astype(np.int32),ax); c=np.concatenate([np.zeros_like(c.take([0],ax)),c],ax); n=M.shape[ax]; i=np.arange(n); M=(c.take(np.minimum(n,i+r+1),ax)-c.take(np.maximum(0,i-r),ax))>0
    return M
def lisse(m,r): return np.array(m.filter(ImageFilter.GaussianBlur(r)))>127
FX,FY=864,2036; t=L[2325:2450,618:720]; T_=np.concatenate([t,t[::-1]],0); T_=np.concatenate([T_,T_[:,::-1]],1); R=tuile(T_,-90,-C)
def route(M,zone): M=M&zone; b=gr(M,3)&~M&zone; N[b]=(74,60,40); N[M]=R[M]
eper=v=='b'
def rue(ep):      # la rue, rangée par rangée, puis le bout qui mène à la maison du pont
    ys=np.arange(N.shape[0]); g=np.interp(ys,[C-9,C+25,C+190,FY-40,C+H-130,C+H,C+H+40],[82,80,22,20,24,80,82]); d_=np.interp(ys,[C-9,C+25,C+190,FY-40,C+H-130,C+H,C+H+40],[212,206,142,140,144,206,212]); m=(X>g[:,None])&(X<d_[:,None])
    if ep: m|=np.array(M_([(100,FY+24),(236,FY+24),(236,FY+74),(100,FY+74)]).filter(ImageFilter.GaussianBlur(3)))>127
    return m
r=rue(v in 'bc'); route(r,z); r=rue(v=='b')[:,::-1]; route(r,z)
# le lac : rond et naturel
an=[(306,1300),(306,1500),(252,1580),(196,1680),(172,1790),(172,1900),(180,2000),(180,FY+70),(222,FY+136),(306,1584+H),(306,1700+H)]
m=lisse(M_(an+[(W-x,y) for x,y in an[::-1]]),16); bosse=np.zeros_like(m); 
if v!='a': bosse=np.hypot((X-236)/34,(Y-1850)/60)<1; bosse|=bosse[:,::-1]
nord=np.array(M_([(462,1300),(462,1488),(590,1554),(1138,1554),(1266,1488),(1266,1300)]))>0
E=tot('eau'); M=m&~nord&(Y>=1470)&(Y<1586+H); b=gr(M,5)&~M&(Y>=1492)&(Y<1566+H)&~((Y<C)&(np.abs(X-864)<405)); N[b]=(92,62,36); k=b&~gr(M,4); N[k]=(40,28,18)
u=M&(Y>=1500)&~((Y<C)&(np.abs(X-864)<420)); N[u]=E[u]; h=u&np.roll(nord,7,0)&(Y>1540); N[h]=(N[h]*.6).astype(np.uint8)
tri=(np.array(M_([(440,1480+H),(864,1712+H),(1288,1480+H)]))>0)&(Y>=C+H); N[tri]=E[tri]
A=Image.fromarray(N).convert('RGBA'); im_=lambda q: q if isinstance(q,Image.Image) else Image.fromarray(np.asarray(q[0] if isinstance(q,tuple) else q).astype(np.uint8))
def put(q,x,y): q=im_(q).convert('RGBA'); A.alpha_composite(q,(round(FX+x-q.width/2),round(FY+y-q.height)))
def B(L,x=0,y=0,peint=(),l=460,h=520): im,ox,oy=rend(L,l,h,peint=list(peint)); A.alpha_composite(ombre_nue(im),(round(FX+x-ox),round(FY+y-oy)))
# la plateforme
SOL=L[1460:1488,560:740]; FR=L[1490:1530,562:1170]
def plate(P,ep=24,bande=True):
    """un quai de pierre taillée à coins coupés : le dallage de l'esplanade, son bord clair et bleu, sa face dans l'eau"""
    global A; a=np.array(A); T=np.array(M_([(FX+x,FY+y) for x,y in P]))>0; o=np.roll(T,(ep+22,6),(0,1))&~T; a[o,:3]=(a[o,:3]*.62).astype(np.uint8)
    f=rend([pave(-300,300,-4,0,0,ep,CREME,'maconne',h=8,l=27,g=groupe(),dt=1)],700,200); F=np.array(f[0])[f[2]-ep:f[2],f[1]-290:f[1]+290,:3]
    for x in np.nonzero(T.any(0))[0]:
        y=np.nonzero(T[:,x])[0].max()+1; a[y:y+ep,x,:3]=F[:, x%580]; a[y+ep:y+ep+2,x,:3]=(0,0,0)
    s=tuile(np.array(L[1437:1489,1000:1100]),-FX+70,-FY); ys,xs=np.nonzero(T); bx=(slice(ys.min()-40,ys.max()+41),slice(xs.min()-40,xs.max()+41)); mn_={};
    def mn(r):
        if r not in mn_: o_=np.zeros_like(T); o_[bx]=~gr(~T[bx],r); mn_[r]=o_
        return mn_[r]
    a[T,:3]=s[T]
    for r0,c in ((0,(0,0,0)),(1,(188,200,214)),(9,(20,24,44)),(10,(52,70,122)),(24,(20,24,44)),(25,(188,200,214)),(29,(90,100,118))):
        w=mn(r0)&~mn(r0+1) if r0 in (0,9,24,29) else mn(r0)&~mn({1:9,10:24,25:29}[r0]); a[w,:3]=c
    w=mn(11)&~mn(23); Z=(np.abs((X-FX)%24-12)/12*12); bas=np.zeros((N.shape[0],W),int); col=T.any(0); yb=np.where(col,N.shape[0]-np.argmax(T[::-1],0),0); d=yb[None]-Y; tr=w&(d>=11)&(d<24)&(np.abs(X-FX)<max(x for x,y in P if y==max(q[1] for q in P))-10)&((d-11)<12-Z); a[tr,:3]=(188,200,214)
    A=Image.fromarray(a)
def maison(s,x,y,w=36,h=74,D=56,sens=True):
    """la petite maison du pont : on y entre, on ressort de l'autre côté du lac"""
    p=1.05; sm=h+p*w; g_=groupe(); L_=[mur(-w,w,-D,0,0,h,g=g_),pave(-w-1.6,w+1.6,-D,3,0,11,CREME,'maconne',h=11,l=21,g=groupe(),dt=0)]+chaine(-w,w,0,11,h)+[taille([(p,0,1,sm),(-p,0,1,sm),(0,1,0,0),(0,-1,0,4),(0,0,-1,-h)],SOMBRE,'maconne',g_,dt=1,h=7,l=19,x0=-w)]+CH.dorer(pignon(-w,w,D,h,'roi_m',0,p=p,e=6,dx=6,mur=False,stade=3))+CH.boule(0,4,sm+9)
    L_+=pose_tampon(RP.arche(38,52,'vantaux',None,'montagnes',ep=8,k=.9),0,0,0,4)+pose_tampon(CH.sceau(),0,h-2,0,3); B(L_,x,y)
def pont_bas(x0,x1,y,n):      # un pont couvert de pierre : ses arches dans l'eau, sa galerie allumée
    B(MR.pont_(x0,x1,0,40,50,n=n)+MR.galerie_(x0,x1,0,40,50,h=34),0,y+ZI,l=1700)
def pont_bois(x0,x1,y):
    """un pont couvert de charpente : on voit les gens passer entre les poteaux"""
    L_=[]; D=40; g=groupe(); n=max(2,round((x1-x0)/30)); e=(x1-x0)/n
    for i in range(n+1): L_+=[pave(x0+i*e-3,x0+i*e+3,q-3,q+3,0,34,FONCE,'bois',axe='z',g=groupe(),dt=1) for q in (-D+4,-3)]
    L_+=[pave(x0,x1,-D,0,30,37,CHENE,'bois',g=groupe(),dt=1),pave(x0,x1,-D+1,-D+4,37,50,CHENE,'bois',g=groupe(),dt=1)]
    for i in range(n+1): L_+=[pave(x0+i*e-2.5,x0+i*e+2.5,q-2.5,q+2.5,37,84,FONCE,'bois',axe='z',g=groupe(),dt=1) for q in (-D+4,-3)]
    L_+=[pave(x0,x1,-4,-1,z_,z_+3,CHENE,'bois',g=groupe(),dt=1) for z_ in (42,49)]+[pave(x0,x1,-5,0,79,84,FONCE,'bois',g=groupe(),dt=1)]+CH.dorer(toit(x0-3,x1+3,D+4,84,'roi_m',2,p=.8,stade=3)); B(L_,0,y+ZI,l=1700)
def tour_rive(s,x,y,h=222):
    def f(im,ox,oy): RP.sur_rond(im,ox,oy,0,0,36,0,0,RP.arche(40,54,'vantaux',None,'montagnes',ep=8,k=.9),.62)
    B(ronde_(36,h,70),x,y,[etages(36,h,0),f,lambda im,ox,oy: RP.sur_rond(im,ox,oy,0,0,36,0,88,Image.fromarray(np.asarray(T.FO.etendard('montagnes',46)).astype(np.uint8)))])
def cath(n='cath2'): c=Image.open(S+n+'.png'); x,y=map(int,c.text['pied'].split(',')); A.alpha_composite(c.convert('RGBA'),(FX-x,FY-y))
def roche(q,x,y): im,cx,cy=roc_(q); A.alpha_composite(im,(round(FX+x-cx),round(FY+y-cy)))
def barque(x,y,s='s'):
    q=BA.barque(s,1); i=im_(q[0] if isinstance(q,tuple) else q).convert('RGBA'); A.alpha_composite(i,(round(FX+x-i.width/2),round(FY+y-i.height)))
def garde(*L_): [put(PR.porte('garde','montagnes',d,3),x,y) for x,y,d in L_]
def marches(w,y,n): put(RP.marches(w,n,'montagnes'),0,y)
statue=lambda: Image.fromarray(np.dstack([L[1552:1627,830:898],np.full((75,68),255,np.uint8)]))
def ourse(x,y):
    a=np.array(statue()); g=(a[...,1].astype(int)>a[...,0]+18)&(a[...,1].astype(int)>a[...,2]+12); f=Image.fromarray((g*255).astype(np.uint8)); ImageDraw.Draw(p:=Image.fromarray((~g*255).astype(np.uint8)).copy()); w=np.zeros(g.shape,bool); st=[(0,i) for i in range(68)]+[(i,0) for i in range(75)]+[(i,67) for i in range(75)]+[(74,i) for i in range(68)]
    while st:
        i,j=st.pop()
        if 0<=i<75 and 0<=j<68 and g[i,j] and not w[i,j]: w[i,j]=1; st+=[(i+1,j),(i-1,j),(i,j+1),(i,j-1)]
    a[w]=0; put(Image.fromarray(a),x,y)
if v=='a':
    QUAI=[(-506,-236),(470,-236),(540,-172),(540,16),(432,110),(-468,110),(-576,16),(-576,-172)]; DC=36
    RH=15
    DE_=rend([pave(-7,7,-9,0,0,RH+7,CREME,'uni',g=groupe(),dt=1),pave(-8,8,-10,1,RH+7,RH+11,CREME,'uni',g=groupe(),dt=1)],60,80)
    def des(P):
        for x,y in P: A.alpha_composite(DE_[0],(round(FX+x-DE_[1]),round(FY+y-DE_[2])))
    plate([*QUAI])
    xp,l=-262,86; y0,y1=1531,FY-226; x0,x1=FX+xp-l,FX+xp+l; a=np.array(A)
    piles=[y0+70,y0+176]; o=np.zeros(a.shape[:2],bool); o[y0:y1,x0:x1]=1
    for p in piles:      # les piles : de petits becs de pierre qui sortent dans l'eau
        for q in (-1,1): c=x0 if q<0 else x1; o|=(np.abs(Y-p)+np.abs(X-c)*1.2<30)
    om=np.roll(o,(14,18),(0,1))&~o&(Y>1552)&(Y<y1); a[om,:3]=(a[om,:3]*.62).astype(np.uint8); a[o,:3]=(150,162,178); e=o&~(~gr(~o,1)); a[e&(Y>y0),:3]=0
    D_=tuile(np.array(L[1437:1489,1000:1100]),-x0,0); a[y0:y1,x0+15:x1-15,:3]=D_[y0:y1,x0+15:x1-15]
    lz=L[1328:1424,641:738]; cx=(x0+x1)//2
    for p in range(y0+22,y1-96,104): a[p:p+96,cx-48:cx+49,:3]=lz
    for q in (0,1):
        k=x0 if q==0 else x1-15; a[y0:y1,k:k+15,:3]=(188,200,214); a[y0:y1,k+(11 if q==0 else 1):k+(14 if q==0 else 4),:3]=(120,132,150); a[y0:y1,[k,k+14],:3]=0; a[y0:y1:24,k:k+15,:3]=(70,80,98)
        k=x0+15 if q==0 else x1-20; a[y0:y1,k:k+5,:3]=(52,70,122); a[y0:y1,k+(5 if q==0 else -1),:3]=(20,24,44)
    a[y0-24:y0+8,x0:x1,:3]=(188,200,214); a[y0-24:y0+8,[x0,x1-1],:3]=0; a[y0-24:y0+8,x0+15:x1-15,:3]=D_[y0-24:y0+8,x0+15:x1-15]; a[[y0-25,y0+8],x0:x1,:3]=(20,24,44); a[y0-24:y0-20,x0:x1,:3]=(188,200,214)
    A=Image.fromarray(a)
    pr=rend([pave(-7,8,-9,0,0,RH,CREME,'uni',g=groupe(),dt=1)],60,80); ys=list(range(y0+14,y1-6,46))
    b=np.array(A)
    for k in (x0,x1-15): b[y0-10:y1-RH,k:k+15,:3]=(206,216,228); b[y0-10:y1-RH,[k,k+14],:3]=0; b[y0-10:y1-RH,k+(11 if k==x0 else 2):k+(13 if k==x0 else 4),:3]=(150,162,180)
    A=Image.fromarray(b); des([(q*(l-7)+xp,y-FY) for y in ys for q in (-1,1)])
    for p in piles: [put(K.feu(),xp+q*(l+3),p-FY+16) for q in (-1,1)]
    # la porte du pont : un mur bas entre l'armurerie et la cathédrale, il ne cache pas le pont
    def porte_(im,ox,oy): pass
    B([pave(-134,128,-22,0,0,84,SOMBRE,'maconne',h=7,l=19,g=groupe(),dt=1),pave(-134,128,-22,3,0,12,CREME,'maconne',h=12,l=25,g=groupe(),dt=1)]+RP.crenele(-134,128,0,84,CREME)+pose_tampon(RP.arche(104,64,'ombre','haute','montagnes',ep=10,k=.5),0,0,0,5)+pose_tampon(CH.sceau(),0,66,0,3) ,xp,-140)
    FX+=DC; cath('cath4'); FX-=DC
    for s_ in (-1,1): B(ronde_(20,112,42),xp+s_*76,-134,[etages(20,112,0)])
    FX+=DC; marches(150,156,5); FX-=DC
    for x in (-68,68): put(K.feu(),DC+x,26)
    for x in (-290,290): ourse(DC+x,84)
    for x in (-486,452): put(K.feu(),x,50)
    barque(-634,96); barque(612,150); barque(DC+170,306); garde((-64,40,'S'),(136,40,'S'),(-300,-84,'S'),(-224,-84,'S'),(-420,36,'S'),(366,40,'S'),(286,-196,'S'))
    if len(sys.argv)<3:
        g=lambda p,x,y,d: put(PR.porte('garde',p,d,3),xp+x,y)
        for x,y in ((-44,-330),(-14,-318),(18,-326),(48,-334),(-28,-280),(32,-276)): g('montagnes',x,y,'N')
        for x,y in ((-40,-380),(-8,-372),(24,-378),(50,-392),(-24,-428),(14,-422),(44,-440),(-46,-456),(4,-464)): g('plaines',x,y,'S')
if v=='b':      # le rocher : pas de quai, deux ponts en l'air
    rd=random.Random(5)
    for x in range(-500,520,44): roche((0,96,rd.choice((40,60,80)),rd.randint(0,5),0),x,-206+rd.randint(-8,8))
    for y in range(-190,60,34):
        for s in (-1,1): roche((0,rd.choice((90,110)),rd.choice((44,64,84)),rd.randint(0,5),0),s*(492+rd.randint(-14,14)),y)
    plate([(-470,-200),(480,-200),(480,20),(430,58),(-430,58),(-470,20)],bande=False)
    for s,x1 in ((-1,360),(1,430)): a,b=sorted((s*x1,s*662)); B(MR.pont_(a,b,0,26,150,n=3 if s<0 else 2)+MR.galerie_(a,b,0,26,150,h=34),0,-40+ZI,l=1700)
    cath()
    for s in (-1,1): tour_rive(s,s*672,20)
    for i,x in enumerate(range(-470,500,46)):
        if abs(x)>96: roche((0,rd.choice((70,90,104)),rd.choice((22,30,38)),rd.randint(0,5),0),x+rd.randint(-8,8),92+rd.randint(-6,10))
    for s in (-1,1):
        for y in (0,34,62): roche((0,rd.choice((90,110)),rd.choice((40,56)),rd.randint(0,5),0),s*(498-y*.3),y+6)
    marches(130,116,5)
    for x in (-68,68): put(K.feu(),x,26)
    barque(0,276); garde((-40,52,'S'),(40,52,'S'),(-330,34,'S'),(300,30,'S'),(-672,70,'S'),(672,70,'S'),(250,-196,'S'))
if v=='c':      # la forteresse du lac
    plate([(-470,-236),(470,-236),(548,-170),(548,40),(470,104),(-470,104),(-548,40),(-548,-170)])
    for s in (-1,1): B(ronde_(26,120,50),s*476,-176,[etages(26,120,0)])
    cath()
    pont_bois(-664,-540,24); maison(-1,-664,40); ourse(640,20)
    for s in (-1,1):
        a,b=sorted((s*96,s*462)); B([pave(a,b,-9,0,0,46,SOMBRE,'maconne',h=7,l=19,g=groupe(),dt=1),pave(a,b,-9,3,0,12,CREME,'maconne',h=12,l=25,g=groupe(),dt=1)]+RP.crenele(a,b,0,46,CREME),0,104+ZI,l=1100)
        B(ronde_(26,112,50),s*486,96+ZI,[etages(26,112,0)]); B(ronde_(24,104,48),s*98,104+ZI,[etages(24,104,0)])
    marches(120,152,5)
    barque(-190,292); barque(210,286); garde((-330,40,'S'),(300,40,'S'),(-664,62,'S'),(-600,22,'E'),(-50,92,'S'),(50,92,'S'),(250,-196,'S'))
A.save(S+f'L_{v}.png'); A.crop((0,1400,1728,2560)).convert('RGB').save(S+f'esquisse-lac-{v}.png')
