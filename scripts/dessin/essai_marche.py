# Une page de test, hors du jeu : le bout de ville, trois habits au choix, au clavier (8 directions) ;
# l'arme est une seule image, tournée autour du corps comme dans HatHome.
# python3 scripts/dessin/essai_marche.py -> art/essai-marche.html (un seul fichier, à ouvrir dans un navigateur)
import sys; sys.dont_write_bytecode = True
import base64, io, json, os
from pieces import ICI
import skins, ville
def uri(im): b = io.BytesIO(); im.save(b, 'PNG'); return 'data:image/png;base64,'+base64.b64encode(b.getvalue()).decode()
sol, objets = ville.scene(gens=False); O = []
for y, i, (x, t) in objets:
    b = i.getbbox(); i = i.crop(b); x += b[0]; t += b[1]; px = i.load(); xs = [a for j in range(max(0, y-t-6), min(i.height, y-t+1)) for a in range(i.width) if px[a, j][3] == 255]
    bas = 36 if i.width > 54 and i.height > 80 else 14 if i.width > 50 and i.height > 40 else 5      # la profondeur au sol : une maison, une fontaine ou un étal, un petit objet
    O.append({'s': uri(i), 'x': x, 'y': t, 'p': y, 'c': None if i.width < 14 else [x+min(xs)-1, y-bas, x+max(xs)+2, y+1]})
PAGE = '''<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,user-scalable=no"><title>Essai de marche</title><style>
html,body{margin:0;height:100%;background:#16181c;overflow:hidden;font:15px system-ui,sans-serif;color:#f4ead2;touch-action:none;user-select:none;-webkit-user-select:none}
canvas{display:block;image-rendering:pixelated;margin:auto}
#aide{position:fixed;left:12px;top:10px;background:#000b;padding:8px 12px;border-radius:6px;line-height:1.6}kbd{background:#444a;border:1px solid #888;border-radius:3px;padding:0 5px}
#pad{position:fixed;left:14px;bottom:18px;width:150px;height:150px;border-radius:50%;background:#0007;border:2px solid #fff5;display:none}
#act{position:fixed;right:14px;bottom:30px;display:flex;flex-direction:column;gap:10px}button{font:inherit;color:inherit;background:#000a;border:2px solid #fff6;border-radius:8px;padding:10px 14px}
@media (pointer:coarse){#pad{display:block}#aide{display:none}}</style></head><body><canvas id="c"></canvas>
<div id="aide"><kbd>&larr;</kbd> <kbd>&uarr;</kbd> <kbd>&rarr;</kbd> <kbd>&darr;</kbd> ou <kbd>Z</kbd><kbd>Q</kbd><kbd>S</kbd><kbd>D</kbd> : marcher (deux touches : en diagonale)<br><kbd>1</kbd> <kbd>2</kbd> <kbd>3</kbd> : changer de personnage &nbsp; <kbd>E</kbd> : l'épée</div>
<div id="pad"></div><div id="act"><button id="be">Épée</button><button id="bc">Personnage</button></div><script>
const D=__D__;
const img=s=>{const i=new Image();i.src=s;return i},sol=img(D.sol),ep=img(D.ep);D.k.forEach(s=>s.i=img(s.s));D.o.forEach(o=>o.i=img(o.s));
const c=document.getElementById('c'),g=c.getContext('2d');let k=3,VW,VH;
function taille(){k=Math.max(3,3*Math.round(Math.min(innerWidth/300,innerHeight/200)/3));VW=Math.min(D.w,Math.ceil(innerWidth/k));VH=Math.min(D.h,Math.ceil(innerHeight/k));c.width=VW*k;c.height=VH*k;g.imageSmoothingEnabled=false}addEventListener('resize',taille);taille();
const h={x:232,y:262,d:0,arme:1,skin:0,t:0,a:80},T=new Set(),pad={x:0,y:0};
const K={ArrowUp:'h',KeyW:'h',ArrowDown:'b',KeyS:'b',ArrowLeft:'g',KeyA:'g',ArrowRight:'d',KeyD:'d'};
const epee=()=>h.arme^=1,casque=()=>h.skin=(h.skin+1)%D.k.length;
addEventListener('keydown',e=>{if(K[e.code]){T.add(K[e.code]);e.preventDefault()}else if(!e.repeat&&e.code=='KeyE')epee();else if(/^(Digit|Numpad)[1-3]$/.test(e.code))h.skin=e.code.slice(-1)-1});
addEventListener('keyup',e=>T.delete(K[e.code]));addEventListener('blur',()=>T.clear());be.onclick=e=>{epee();be.blur()};bc.onclick=e=>{casque();bc.blur()};
const P=document.getElementById('pad'),vise=e=>{const r=P.getBoundingClientRect(),x=(e.clientX-r.left)/r.width*2-1,y=(e.clientY-r.top)/r.height*2-1;if(Math.hypot(x,y)<.2){pad.x=pad.y=0;return}const a=Math.round(Math.atan2(y,x)/(Math.PI/4))*Math.PI/4;pad.x=Math.round(Math.cos(a));pad.y=Math.round(Math.sin(a))};
P.onpointerdown=e=>{P.setPointerCapture(e.pointerId);vise(e)};P.onpointermove=e=>{if(e.buttons)vise(e)};P.onpointerup=P.onpointercancel=()=>pad.x=pad.y=0;
// l'ordre des colonnes : bas, bas-droite, droite, haut-droite, haut, haut-gauche, gauche, bas-gauche
const SENS={'0,1':0,'1,1':1,'1,0':2,'1,-1':3,'0,-1':4,'-1,-1':5,'-1,0':6,'-1,1':7};
const libre=(x,y)=>x>8&&x<D.w-8&&y>30&&y<D.h-4&&!D.o.some(o=>o.c&&x+6>o.c[0]&&x-6<o.c[2]&&y>o.c[1]&&y-4<o.c[3]);
let av=0,mem=null;
// l'angle visé ; pile entre deux poses, on penche un peu du côté d'où l'on vient
const ANGLE=[90,45,0,-45,-90,-135,180,135],ecart=(a,b)=>((a-b)%360+540)%360-180,petit=document.createElement('canvas'),pg=petit.getContext('2d');petit.width=petit.height=60;pg.imageSmoothingEnabled=false;let cote=1;
function heros(){const s=D.k[h.skin],a=h.a*Math.PI/180;
 let r=((h.a+cote*8)%360+360)%360;const n=[1,0,7,6,5,4,3,2][Math.floor(r/45)],x=Math.round(h.x),y=Math.round(h.y),u=1/s.f;
 g.drawImage(s.i,n*s.w,h.pas*s.h,s.w,s.h,x-s.ax*u,y-s.py*u,s.w*u,s.h*u);
 if(h.arme){pg.setTransform(1,0,0,1,0,0);pg.clearRect(0,0,60,60);pg.translate(30,30);pg.rotate(a);if(Math.abs(ecart(h.a,0))>90)pg.scale(1,-1);pg.drawImage(ep,-ep.width/2,-4);
  g.drawImage(petit,x-30+Math.round(Math.cos(a)*12+Math.max(0,-Math.sin(a)-.75)*4*s.l),y-s.m-30+Math.round(Math.sin(a)*10))}}
function tour(t){const dt=Math.min(.05,(t-av)/1000);av=t;let x=T.has('d')-T.has('g')||pad.x,y=T.has('b')-T.has('h')||pad.y;
 const bouge=x||y;if(bouge){const s=SENS[x+','+y];
  // en lâchant une diagonale, les deux touches ne remontent jamais ensemble : on garde la diagonale un court instant
  if(s%2||h.d%2==0||s==h.d)h.d=s,mem=null;else if(mem===null)mem=t;else if(t-mem>70)h.d=s,mem=null;
  const v=72*dt/Math.hypot(x,y);if(libre(h.x+x*v,h.y))h.x+=x*v;if(libre(h.x,h.y+y*v))h.y+=y*v;h.t+=dt}else h.t=0,mem=null;
 if(x)cote=x;const e=ecart(ANGLE[h.d],h.a),q=720*dt;h.a+=Math.abs(e)<q?e:Math.sign(e)*q;if(Math.abs(e)<1)h.a=ANGLE[h.d];
 h.pas=bouge?1+Math.floor(h.t/.16)%2:0;const cx=Math.round(Math.max(0,Math.min(D.w-VW,h.x-VW/2))),cy=Math.round(Math.max(0,Math.min(D.h-VH,h.y-VH/2-10)));
 g.setTransform(k,0,0,k,-cx*k,-cy*k);g.drawImage(sol,0,0);let fait=0;const moi=()=>{fait=1;heros()};
 for(const o of D.o){if(!fait&&o.p>h.y)moi();g.drawImage(o.i,o.x,o.y)}if(!fait)moi();window.etat=h;requestAnimationFrame(tour)}
requestAnimationFrame(tour)</script></body></html>'''
if __name__ == '__main__':
    k = []
    for n, f in skins.SKINS: f = f(); _, w, H, u = f; k.append({'s': uri(skins.planche(f)), 'w': w, 'h': H, 'f': u, 'ax': w/2, 'py': {1: 38, 3: 90}[u], 'm': {1: 9, 3: 10}[u], 'l': {1: 11, 3: 9}[u]})
    PAGE = PAGE.replace('__D__', json.dumps({'sol': uri(sol), 'k': k, 'ep': uri(skins.epee()), 'o': O, 'w': sol.width, 'h': sol.height}))
    p = os.path.join(ICI, 'essai-marche.html'); open(p, 'w').write(PAGE); print(len(PAGE)//1024, 'Ko')
