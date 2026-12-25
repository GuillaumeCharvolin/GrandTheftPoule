# Une scène « en volume » : chaque pièce a un pied au sol (Y) et une hauteur (Z). À l'écran : y = Y - Z.
# Pour deux points au même endroit de l'écran, le plus haut (Z) est le plus proche de l'œil : il cache l'autre.
import runpy,random,math
from PIL import Image,ImageDraw
open('pieces.py','w').write(open('build.py').read().split('# ---- 4. la scène')[0])   # les pièces, sans l'ancienne scène
g=runpy.run_path('pieces.py'); globals().update({k:v for k,v in g.items() if not k.startswith('__')})
def scene(debug=False):
    SW,SH=520,560; YW=462; Kc=(18,4,2,255)
    s=Image.new('RGBA',(SW,SH),(121,191,86,255)); d=ImageDraw.Draw(s); R=random.Random(5)
    for _ in range(130):
        x,y=R.randrange(SW),R.randrange(YW-20); c=(108,178,77,255); d.line((x,y,x,y+1),fill=c); d.point([(x+2,y+1),(x-2,y+1)],fill=c)
    d.rectangle((0,YW-12,SW,SH),fill=(58,128,190,255)); d.rectangle((0,YW-12,SW,YW+7),fill=(47,104,166,255))
    for _ in range(60):
        x,y=R.randrange(SW),R.randrange(YW+12,SH); w=R.choice((4,6,8)); d.line((x,y,x+w,y),fill=(104,172,220,255)); d.line((x+2,y+1,x+w-2,y+1),fill=(47,104,166,255))
    gr=o('Tileset/Tileset Grass Spring.png').crop((32,40,48,48)); d.rectangle((0,YW-20,SW,YW-7),fill=(121,191,86,255))
    for x in range(0,SW,16): s.alpha_composite(gr,(x,YW-6))
    Z=[[0.]*SW for _ in range(SH)]; I=[[0]*SW for _ in range(SH)]; q=s.load(); n=[0]; pieds=[]
    def pose(im,x0,y0,zf):           # zf(x local, y écran) -> hauteur du point dessiné
        n[0]+=1; p=im.load()
        for yy in range(im.height):
            y=y0+yy
            if not 0<=y<SH: continue
            for xx in range(im.width):
                x=x0+xx
                if 0<=x<SW and 0<p[xx,yy][3]<=200 and not Z[y][x]:      # l'ombre d'un objet, sur le sol seulement
                    a=p[xx,yy]; k=a[3]/255; q[x,y]=tuple(int(q[x,y][i]*(1-k)+a[i]*k) for i in range(3))+(255,)
                if 0<=x<SW and p[xx,yy][3]>200:
                    z=zf(xx,y)
                    if z>=Z[y][x]: Z[y][x]=z; I[y][x]=n[0]; q[x,y]=p[xx,yy]
    CX=260; XG,XD=CX-138,CX+138; YB,YF=190,392; H=36; EP=20; yL=292
    road=o('Objects/Road copiar.png').crop((0,0,16,16))
    for j,y in enumerate(range(YF+10,YW-24,14)):
        for dx in(-17,0) if j%2 else(-25,-8,9): s.alpha_composite(road,(CX+dx,y))
    # --- ombres au sol, calculées depuis les pieds et les hauteurs (soleil à gauche)
    omb=Image.new('L',(SW,SH),0); od=ImageDraw.Draw(omb)
    def ombre(kind,box,h):
        for t in range(0,int(h*.62)+1):
            x0,y0,x1,y1=box; b=(x0+t,y0,x1+t,y1); (od.ellipse if kind=='rond' else od.rectangle)(b,fill=255)
    for y in(YB,YF): ombre('mur',(XG,y-EP,XD,y),H)
    for x in(XG,XD):
        ombre('mur',(x-11,YB-EP,x+11,YF),H)
        for y,h in((YB,62),(YF,76)): ombre('rond',(x-27,y-10-13,x+27,y-10+13),h)
    ombre('mur',(CX-44,YF-14,CX+44,YF+6),70); ombre('mur',(CX-54,yL-58,CX+54,yL),50)
    om=omb.load()
    for y in range(YW-12):
        for x in range(SW):
            if om[x,y]: a=q[x,y]; q[x,y]=(int(a[0]*.70+6),int(a[1]*.74+12),int(a[2]*.74+14),255)
    # --- les murailles : même hauteur partout, sinon elles ne se rejoignent pas
    m=mur(XD-XG); pose(m,XG,YB+1-m.height,lambda x,y:min(YB-y,H if y<YB-H-9 else H+9))
    w=CX-42-XG; m=mur(w); 
    for x0,im in((XG,m.transpose(0)),(CX+42,m)): pose(im,x0,YF+1-im.height,lambda x,y:min(YF-y,H if y<YF-H-9 else H+9))
    c=cote(YF-YB-EP+2)
    for X in(XG,XD): pose(c,X-11,YB-H-1,lambda x,y:H+.5)
    # --- les tours : corps rond (le pied avance au milieu), puis plate-forme et toit au-dessus
    def tour(im,X,Y):
        top=im.height-93+53
        def z(x,y):
            u=min(1,abs(x-27.5)/28); return min(Y-10+14*math.sqrt(1-u*u)-y,200) if y-(Y+5-im.height)>=top-1 else im.height-40
        pose(im,X-28,Y+5-im.height,z)
    tf=haute(TOUR,1)
    for X in(XG,XD): tour(TOUR,X,YB); tour(tf,X,YF)
    # --- le châtelet : terrasse puis façade
    gg=G.crop((2,7,94,94)); y0=YF+8-gg.height; te=Image.new('RGBA',(88,30)); te.alpha_composite(bande(strip,47,54,79,95,88,79,8),(0,0))
    for y in(7,12,17,22): te.paste(bande(strip,56,61,72,95,88),(0,y))
    td=ImageDraw.Draw(te); td.line((0,0,0,30),fill=Kc); td.line((87,0,87,30),fill=Kc)
    pose(te,CX-44,y0-14,lambda x,y:70); pose(gg,CX-46,y0,lambda x,y:YF+8-y)
    L,yl=logis(); pose(L,CX-40-M,yL-yl-M,lambda x,y:min(yL+2-y,30+50*(1-min(1,abs(x-M-39.5)/60))+30))
    droit=lambda Y:(lambda x,y:Y+1-y)
    def objet(im,x,Y): im=bb(im); pose(im,x-im.width//2,Y+1-im.height,droit(Y))
    arb=o('Objects/Maple Tree.png'); A=arb.crop((94,0,130,48)); a2=arb.crop((68,0,93,48)); ch=o('Objects/chest.png').crop((0,0,32,16)); wk=o('Character/Walk.png'); f=lambda i,j:wk.crop((i*32,j*32,i*32+32,j*32+32))
    for i,x,y in[(A,30,150),(a2,66,110),(A,490,140),(a2,456,104),(A,26,290),(A,494,310),(a2,52,372),(A,44,440),(A,476,436),(a2,172,262),(ch,350,246),(ch,368,246),(ch,359,257),
        (f(1,0),CX,430),(f(3,1),CX+62,318),(f(1,2),186,306),(o('Farm Animals/Chicken Red.png').crop((0,0,16,16)),346,316),(o('Farm Animals/Chicken Red.png').crop((16,16,32,32)),178,330),(o('Farm Animals/Male Cow Brown.png').crop((0,0,32,32)),150,436)]: objet(i,x,y)
    # --- là où deux pièces se touchent, un trait sombre du côté de celle qui est derrière
    sombre=lambda c:sum(c[:3])<150; tr=[]
    for y in range(1,SH-1):
        for x in range(1,SW-1):
            for a,b in((1,0),(-1,0),(0,1),(0,-1)):
                if I[y][x] and I[y+b][x+a] and I[y][x]!=I[y+b][x+a] and Z[y][x]<Z[y+b][x+a] and not sombre(q[x,y]) and not sombre(q[x+a,y+b]): tr.append((x,y)); break
    for x,y in tr: q[x,y]=Kc
    # --- le port (posé sur l'eau, rien ne passe derrière)
    exec(PORT,{**globals(),'s':s,'YW':YW,'CX':CX,'f':f})
    if debug:
        mz=max(map(max,Z)); h=Image.new('L',(SW,SH)); h.putdata([int(255*v/mz) for r in Z for v in r]); return s,h
    return s
src=open('build.py').read(); a=src.index("dp=D.load()"); b_=src.index("arb=o('Objects/Maple Tree.png')")
PORT="P=[]\nfrom PIL import Image,ImageDraw\nadd=lambda y,im,x,yy:P.append((y,im,int(x),int(yy)))\n"+src[a:b_].replace("def ponton","global ponton,jetee\ndef ponton")+"""
for i,x,y in((bb(f(2,2)),CX-70,YW+44),(bb(f(0,0)),CX+80,YW+40)): add(y,i,x-i.width//2,y-i.height)
for _,i,x,y in sorted(P,key=lambda t:t[0]): s.alpha_composite(i,(x,y))
"""
if __name__=='__main__':
    s,h=scene(True); s.convert('RGB').resize((s.width*3,s.height*3),0).save('../scene-essai.png'); h.save('hauteurs.png')
