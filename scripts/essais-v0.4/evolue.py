# Une même maison qui grandit, dans trois royaumes : seuls la taille et la palette changent, chaque pixel vient du pack.
import runpy
from PIL import Image,ImageDraw,ImageFont
globals().update({k:v for k,v in runpy.run_path('kitlib.py').items() if not k.startswith('__')})
hx=lambda s:tuple(int(s[i:i+2],16) for i in(0,2,4))
TOIT=['d66226','c33f1a','c33321','7e210d','610f08','550b04','2f0103']; MUR=['f7dbc6','d9ab91','6d3944']
ROY={'Plaines':None,
 'Port':(['6fb4d2','3f86b4','4f93c0','2a5688','1c3d68','17335a','0b1a34'],['f4ead2','d8c6a2','6a5a4c']),
 'Montagnes':(['a3aebc','7b8798','8a96a8','4d586b','363f52','2c3446','141824'],['d3d3d0','a9abb0','4e505e'])}
def teint(im,r):
    if not r: return im
    m={hx(a):hx(b) for a,b in zip(TOIT+MUR,r[0]+r[1])}; q=im.load()
    for y in range(im.height):
        for x in range(im.width):
            c=q[x,y]
            if c[3] and c[:3] in m: q[x,y]=m[c[:3]]+(255,)
    return im
def corps(st):
    if st==0: im,y=maison(0,0,1); por=[(52,)]; pose(im,FBL,27,y-21); pose(im,PORTE,52,y-23); pose(im,MARCHE,52,y-1)
    if st==1:
        im,y=maison(1,0,1); pose(im,RON,40,50); chem(im,11,19)
        for x in(16,64): pose(im,FBL,x,y-21)
        pose(im,PORTE,40,y-23); pose(im,MARCHE,40,y-1)
    if st>=2:
        im,y=maison(1,1,2); pose(im,RON,40,50); chem(im,11,8)
        for x in(16,64): pose(im,FEN,x,y-43); pose(im,FFL,x,y-21)
        pose(im,PORTE,40,y-23); pose(im,MARCHE,40,y-1)
    return im,y
SW,LH=560,176; s=Image.new('RGBA',(SW,LH*3),(121,191,86,255)); wk=o('Character/Walk.png'); per=bb(wk.crop((32,0,64,32))); arb=bb(o('Objects/Maple Tree.png').crop((94,0,130,48)))
def met(im,x,y): 
    a,b_=max(0,-x),max(0,-y); s.alpha_composite(im.crop((a,b_,min(im.width,SW-x),min(im.height,s.height-y))),(max(0,x),max(0,y)))
om=Image.new('RGBA',s.size); od=ImageDraw.Draw(om); J=[]
for r,(nom,pa) in enumerate(ROY.items()):
    G=LH*r+158
    for st,x in enumerate((56,164,290,440)):
        im,y=corps(st); im=teint(im,pa); w=30+12*(st>0)
        J.append((G,im,x-40-M,G-y-M)); od.rectangle((x+w,G-22,x+w+14,G-1),fill=(20,60,50,80))
        if st==3:
            a,ya=maison(0,1,1); pose(a,RON,40,44); pose(a,FBL,27,ya-21); pose(a,PORTE,52,ya-23); pose(a,MARCHE,52,ya-1); a=teint(a,pa); J.append((G+8,a,x+58-40-M,G+8-ya-M)); od.rectangle((x+88,G-14,x+102,G+7),fill=(20,60,50,80))
        J.append((G+10,per,x-34 if st!=1 else x-30,G+10-per.height+4))
s.alpha_composite(om)
for _,i,x,y in sorted(J,key=lambda t:t[0]): met(i,x,y)
k=3; big=Image.new('RGB',(SW*k,LH*3*k+44),(32,28,26)); big.paste(s.convert('RGB').resize((SW*k,LH*3*k),0),(0,44)); d=ImageDraw.Draw(big); F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',22)
for t,x in(('Maison',56),('Agrandie',164),('Un étage',290),('Une aile',460)): d.text((x*k-50,9),t,font=F,fill=(255,225,170))
for r,n in enumerate(ROY): d.text((SW*k-160,44+LH*r*k+12),n,font=F,fill=(24,50,30))
big.save('../evolution-essai.png')
