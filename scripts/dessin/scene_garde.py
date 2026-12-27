# La scène du château, hors du jeu : tous les rôles, avec leurs tenues, leurs protections et leurs sacs ; on s'y promène, en n'importe qui.
# python3 scripts/dessin/scene_garde.py -> art/gens/scene-gardes.html (un seul fichier, à ouvrir dans un navigateur)
from base import art_
import sys; sys.dont_write_bytecode = True
import json, os
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageDraw
from pieces import hx, coupe
import lambda_ as L, protections as P, combattants as CO, bandes as BA, archi, batir, pieces, ville, essai_marche as E
N = (0, 0, 0, 255); W, H, CX, G, DR, FOND, AV = 576, 592, 288, 80, 496, 128, 408
pieces.T['plaines'] = archi.PL['plaines'] = [hx(c) for c in '005409 007f0e 009e12'.split()]      # le vert du royaume, pour les toits et les bannières
O = []                                                   # les objets : image, coin, profondeur (le pied), et les cases où l'on ne passe pas
def met(im, x, y, pied, *murs):
    b = im.getbbox(); O.append({'i': im.crop(b), 'x': x+b[0], 'y': y+b[1], 'p': pied, 'c': list(murs[0]) if murs else None}); O.extend({'i': None, 'p': pied, 'c': list(m)} for m in murs[1:])
def piece(p, x, y, l=None, h=5): i, ax, sol = p; met(i, x-ax, y-sol, y, *([(x-l, y-h, x+l, y+1)] if l else []))
def fond_():
    chemin = {(x, y) for x in range(16, 20) for y in range(25, 37)} | {(x, y) for x in range(9, 27) for y in range(27, 32)} | {(x, y) for x in range(36) for y in range(32, 35)}
    im = ville.sol_ville(W, H, chemin, (470, 440, 556, 500)); archi.dalles(im, G, FOND, DR, AV, 'jour', 4)
    for a, b, y, e in ((G, DR, FOND+1, 5), (G, CX-30, AV+1, 6), (CX+30, DR, AV+1, 6), (CX-66, CX+66, FOND+93, 6)): archi.ombre(im, a, b, y, e)
    s = Image.new('RGBA', im.size); ImageDraw.Draw(s).rectangle((CX-21, AV-50, CX+21, AV), fill=(0, 0, 0, 120)); im.alpha_composite(s); return im      # l'ombre du passage
def toile(): return Image.new('RGBA', (W, H))
def mur(a, b, y, g, drap=()):
    im = toile(); archi.briques(im, a, y-40, b, y, 'clair', g); archi.socle(im, a, y-7, b, y); archi.dessus(im, a, y-54, b, y-40, g); archi.creneaux(im, a, b, y-40)
    for x in drap: batir.banniere(im, x, y-35, 28, 'plaines')
    return im
def batis():
    met(mur(G, DR, FOND, 2, (G+58, G+96, DR-96, DR-58)), 0, 0, FOND, (G, FOND-40, DR, FOND+2))
    for a, b, d in ((G, CX-32, (G+58, CX-68)), (CX+32, DR, (CX+68, DR-58))): met(mur(a, b, AV, 4, d), 0, 0, AV, (a, AV-42, b, AV+1))
    for x in (G, DR):
        for y in (FOND+4, AV+2): im = toile(); archi.tour(im, x, y, tons='plaines'); met(im, 0, 0, y, (x-24, y-46, x+24, y+1))
        im = toile(); archi.dessus(im, x-7, FOND+5, x+7, AV-60, 8); met(im, 0, 0, AV-60, (x-8, FOND, x+8, AV))
    im = toile(); p = AV+3; archi.briques(im, CX-34, p-62, CX+34, p, 'clair', 9); archi.socle(im, CX-34, p-7, CX+34, p); archi.dessus(im, CX-37, p-82, CX+37, p-62, 5); archi.creneaux(im, CX-37, CX+37, p-62)
    d = ImageDraw.Draw(im); d.polygon(coupe(CX-23, p-50, CX+23, p, 8, False), fill=archi.BLOC, outline=N); d.polygon(coupe(CX-19, p-46, CX+19, p+1, 6, False), fill=N); d.polygon(coupe(CX-18, p-45, CX+18, p+4, 6, False), fill=(0, 0, 0, 0))
    for x in range(CX-15, CX+16, 5): d.line((x, p-45, x, p-38), fill=hx('8c8c8c')); d.point((x, p-37), fill=hx('ffffff'))      # la herse est levée
    d.line((CX-17, p-41, CX+17, p-41), fill=hx('595f61')); met(im, 0, 0, p, (CX-34, AV-46, CX-18, p), (CX+18, AV-46, CX+34, p))
    im = toile(); k = FOND+92; x0, x1 = CX-66, CX+66; archi.briques(im, x0, k-52, x1, k, 'clair', 3); archi.socle(im, x0, k-7, x1, k)
    for x in (CX-46, CX+46): batir.banniere(im, x, k-44, 28, 'plaines')
    for x in (CX-25, CX+25): archi.lumiere(im, x, k-38, 13, 16)
    archi.porte(im, CX, k, 17, 30); archi.toit(im, x0-6, k-134, x1+6, k-51, 'plaines', 'plaques'); y = k-134
    archi.briques(im, CX-30, y+10, CX+30, y+36, 'clair', 5); archi.lumiere(im, CX, y+17, 17, 14); archi.toit(im, CX-35, y-26, CX+35, y+12, 'plaines', 'plaques'); met(im, 0, 0, k, (x0, FOND, x1, k+1))
    for x, y, t, k in ((30, 150, 0, 1), (546, 170, 1, 2), (26, 300, 1, 0), (552, 330, 0, 1), (40, 446, 0, 2), (36, 580, 1, 1), (150, 586, 0, 0), (440, 584, 0, 2), (540, 578, 1, 0)): piece(ville.arbre(15+k*2, ville.FEUILLE2 if t else ville.FEUILLE, k), x, y, 5)
    for k, (x, y) in enumerate(((100, 446), (24, 220), (556, 250), (74, 480), (330, 586), (240, 584))): piece(ville.buisson(k), x, y, 8)
    for x, y in ((CX-52, AV+24), (CX+52, AV+24), (144, 500), (432, 500), (G+24, 300), (DR-24, 300)): piece(ville.lampe(), x, y, 3)
    for x, y in ((DR-30, 206), (DR-46, 200), (DR-36, 216), (G+32, 204), (G+48, 200)): piece(ville.caisse(), x, y, 9)
    piece(ville.etal('nuit', ['ffce00', '00a0a8', 'dca070']), 196, 474, 34, 14); piece(ville.barriere(8), 464, 438, None); piece(ville.barriere(8), 464, 510, None); O.append({'i': None, 'p': 440, 'c': [462, 434, 566, 510]})
    for x, y, c in ((230, 330, 0), (400, 560, 0), (120, 560, 1)): piece(ville.poule(('ffce00', 'e89a00') if c else ('ffffff', 'c8c8c8')), x, y)
# les gens : de vrais habitants (docs/donnees/contenu/pnj.json), chacun avec sa tête ; f = en faction (x, y, regard), r = une ronde (un chemin fermé, son retard, sa hauteur sur le mur), l = il flâne, dans sa zone
GENS = []; PRIS = set(); BANDES = list(BA.NOMS)
def bande(i): return P.gens[i]['equipe'] if P.gens[i]['role'] in ('bandit', 'chef de bande') else None
def pris(role, roy):
    l = [i for i, x in P.gens.items() if x['role'] == role and (x.get('equipe') if roy in BANDES else x['royaume']) == roy and i not in PRIS]; PRIS.add(l[0]); return l[0]
def gens():
    def f(role, roy, x, y, d, niv=0, sac=0): GENS.append((pris(role, roy), niv, sac, dict(f=[x, y, d])))
    def r(role, roy, pts, s, z=0, v=34, niv=0, sac=0): GENS.append((pris(role, roy), niv, sac, dict(r=pts, s=s, z=z, v=v)))
    def l(role, roy, x, y, zone, niv=0, sac=0): GENS.append((pris(role, roy), niv, sac, dict(l=[x, y], zone=zone)))
    A, B, M = 'plaines', 'port', 'montagnes'; COUR, PLACE, BAS = [G+14, FOND+20, DR-14, AV-50], [70, AV+14, 505, 506], [90, 512, 540, 588]
    f('garde', A, CX-34, AV+20, 0, 3); f('garde', A, CX+34, AV+20, 0, 3); f('garde', A, CX-26, FOND+104, 0, 2); f('garde', A, CX+26, FOND+104, 0, 2)      # la porte, le donjon
    f('roi', A, CX, FOND+130, 0); f('intendant', A, CX-24, FOND+138, 1); f('chevalier', A, CX+24, FOND+138, 7, 3)                                            # la cour reçoit les deux autres rois
    f('roi', B, CX-36, FOND+172, 3); f('intendant', B, CX-60, FOND+174, 3); f('chevalier', B, CX-84, FOND+178, 3, 2); f('capitaine', B, CX-60, FOND+208, 3, 3)
    f('roi', M, CX+36, FOND+172, 5); f('intendant', M, CX+60, FOND+174, 5); f('chevalier', M, CX+84, FOND+178, 5, 2); f('capitaine', M, CX+60, FOND+208, 5, 3)
    for k in range(4): f('garde', A, 112+k*22, 252, 2, k)                                                                                                    # l'escouade : sans protections, puis les trois niveaux
    f('capitaine', A, 206, 256, 6, 1)
    tour_ = [[CX+7, 320], [CX+7, 446], [CX+110, 446], [CX+110, 500], [CX-86, 500], [CX-86, 484], [CX-7, 484], [CX-7, 320]]
    for k in range(3): r('chevalier', A, tour_, k*20, niv=k+1)                                                                                                # la patrouille
    for a, b in ((G+34, CX-46), (CX+46, DR-34)): r('garde', A, [[a, AV-43], [b, AV-43]], 60, AV+4, 22, 1)                                                      # les remparts
    route = [[20, 522], [556, 522], [556, 544], [20, 544]]                                                                                                  # deux caravanes sur la route
    for k, (role, n, s) in enumerate((('garde', 3, 0), ('marchand', 0, 3), ('tisserand', 0, 1), ('berger', 0, 0), ('garde', 2, 0))): r(role, M, route, 300+k*20, 0, 40, n, s)
    for k, (role, n, s) in enumerate((('garde', 3, 0), ('marchand', 0, 2), ('mineur', 0, 1), ('garde', 1, 0))): r(role, B, route, 860+k*20, 0, 40, n, s)
    f('marchand', A, 196, 492, 4, 0, 3); f('fermier', A, 176, 498, 4, 0, 1); f('marchand', 'hors', 218, 494, 4, 0, 2)                                       # l'étal
    for role, x, y, s in (('fermier', 330, 460, 0), ('fermier', 400, 470, 1), ('meunier', 350, 450, 0), ('meunier', 120, 470, 1), ('outilleur', 250, 452, 0), ('bûcheron', 440, 460, 0), ('bûcheron', 100, 460, 1), ('tavernier', 370, 480, 0), ('journalier', 420, 450, 0)): l(role, A, x, y, PLACE, 0, s)
    for role, x, y in (('fermier', 130, 320), ('outilleur', 160, 340), ('journalier', 400, 340)): l(role, A, x, y, COUR)
    for role, x, y in (('pêcheur', 260, 560), ('armurier', 300, 560), ('herboriste', 340, 560), ('tavernier', 380, 560), ('journalier', 200, 560)): l(role, B, x, y, BAS)
    for role, x, y in (('carrier', 160, 520), ('tavernier', 460, 560), ('journalier', 480, 520), ('berger', 420, 540)): l(role, M, x, y, BAS)
    l('tavernier', 'hors', 306, 440, PLACE); l('marchand', 'hors', 262, 478, PLACE, 0, 3)
    for b, (x, y), z in ((BANDES[0], (30, 250), [10, 170, 56, 420]), (BANDES[1], (540, 280), [520, 190, 568, 420]), (BANDES[2], (300, 60), [120, 34, 470, 66])):      # les trois bandes rôdent autour
        for k, (role, n) in enumerate((('chef de bande', 3), ('bandit', 0), ('bandit', 1), ('bandit', 2))): l(role, b, x+(k*30-45 if y < 100 else k % 2*12-6), y+(0 if y < 100 else k*22+k//2*22), z, n)
EQUIP = [('sans rien', 0, 0), ('protections 1', 1, 0), ('protections 2', 2, 0), ('protections 3', 3, 0), ('sac', 0, 1), ('coffre ferré', 0, 2), ('grand coffre', 0, 3)]; K = 11      # K : blocs par colonne de la planche ; un bloc = 9 rangées (debout, puis la marche) de 8 directions
def bloc(a):
    i, niv, sac = a; x = P.gens[i]; im = Image.new('RGBA', (L.W*8, L.H*9))
    for j in range(9):
        for k, d in enumerate(L.DIRS):
            po = (0, None) if j == 0 else (j-1, 'V1'); c = CO.bandit(x['role'], x['equipe'], d, niv, *po, qui=i, sac=sac) if bande(i) else P.porte(x['role'], x['royaume'], d, niv, sac, *po, qui=i); im.alpha_composite(L.ombre(c), (L.W*k, L.H*j))
    return im
def leger(im):
    """la même image, à palette : quatre fois plus légère"""
    a = np.asarray(im).reshape(-1, 4); a = a*(a[:, 3:] > 0); c, n = np.unique(a, axis=0, return_inverse=True)
    if len(c) > 256: return E.uri(im)
    p = Image.fromarray(n.reshape(im.height, im.width).astype('uint8'), 'P'); p.putpalette(c[:, :3].astype('uint8').tobytes()); b = E.io.BytesIO(); p.save(b, 'PNG', transparency=c[:, 3].astype('uint8').tobytes(), optimize=True); return 'data:image/png;base64,'+E.base64.b64encode(b.getvalue()).decode()
def nom(i): x = P.gens[i]; return x['prenom']+((' '+x['nom']) if x.get('nom') else '')
OU = {'plaines': 'plaines', 'port': 'port', 'montagnes': 'montagnes', 'hors': 'comptoir', **BA.NOMS}
def ou(i): return bande(i) or P.gens[i]['royaume']
def joueurs():
    """toi : un habitant par rôle et par royaume (ou par bande), celui dont la coupe est la plus courte, pour bien voir la tenue"""
    rang = lambda i: CO.U.COURTES.index(P.tt[i]['coupe']) if P.tt[i]['coupe'] in CO.U.COURTES else 99; l = {}
    for i in sorted(P.gens, key=rang): l.setdefault((list(OU).index(ou(i)), list(CO.U.RETENUES).index(P.gens[i]['role'])), i)
    return [l[k] for k in sorted(l)]
JS = '''const gens=D.g.map(([b,tt,q])=>{const p={b,tt,...q,t:Math.random(),d:0,va:false,reste:Math.random()*2};if(q.f)[p.x,p.y,p.d]=q.f;if(q.l)[p.x,p.y]=q.l;if(q.r){p.l=q.r.map((a,i)=>{const n=q.r[(i+1)%q.r.length];return Math.hypot(n[0]-a[0],n[1]-a[1])});p.tot=p.l.reduce((a,c)=>a+c);p.s=(p.tot-q.s)%p.tot;pas_(p,0)}return p});
function pas_(p,ds){p.s=(p.s+ds)%p.tot;let s=p.s,i=0;while(s>p.l[i]&&i<p.l.length-1)s-=p.l[i++];const a=p.r[i],n=p.r[(i+1)%p.r.length],k=s/p.l[i],dx=n[0]-a[0],dy=n[1]-a[1];p.x=a[0]+dx*k;p.y=a[1]+dy*k;p.d=SENS[Math.sign(Math.round(dx/p.l[i]*1.3))+','+Math.sign(Math.round(dy/p.l[i]*1.3))]}
const vers=(p,o)=>(10-Math.round(Math.atan2(o.y-p.y,o.x-p.x)/(Math.PI/4)))%8;
// une ronde s'arrête si tu lui barres la route ; ceux qui la suivent s'arrêtent avec elle
const barre=p=>{const [x,y]=DE[p.d],n=Math.hypot(x,y),dx=h.x-p.x,dy=h.y-p.y;return !p.z&&(dx*x+dy*y)/n>0&&Math.hypot(dx,dy)<18};
function vie(dt){const stop=new Set(gens.filter(p=>p.r&&barre(p)).map(p=>p.r+''));
 for(const p of gens){const pres=!p.z&&Math.hypot(p.x-h.x,p.y-h.y)<22;
  if(p.r){p.va=!stop.has(p.r+'');if(p.va){pas_(p,p.v*dt);p.t+=dt*p.v/56}else p.t=0}
  else if(p.f)p.d=pres?vers(p,h):p.f[2];
  else flane(p,dt)}}
'''
if __name__ == '__main__':
    sol = fond_(); batis(); gens(); O.sort(key=lambda o: o['p']); J = joueurs()
    with Pool() as po: a = po.map(bloc, [g[:3] for g in GENS]+[(i, n, s) for i in J for _, n, s in EQUIP], 4)
    n = len(GENS); pl = Image.new('RGBA', (L.W*8*((n+K-1)//K), L.H*9*K))
    for b in range(n): pl.paste(a[b], (L.W*8*(b//K), L.H*9*(b % K)))
    toi = []
    for j, i in enumerate(J):
        im = Image.new('RGBA', (L.W*8*len(EQUIP), L.H*9)); [im.paste(a[n+j*len(EQUIP)+k], (L.W*8*k, 0)) for k in range(len(EQUIP))]; toi.append((OU[ou(i)], P.gens[i]['role'], nom(i), leger(im)))
    q = L.TOUTES['V1']; vide = Image.new('RGBA', (1, 1)); eq = lambda v, s: next(e for e, a, b in EQUIP if (a, b) == (v, s))
    d = {'m': {str(k+1): (1, q['n'], q['ms'], q['v'], e[0]) for k, e in enumerate(EQUIP)}, 'x': CX+12, 'y': 470, 'k': K, 'j': toi,
         'g': [(b, f"{nom(i)}, {P.gens[i]['role']} ({OU[ou(i)]})"+(f", {eq(v, s)}" if v or s else ''), z) for b, (i, v, s, z) in enumerate(GENS)],
         'sol': E.uri(sol), 'pl': leger(pl), 'o': [{'s': E.uri(o['i'] or vide), 'x': o.get('x', 0), 'y': o.get('y', 0), 'p': o['p'], 'c': o['c']} for o in O], 'w': W, 'h': H}
    t = E.PAGE
    def R(a, b):
        global t
        assert t.count(a) == 1, (t.count(a), a); t = t.replace(a, b)
    R('Essai de marche', 'Les gardes du château'); R('h={x:232,y:262,', 'h={x:D.x,y:D.y,')
    R("Une petite scène de village médiéval en pixel art, vue de dessus, où l'on fait marcher un personnage en huit directions au clavier ou au doigt. Des habitants s'y promènent. Page d'essai pour juger une animation de marche.", "Un château médiéval en pixel art, vu de dessus, avec tous les rôles du jeu. On s'y promène au clavier ou au doigt, dans la peau de n'importe quel habitant, avec ou sans armure, avec un sac ou un coffre.")
    R('<div id="pad"></div>', '<div id="pad"></div><div id="qui"></div>'); R('</style>', '#qui{position:fixed;left:50%;bottom:14px;transform:translateX(-50%);background:#000b;padding:6px 14px;border-radius:6px;max-width:60vw;text-align:center}#qui:empty{display:none}@media (pointer:coarse){#aide{display:none}#choix{font-size:12px;gap:3px}#choix button{padding:4px 8px}#qui{bottom:180px}}</style>')
    R("if(boite.children.length<2)", """h.j=0;h.im=null;
const btn=(id,f)=>{const b=document.createElement('button');b.id=id;b.onclick=()=>{f();b.blur()};boite.prepend(b);return b},charge=()=>{const j=D.j[h.j],i=j.i||(j.i=img(j[3])),n=h.j,ok=()=>{if(h.j==n)h.im=i};if(i.complete&&i.width)ok();else i.onload=ok;metier.textContent='T  rôle : '+j[1];roy.textContent='R  '+(j[0] in {plaines:1,port:1,montagnes:1}?'royaume : ':'lieu : ')+j[0]};
const lieux=[...new Set(D.j.map(j=>j[0]))],autreRole=()=>{const l=D.j.map((j,i)=>i).filter(i=>D.j[i][0]==D.j[h.j][0]);h.j=l[(l.indexOf(h.j)+1)%l.length];charge()},autreRoy=()=>{const [r,m]=D.j[h.j],s=lieux[(lieux.indexOf(r)+1)%lieux.length],a=D.j.findIndex(j=>j[0]==s&&j[1]==m);h.j=a<0?D.j.findIndex(j=>j[0]==s):a;charge()};
const metier=btn('metier',autreRole),roy=btn('roy',autreRoy);charge();addEventListener('keydown',e=>{if(e.code=='KeyR'&&!e.repeat)autreRoy();if(e.code=='KeyT')autreRole()});const qui=document.getElementById('qui');
if(boite.children.length<2)""")
    R(',gens=[];', ';'); a = t.index('for(let j=1;j<=(D.v||0)'); t = t[:a]+JS+t[t.index('function flane'):]
    R('if(libre(a,b)&&!gens', 'if(libre(a,b)&&(!p.zone||a>p.zone[0]&&b>p.zone[1]&&a<p.zone[2]&&b<p.zone[3])&&!gens')
    R('gens.forEach(p=>flane(p,dt))', "vie(dt);{let m=30,n='';for(const p of gens){const e=Math.hypot(p.x-h.x,p.y-h.y);if(!p.z&&e<m){m=e;n=p.tt}}if(qui.textContent!=n)qui.textContent=n}"); R('[p,p.j*9+pose(p,p.va)]', '[p,1+(p.va?Math.floor(p.t*1000/q[2])%q[1]:-1)]')
    R('a[0].y-b[0].y', '(a[0].z||a[0].y)-(b[0].z||b[0].y)'); R('un=([p,l])=>g.drawImage(pl,p.d*FW,l*FH,FW,FH,Math.round(p.x)-AX,Math.round(p.y)-PI,FW,FH);', 'un=([p,l])=>{const x=Math.round(p.x)-AX,y=Math.round(p.y)-PI;if(p==h){if(h.im)g.drawImage(h.im,((h.m-1)*8+p.d)*FW,l*FH,FW,FH,x,y,FW,FH)}else g.drawImage(pl,(Math.floor(p.b/D.k)*8+p.d)*FW,(p.b%D.k*9+l)*FH,FW,FH,x,y,FW,FH)};'); R('o.p>file[i][0].y', 'o.p>(file[i][0].z||file[i][0].y)')
    for a, b in (('__AIDE__', "<br><kbd>T</kbd> : changer de rôle &nbsp; <kbd>R</kbd> : changer de royaume &nbsp; <kbd>1</kbd> à <kbd>7</kbd> : protections et sacs<br>Approche-toi de quelqu'un : son nom et son rôle s'affichent"), ('__D__', json.dumps(d)), ('__W__', str(L.W)), ('__H__', str(L.H)), ('__C__', str(L.CX)), ('__P__', str(L.SOL))): t = t.replace(a, b)
    f = art_('scene-gardes.html'); open(f, 'w').write(t); print('scene-gardes', len(t)//1024, 'Ko,', len(GENS), 'habitants,', len(J), 'personnages à jouer', pl.size)
