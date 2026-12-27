# Deux pages de test, hors du jeu : le personnage lambda (version 2, choisie) avec la marche validée (les huit variantes : art/archives/choix/essai-variantes.html), ou avec les huit rendus (art/archives/choix/essai-rendus.html), marche dans le bout de ville, au clavier (8 directions).
# python3 scripts/dessin/essai_marche.py -> art/gens/essai-marche.html (celle du capitaine est dans art/archives) (un seul fichier, à ouvrir dans un navigateur)
from base import art_
import sys; sys.dont_write_bytecode = True
import base64, io, json, os
import lambda_ as z, ville
def uri(im): b = io.BytesIO(); im.save(b, 'PNG'); return 'data:image/png;base64,'+base64.b64encode(b.getvalue()).decode()
sol, objets = ville.scene(gens=False); O = []
for y, i, (x, t) in objets:
    b = i.getbbox(); i = i.crop(b); x += b[0]; t += b[1]; px = i.load(); xs = [a for j in range(max(0, y-t-6), min(i.height, y-t+1)) for a in range(i.width) if px[a, j][3] == 255]
    bas = 36 if i.width > 54 and i.height > 80 else 14 if i.width > 50 and i.height > 40 else 5      # la profondeur au sol : une maison, une fontaine ou un étal, un petit objet
    O.append({'s': uri(i), 'x': x, 'y': t, 'p': y, 'c': None if i.width < 14 else [x+min(xs)-1, y-bas, x+max(xs)+2, y+1]})
PAGE = '''<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,user-scalable=no"><title>Essai de marche</title><meta name="claude:search" content="Une petite scène de village médiéval en pixel art, vue de dessus, où l'on fait marcher un personnage en huit directions au clavier ou au doigt. Des habitants s'y promènent. Page d'essai pour juger une animation de marche."><style>
html,body{margin:0;height:100%;background:#16181c;overflow:hidden;font:15px system-ui,sans-serif;color:#f4ead2;touch-action:none;user-select:none;-webkit-user-select:none}
canvas{display:block;image-rendering:pixelated;margin:auto}
#aide{position:fixed;left:12px;top:10px;background:#000b;padding:8px 12px;border-radius:6px;line-height:1.6}kbd{background:#444a;border:1px solid #888;border-radius:3px;padding:0 5px}
#pad{position:fixed;left:14px;bottom:18px;width:150px;height:150px;border-radius:50%;background:#0007;border:2px solid #fff5;display:none}
@media (pointer:coarse){#pad{display:block}#aide{display:none}}#choix{position:fixed;right:12px;top:10px;display:flex;flex-direction:column;gap:6px}button{font:inherit;color:inherit;background:#000b;border:2px solid #fff4;border-radius:8px;padding:7px 12px;text-align:left}button.oui{border-color:#ffd84a;color:#ffd84a}</style></head><body><canvas id="c"></canvas>
<div id="aide"><kbd>&larr;</kbd> <kbd>&uarr;</kbd> <kbd>&rarr;</kbd> <kbd>&darr;</kbd> ou <kbd>Z</kbd><kbd>Q</kbd><kbd>S</kbd><kbd>D</kbd> : marcher (deux touches : en diagonale)__AIDE__</div><div id="choix"></div>
<div id="pad"></div><script>
const D=__D__,FW=__W__,FH=__H__,AX=__C__,PI=__P__;
const img=s=>{const i=new Image();i.src=s;return i},sol=img(D.sol),pl=img(D.pl);D.o.forEach(o=>o.i=img(o.s));
const c=document.getElementById('c'),g=c.getContext('2d');let k=3,VW,VH;
function taille(){k=Math.max(2,Math.ceil(innerHeight/D.h),Math.round(Math.min(innerWidth/300,innerHeight/200)));VW=Math.min(D.w,Math.ceil(innerWidth/k));VH=Math.min(D.h,Math.ceil(innerHeight/k));c.width=VW;c.height=VH;c.style.width=VW*k+'px';c.style.height=VH*k+'px'}addEventListener('resize',taille);taille();
const h={x:232,y:262,d:0,t:0,m:'A'},T=new Set(),pad={x:0,y:0};
const boite=document.getElementById('choix'),change=m=>{h.m=m;h.t=0;for(const b of boite.children)b.className=b.dataset.m==m?'oui':''};for(const m in D.m){const b=document.createElement('button');b.dataset.m=m;b.textContent=m+'  '+D.m[m][4];b.onclick=()=>{change(m);b.blur()};boite.append(b)}change(Object.keys(D.m)[0]);if(boite.children.length<2)boite.style.display='none';
const K={ArrowUp:'h',KeyW:'h',ArrowDown:'b',KeyS:'b',ArrowLeft:'g',KeyA:'g',ArrowRight:'d',KeyD:'d'};
addEventListener('keydown',e=>{if(K[e.code]){T.add(K[e.code]);e.preventDefault()}else{const m=/^(Digit|Numpad)([1-8])$/.exec(e.code);if(m&&Object.keys(D.m)[m[2]-1])change(Object.keys(D.m)[m[2]-1])}});
addEventListener('keyup',e=>T.delete(K[e.code]));addEventListener('blur',()=>T.clear());
const P=document.getElementById('pad'),vise=e=>{const r=P.getBoundingClientRect(),x=(e.clientX-r.left)/r.width*2-1,y=(e.clientY-r.top)/r.height*2-1;if(Math.hypot(x,y)<.2){pad.x=pad.y=0;return}const a=Math.round(Math.atan2(y,x)/(Math.PI/4))*Math.PI/4;pad.x=Math.round(Math.cos(a));pad.y=Math.round(Math.sin(a))};
P.onpointerdown=e=>{P.setPointerCapture(e.pointerId);vise(e)};P.onpointermove=e=>{if(e.buttons)vise(e)};P.onpointerup=P.onpointercancel=()=>pad.x=pad.y=0;
// l'ordre des colonnes : bas, bas-droite, droite, haut-droite, haut, haut-gauche, gauche, bas-gauche
const SENS={'0,1':0,'1,1':1,'1,0':2,'1,-1':3,'0,-1':4,'-1,-1':5,'-1,0':6,'-1,1':7};
const libre=(x,y)=>x>8&&x<D.w-8&&y>30&&y<D.h-4&&!D.o.some(o=>o.c&&x+6>o.c[0]&&x-6<o.c[2]&&y>o.c[1]&&y-4<o.c[3]);
let av=0,mem=null;
// les habitants : ils flânent dans une direction, s'arrêtent, repartent ; tout près de toi, ils s'arrêtent et te regardent
const DE=Object.fromEntries(Object.entries(SENS).map(([k,v])=>[v,k.split(',').map(Number)])),gens=[];
for(let j=1;j<=(D.v||0);j++){let x,y,n=0;do{x=h.x+(Math.random()-.5)*260;y=h.y+(Math.random()-.5)*180}while((!libre(x,y)||Math.hypot(x-h.x,y-h.y)<40||gens.some(o=>Math.hypot(o.x-x,o.y-y)<20))&&n++<500);gens.push({x,y,d:0,t:0,j,va:false,reste:Math.random()*2})}
function flane(p,dt){const q=D.m[h.m];if(Math.hypot(p.x-h.x,p.y-h.y)<20){p.va=false;p.t=0;p.reste=.6;p.d=(10-Math.round(Math.atan2(h.y-p.y,h.x-p.x)/(Math.PI/4)))%8;return}
 if((p.reste-=dt)<0){p.va=!p.va||Math.random()<.4;p.reste=p.va?1+Math.random()*2.5:.6+Math.random()*2;if(p.va)p.d=Math.floor(Math.random()*8);else p.t=0}
 if(p.va){const [x,y]=DE[p.d],v=q[3]*.75*dt/Math.hypot(x,y),a=p.x+x*v,b=p.y+y*v;if(libre(a,b)&&!gens.some(o=>o!=p&&Math.hypot(o.x-a,o.y-b)<12)){p.x=a;p.y=b;p.t+=dt*.75}else{p.va=false;p.t=0;p.reste=.3}}}
function tour(t){const dt=Math.min(.05,(t-av)/1000);av=t;let x=T.has('d')-T.has('g')||pad.x,y=T.has('b')-T.has('h')||pad.y;
 const bouge=x||y;if(bouge){const s=SENS[x+','+y];
  // en lâchant une diagonale, les deux touches ne remontent jamais ensemble : on garde la diagonale un court instant
  if(s%2||h.d%2==0||s==h.d)h.d=s,mem=null;else if(mem===null)mem=t;else if(t-mem>70)h.d=s,mem=null;
  const v=D.m[h.m][3]*dt/Math.hypot(x,y);if(libre(h.x+x*v,h.y))h.x+=x*v;if(libre(h.x,h.y+y*v))h.y+=y*v;h.t+=dt}else h.t=0,mem=null;
 const q=D.m[h.m],pose=(p,va)=>q[0]+(va?Math.floor(p.t*1000/q[2])%q[1]:-1),pas=pose(h,bouge),cx=Math.round(Math.max(0,Math.min(D.w-VW,h.x-VW/2))),cy=Math.round(Math.max(0,Math.min(D.h-VH,h.y-VH/2-10)));
 g.setTransform(1,0,0,1,-cx,-cy);g.drawImage(sol,0,0);gens.forEach(p=>flane(p,dt));const file=[...gens.map(p=>[p,p.j*9+pose(p,p.va)]),[h,pas]].sort((a,b)=>a[0].y-b[0].y),un=([p,l])=>g.drawImage(pl,p.d*FW,l*FH,FW,FH,Math.round(p.x)-AX,Math.round(p.y)-PI,FW,FH);let i=0;
 for(const o of D.o){while(i<file.length&&o.p>file[i][0].y)un(file[i++]);g.drawImage(o.i,o.x,o.y)}while(i<file.length)un(file[i++]);window.heros=h;window.gens=gens;requestAnimationFrame(tour)}
requestAnimationFrame(tour)</script></body></html>'''
if __name__ == '__main__':
    for nom, planche in (('essai-marche', z.planche_validee), ('essai-variantes', z.planche_demarches), ('essai-rendus', z.planche_rendus)):
        pl, ou = planche(); page = PAGE
        aide = '<br><kbd>1</kbd> <kbd>2</kbd>... : changer de version' if len(ou) > 1 else '<br>Rien ne bouge ? Clique une fois dans l\'image.'
        d = {'v': len(z.HABITS)-1 if nom == 'essai-marche' else 0, 'm': ou, 'sol': uri(sol), 'pl': uri(pl), 'o': O, 'w': sol.width, 'h': sol.height}
        for a, b in (('__AIDE__', aide), ('__D__', json.dumps(d)), ('__W__', str(z.W)), ('__H__', str(z.H)), ('__C__', str(z.CX)), ('__P__', str(z.SOL))): page = page.replace(a, b)
        p = art_(nom+'.html'); open(p, 'w').write(page); print(nom, len(page)//1024, 'Ko')
