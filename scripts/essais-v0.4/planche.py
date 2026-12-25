# Planche 1 à corriger par l'utilisateur : les quatre maisons des plaines, taille réelle, fond transparent.
# Au retour : comparer pixel par pixel avec cette sortie (elle est toujours la même), et reporter chaque correction dans les pièces.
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
        for x in(16,64): pose(im,FEN,x,y-45); pose(im,FFL,x,y-21)
        pose(im,PORTE,40,y-23); pose(im,MARCHE,40,y-1)
    return im,y

def aile():
    a,ya=maison(0,1,1); pose(a,RON,40,44); pose(a,FBL,27,ya-21); pose(a,PORTE,52,ya-23); pose(a,MARCHE,52,ya-1); return a
ims=[bb(corps(0)[0]),bb(corps(1)[0]),bb(corps(2)[0]),bb(aile())]
H=max(i.height for i in ims)+16; W=sum(i.width+16 for i in ims)+16; W+=-W%16; H+=-H%16
p=Image.new('RGBA',(W,H)); x=16
for i in ims: p.alpha_composite(i,(x,H-8-i.height)); x+=i.width+16
p.save('../planche-1-maisons.png'); v=Image.new('RGB',(W,H),(121,191,86)); v.paste(p,(0,0),p); v.resize((W*4,H*4),0).save('pl.png'); print(p.size,len({c for c in p.getdata() if c[3]}),{c[3] for c in p.getdata()})
