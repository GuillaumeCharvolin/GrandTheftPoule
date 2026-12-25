# Essai v0.4 (hors du jeu) : découpe, répare et assemble les trois images de Retro Diffusion en château et port.
# Attend ../rd/2.png (ponton), 3.png (porte), 4.png (tour), fournies par l’utilisateur. La scène à jour est dans scene.py, qui lit ce fichier (sa partie 4 est l’ancien rangement à la main).
import runpy,random
from PIL import Image,ImageDraw
k=runpy.run_path('kitlib.py'); maison,pose_,M,HOp=k['maison'],k['pose'],k['M'],k['HO']; o,bb=k['o'],k['bb']
R_=lambda n:Image.open(f'../rd/{n}.png').convert('RGBA')
G,T,D=R_(3),R_(4),R_(2); K=(18,4,2,255)
# ---- 1. réparer
g=G.load()
for x,y in[(29,11),(53,11),(68,11),(80,11),(77,7),(33,84)]: g[x,y]=(0,0,0,0) if y<20 else g[x+1,y]
for y in range(26,66): g[6,y]=K; g[89,y]=K
def lisse(im):         # pixel isolé (aucun voisin proche en couleur) -> couleur majoritaire autour
    p=im.copy().load(); q=im.load(); d=lambda a,b:sum(abs(a[i]-b[i]) for i in range(3))
    for y in range(1,im.height-1):
        for x in range(1,im.width-1):
            if not p[x,y][3]: continue
            v=[p[x+a,y+c] for a in(-1,0,1) for c in(-1,0,1) if a or c]; v=[c for c in v if c[3]]
            if len(v)==8 and min(d(c,p[x,y]) for c in v)>70: q[x,y]=max(set(v),key=v.count)
lisse(G);lisse(T);lisse(D)
t=T.load(); TS=sorted({c for c in T.getdata() if c[3]},key=sum)
strip=T.copy()                       # garde le mur d'origine pour le chemin de ronde
for y in range(43,96):               # la tour seule : le côté droit refait d'après le gauche
    for x in range(62,96):
        c=t[87-x,y] if 87-x>=0 else (0,0,0,0)
        t[x,y]=c
for y in range(43):
    for x in range(72,96): t[x,y]=(0,0,0,0)
ro=sorted({c for c in T.crop((24,8,64,38)).getdata() if c[3] and c[0]-c[1]>70 and c[1]<c[0]*.56},key=sum)
CI=[(85,11,4,255),(126,33,13,255),(195,63,26,255),(214,98,38,255)]
def toitcol(c): i=ro.index(c); return CI[round(i*3/max(1,len(ro)-1))]
for y in range(96):
    for x in range(96):
        if t[x,y] in ro and y<45: t[x,y]=toitcol(t[x,y])
        elif t[x,y][3] and x>=56 and t[x,y] not in CI and sum(t[x,y])>150:   # le soleil vient de la gauche
            r_,g_,b_=t[x,y][:3]; t[x,y]=(int(r_*.86),int(g_*.82),int(b_*.84),255)
for x in range(48,64):                   # pan du toit à l'ombre
    for y in range(8,45):
        if t[x,y] in CI: t[x,y]=CI[max(0,CI.index(t[x,y])-1)]
TOUR=T.crop((16,1,72,94))
def haute(im,n):                     # tour plus haute : le motif des assises se répète
    p=im.load(); best=min((sum(abs(p[x,y][i]-p[x,y+h][i]) for x in range(10,46) for y in range(e-2,e+2) for i in range(3)),e,h) for h in range(12,18) for e in range(58,72) if e+h+2<90)
    _,e,h=best
    for _ in range(n):
        r=Image.new('RGBA',(im.width,im.height+h)); r.paste(im.crop((0,0,im.width,e+h)),(0,0)); r.paste(im.crop((0,e,im.width,im.height)),(0,e+h)); im=r
    return im
# ---- 2. des bandes qui se répètent
def bande(im,y0,y1,xa,xb,w,x0=None,per=None):
    p=im.load()
    if x0 is None:
        _,x0,per=min((sum(abs(p[a+j,y][i]-p[a+q+j,y][i]) for j in(-1,0,1) for y in range(y0,y1) for i in range(4))-q*4,a,q) for q in range(12,xb-xa-1) for a in range(xa+1,xb-q-1))
    r=Image.new('RGBA',(w,y1-y0)); m=im.crop((x0,y0,x0+per,y1))
    for x in range(0,w,per): r.paste(m,(x,0))
    return r
BR=[(26,32,8,89),(32,39,8,40),(39,46,8,27),(46,53,8,24)]
def briques(w,rangs):
    r=Image.new('RGBA',(w,sum(BR[i][1]-BR[i][0] for i in rangs))); y=0
    for i in rangs: b=bande(G,*BR[i],w); r.paste(b,(0,y)); y+=b.height
    return r
def mur(w,rangs=(0,1,2,3)):          # chemin de ronde (tour) + créneaux et corniche (porte) + briques
    b=briques(w,rangs); h=19+b.height; r=Image.new('RGBA',(w,16+h+1))
    r.alpha_composite(bande(strip,47,54,79,95,w,79,8),(0,0)); r.alpha_composite(bande(strip,54,62,72,95,w),(0,7)); d=ImageDraw.Draw(r); 
    r.paste(bande(strip,56,61,72,95,w),(0,15)); d.rectangle((0,20,w,22),fill=(200,150,96,255))
    c=bande(G,7,26,17,78,w,17,13); r.alpha_composite(c,(0,16)); r.paste(b,(0,35)); d.line((0,r.height-1,w,r.height-1),fill=K); d.line((0,r.height-2,w,r.height-2),fill=(110,72,48,255))
    return r
MER=strip.crop((78,47,86,55))
def cote(h):                         # mur de côté, vu de dessus
    f=bande(strip,56,61,72,95,h).rotate(90,expand=True); w=22; r=Image.new('RGBA',(w,h)); d=ImageDraw.Draw(r); d.rectangle((0,0,w-1,h),fill=(222,176,118,255))
    for y in range(0,h,9): d.line((5,y,w-6,y),fill=(192,132,80,255)); d.line((8+(y//9%2)*5,y,8+(y//9%2)*5,y+8),fill=(192,132,80,255))
    d.line((0,0,0,h),fill=K); d.line((w-1,0,w-1,h),fill=K)
    m=Image.new('RGBA',(8,9)); md=ImageDraw.Draw(m); md.rectangle((0,0,7,8),fill=K); md.rectangle((1,1,6,4),fill=(240,196,132,255)); md.rectangle((1,5,6,7),fill=(192,132,80,255))
    for y in range(2,h-8,12): r.alpha_composite(m,(0,y)); r.alpha_composite(m,(w-8,y))
    return r
# ---- 3. le logis : toit de Tiny Farm, murs de pierre
def logis():
    im,yb=maison(2,2,1); q=im.load(); cb=[(217,171,145),(247,219,198),(109,57,68)]; b=briques(150,(1,2,3,0,1,2,3,0,1,2,3)); B=b.load()
    y0=41+M
    for y in range(y0,yb+M):
        for x in range(im.width):
            if q[x,y][3] and q[x,y][:3] in cb: q[x,y]=B[(x-M+40)%150,(yb+M-1-y)*-1+b.height-1] 
    P2=k['PORTE']; im2=im
    for x in(32,47): pose_(im,P2,x,yb-23); pose_(im,k['MARCHE'],x,yb-1)
    for x in(6,74): pose_(im,k['FBL'],x,yb-21)
    pose_(im2,k['RON'],40,58)
    d=ImageDraw.Draw(im2); 
    return im2,yb
# ---- 4. la scène
SW,SH=520,520; YW=424
s=Image.new('RGBA',(SW,SH),(121,191,86,255)); sd=ImageDraw.Draw(s); R=random.Random(5)
for _ in range(120):
    x,y=R.randrange(SW),R.randrange(YW-20); c=(108,178,77,255); sd.line((x,y,x,y+1),fill=c); sd.point([(x+2,y+1),(x-2,y+1)],fill=c)
sd.rectangle((0,YW-12,SW,SH),fill=(58,128,190,255)); sd.rectangle((0,YW-12,SW,YW+7),fill=(47,104,166,255))
for _ in range(60):
    x,y=R.randrange(SW),R.randrange(YW+12,SH); w=R.choice((4,6,8)); sd.line((x,y,x+w,y),fill=(104,172,220,255)); sd.line((x+2,y+1,x+w-2,y+1),fill=(47,104,166,255))
gr=o('Tileset/Tileset Grass Spring.png').crop((32,40,48,48))
sd.rectangle((0,YW-20,SW,YW-7),fill=(121,191,86,255))
for x in range(0,SW,16): s.alpha_composite(gr,(x,YW-6))
CX=260; XG,XD=CX-138,CX+138; YB,YF=150,350; P=[]
add=lambda y,im,x,yy:P.append((y,im,int(x),int(yy)))
om=Image.new('RGBA',(SW,SH)); od=ImageDraw.Draw(om); O=(20,60,50,85)
od.polygon([(XD+26,YF-60),(XD+48,YF-46),(XD+48,YF+2),(XD+20,YF+9),(XG,YF+9),(XG,YF)],fill=O); od.polygon([(XD+11,YB-40),(XD+30,YB-26),(XD+30,YF-60),(XD+11,YF-60)],fill=O); od.rectangle((XG+11,YB,XG+27,YF-50),fill=O)
road=o('Objects/Road copiar.png').crop((0,0,16,16))
W_=XD-XG; m=mur(W_,(0,1,2)); add(YB,m,XG,YB-m.height)
tr=TOUR; tf=haute(TOUR,1)
for X in(XG,XD): add(YB+4,tr,X-28,YB+8-tr.height)
c=cote(YF-YB+4)
for X in(XG,XD): add(YB+1,c,X-11,YB-52)
L,yl=logis(); yL=244; add(yL,L,CX-40-M,yL-yl-M); od.polygon([(CX+60,yL-30),(CX+86,yL-22),(CX+86,yL),(CX+40,yL)],fill=O)
for j,y in enumerate(range(yL+4,YF,14)):
    for dx in(-17,0) if j%2 else(-25,-8,9): s.alpha_composite(road,(CX+dx,y))
for j,y in enumerate(range(YF+12,YW-10,14)):
    for dx in(-17,0) if j%2 else(-25,-8,9): s.alpha_composite(road,(CX+dx,y))
wl=CX-42-XG; m=mur(wl); mm=mur(wl+13)
seg=m.transpose(0); add(YF,seg,XG,YF-m.height); add(YF,m,CX+42,YF-m.height)
gg=G.crop((2,7,94,94)); add(YF+6,gg,CX-46,YF+8-gg.height)
# terrasse du châtelet, pour la profondeur
te=Image.new('RGBA',(88,30)); te.alpha_composite(bande(strip,47,54,79,95,88,79,8),(0,0)); te.paste(bande(strip,56,61,72,95,88),(0,7)); 
for y in(12,17,22): te.paste(bande(strip,56,61,72,95,88),(0,y))
ImageDraw.Draw(te).line((0,0,0,30),fill=K); ImageDraw.Draw(te).line((87,0,87,30),fill=K); add(YF+5,te,CX-44,YF+8-gg.height-14)
for X in(XG,XD): add(YF+8,tf,X-28,YF+10-tf.height)
s.alpha_composite(om)
# ---- le port
dp=D.load()
def ponton(w,h=36):
    r=Image.new('RGBA',(w,h+4)); m=D.crop((33,19,55,59)); 
    for x in range(1,w,22): r.paste(m.crop((0,0,min(22,w-x),40)),(x,0))
    q=ImageDraw.Draw(r); q.line((0,1,0,39),fill=K); q.line((w-1,1,w-1,39),fill=K); return r
def jetee(h):
    m=D.crop((33,21,55,49)).rotate(90,expand=True); r=Image.new('RGBA',(30,h)); 
    for y in range(0,h,22): r.paste(m,(1,y))
    q=ImageDraw.Draw(r); q.line((0,0,0,h),fill=K); q.line((29,0,29,h),fill=K); return r
PH,PB=D.crop((8,11,16,26)),D.crop((8,45,16,68)); BO=D.crop((20,61,80,88)); bp=BO.load()
for y in range(12):
    for x in range(53,60):
        if y<6: bp[x,y]=(0,0,0,0)
j=jetee(34); add(YW-30,j,CX-15,YW-12); pt=ponton(232); add(YW,pt,CX-116,YW+16)
for x in(-112,-60,52,104): add(YW+1,PH,CX+x,YW+8); add(YW+2,PB,CX+x,YW+42)
add(YW+3,BO,CX-50,YW+60); add(YW+3,BO.transpose(0),CX+116-60+6,YW+62)
arb=o('Objects/Maple Tree.png'); A=bb(arb.crop((94,0,130,48))); a2=bb(arb.crop((68,0,93,48)))
for i,x,y in[(A,30,120),(a2,66,84),(A,490,110),(a2,456,80),(A,26,250),(A,494,270),(a2,60,330),(A,40,402),(A,476,398)]: add(y,i,x-i.width//2,y-i.height)
wk=o('Character/Walk.png'); f=lambda i,j:bb(wk.crop((i*32,j*32,i*32+32,j*32+32)))
for i,x,y in[(f(1,0),CX,394),(f(3,1),CX+66,262),(f(2,2),CX-70,YW+44),(f(0,0),CX+80,YW+40),(f(1,2),170,240),(bb(o('Farm Animals/Chicken Red.png').crop((0,0,16,16))),345,232),(bb(o('Farm Animals/Male Cow Brown.png').crop((0,0,32,32))),150,400)]: add(y if y<YW else y+10,i,x-i.width//2,y-i.height)
for _,i,x,y in sorted(P,key=lambda t:t[0]):
    cx,cy=max(0,-x),max(0,-y); s.alpha_composite(i.crop((cx,cy,min(i.width,SW-x),min(i.height,SH-y))),(max(0,x),max(0,y)))
s.convert('RGB').resize((SW*3,SH*3),0).save('../build-essai.png')
