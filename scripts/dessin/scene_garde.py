# La scène des gardes, hors du jeu : le château des plaines, sa cour et sa place, des gardes partout, en armure ou non ; on s'y promène.
# python3 scripts/dessin/scene_garde.py -> art/patrons/scene-gardes.html (un seul fichier, à ouvrir dans un navigateur)
import sys; sys.dont_write_bytecode = True
import json, os
from PIL import Image, ImageDraw
from pieces import hx, coupe
import lambda_ as L, equipement as Q, rotations as RO, archi, batir, pieces, ville, essai_marche as E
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
# les gens : (royaume, armure, cheveux) ; f = en faction (x, y, regard), r = une ronde (un chemin fermé, son retard, sa hauteur sur le mur), rien = il flâne
P, B, M = 'plaines', 'port', 'montagnes'; GENS = []
def gens():
    f = lambda q, x, y, d: GENS.append((q, dict(f=[x, y, d]))); r = lambda q, pts, s, z=0, v=34: GENS.append((q, dict(r=pts, s=s, z=z, v=v))); libre = lambda q, x, y: GENS.append((q, dict(l=[x, y])))
    f((P, 3, 'brun'), CX-34, AV+20, 0); f((P, 3, 'blond'), CX+34, AV+20, 0); f((P, 3, 'noir'), CX-26, FOND+104, 0); f((P, 3, 'roux'), CX+26, FOND+104, 0)      # la porte, le donjon
    for k, (n, c) in enumerate(((1, 'brun'), (2, 'noir'), (1, 'roux'), (0, 'blond'), (1, 'noir'), (0, 'brun'))): f((P, n, c), 122+k % 3*24, 256+k//3*28, 2)                # l'escouade et son capitaine
    f((P, 3, 'gris'), 212, 270, 6); f((P, 0, 'roux'), 420, 262, 2); f((P, 2, 'brun'), 440, 262, 6); f((B, 2, 'blond'), 176, 492, 4); f((B, 0, 'noir'), 214, 494, 4)
    tour_ = [[CX+7, 270], [CX+7, 446], [CX+110, 446], [CX+110, 500], [CX-86, 500], [CX-86, 484], [CX-7, 484], [CX-7, 270]]
    for k, (n, c) in enumerate(((3, 'roux'), (3, 'brun'), (2, 'blond'), (2, 'noir'))): r((P, n, c), tour_, k*20)                                                          # la patrouille
    for a, b, c, n in ((G+34, CX-46, 'noir', 2), (CX+46, DR-34, 'brun', 3)): r((P, n, c), [[a, AV-43], [b, AV-43]], 60, AV+4, 22)                                         # les remparts
    r((P, 1, 'blond'), [[G+34, FOND-43], [CX-84, FOND-43]], 20, FOND+5, 22); r((P, 2, 'roux'), [[CX+84, FOND-43], [DR-34, FOND-43]], 70, FOND+5, 22)
    route = [[20, 522], [556, 522], [556, 544], [20, 544]]
    for k, (n, c) in enumerate(((3, 'roux'), (2, 'noir'), (1, 'brun'))): r((M, n, c), route, 300+k*20, 0, 40)
    for k, (n, c) in enumerate(((3, 'blond'), (1, 'noir'))): r((B, n, c), route, 860+k*20, 0, 40)
    for q, x, y in (((P, 0, 'brun'), 350, 300), ((P, 1, 'noir'), 330, 460), ((P, 0, 'blond'), 400, 470), ((P, 2, 'gris'), 260, 540), ((P, 0, 'roux'), 200, 310), ((M, 0, 'gris'), 380, 300)): libre(q, x, y)
PEAUX = list(Q.PEAU); TETES = RO.GENS+RO.OBJETS; K = 11          # K : blocs par colonne de la planche ; un bloc = 9 rangées (debout, puis la marche) de 8 directions
def bloc(f):
    im = Image.new('RGBA', (L.W*8, L.H*9))
    for i in range(9):
        for k, d in enumerate(L.DIRS): im.alpha_composite(f(d, *((0, None) if i == 0 else (i-1, 'V1'))), (L.W*k, L.H*i))
    return im
def corps(r, n, peau): return bloc(lambda *a: L.ombre(Q.garde(r, n, *a, peau=peau)))
def tete(k):
    def f(*a): Q.tete(); L.perso('2', *a, nu=True); return RO.peindre(Image.new('RGBA', (L.W, L.H)), a[0], place=L.DERNIER['tete'], **k)
    return bloc(f)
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
    sol = fond_(); batis(); gens(); O.sort(key=lambda o: o['p'])
    nc = len(Q.ROYAUMES)*4*len(PEAUX); n = nc+len(TETES); pl = Image.new('RGBA', (L.W*8*((n+K-1)//K), L.H*9*K)); met_ = lambda b, im: pl.paste(im, (L.W*8*(b//K), L.H*9*(b % K)))
    for a, r in enumerate(Q.ROYAUMES):
        for b in range(4):
            for c, p in enumerate(PEAUX): met_((a*4+b)*len(PEAUX)+c, corps(r, b, p))
    for i, (_, k) in enumerate(TETES): met_(nc+i, tete(k))
    peau = lambda i: PEAUX.index(TETES[i][1].get('peau', 'claire')); choix = [(i*23+5) % len(TETES) for i in range(len(GENS))]; assert len(set(choix)) == len(GENS)      # chaque garde a sa tête
    q = L.TOUTES['V1']; vide = Image.new('RGBA', (1, 1))
    d = {'m': {str(n+1): (n*9+1, q['n'], q['ms'], q['v'], t) for n, t in enumerate(['sans armure', 'le gilet', 'doublé, épaules', 'le fer'])}, 'x': CX+12, 'y': 470, 'k': K, 'nc': nc, 'np': len(PEAUX), 't': [(n, peau(i)) for i, (n, _) in enumerate(TETES)],
         'g': [((Q.ROYAUMES.index(a[0])*4+a[1])*len(PEAUX)+peau(i), i, z) for (a, z), i in zip(GENS, choix)],
         'sol': E.uri(sol), 'pl': E.uri(pl), 'o': [{'s': E.uri(o['i'] or vide), 'x': o.get('x', 0), 'y': o.get('y', 0), 'p': o['p'], 'c': o['c']} for o in O], 'w': W, 'h': H}
    t = E.PAGE
    def R(a, b):
        global t
        assert t.count(a) == 1, (t.count(a), a); t = t.replace(a, b)
    R('Essai de marche', 'Les gardes du château'); R('h={x:232,y:262,', 'h={x:D.x,y:D.y,')
    R("if(boite.children.length<2)", "const roy=document.createElement('button');roy.id='roy';h.r=0;const nomme=()=>roy.textContent='R  royaume : '+['plaines','port','montagnes'][h.r];nomme();const suivant=()=>{h.r=(h.r+1)%3;nomme()};roy.onclick=()=>{suivant();roy.blur()};boite.append(roy);const tet=document.createElement('button');tet.id='tet';h.tt=0;const nt=()=>tet.textContent='T  tête : '+D.t[h.tt][0];nt();const autre=()=>{h.tt=(h.tt+1)%D.t.length;nt()};tet.onclick=()=>{autre();tet.blur()};boite.append(tet);addEventListener('keydown',e=>{if(e.code=='KeyR'&&!e.repeat)suivant();if(e.code=='KeyT')autre()});if(boite.children.length<2)")
    R(',gens=[];', ';'); a = t.index('for(let j=1;j<=(D.v||0)'); t = t[:a]+JS+t[t.index('function flane'):]
    R('gens.forEach(p=>flane(p,dt))', 'vie(dt)'); R('[p,p.j*9+pose(p,p.va)]', '[p,1+(p.va?Math.floor(p.t*1000/q[2])%q[1]:-1),p.b]'); R('[h,pas]]', '[h,pas%9,(h.r*4+Math.floor(pas/9))*D.np+D.t[h.tt][1]]]')
    R('a[0].y-b[0].y', '(a[0].z||a[0].y)-(b[0].z||b[0].y)'); R('un=([p,l])=>g.drawImage(pl,p.d*FW,l*FH,FW,FH,Math.round(p.x)-AX,Math.round(p.y)-PI,FW,FH);', 'un=([p,l,b])=>{for(const c of [b,D.nc+p.tt])g.drawImage(pl,(Math.floor(c/D.k)*8+p.d)*FW,(c%D.k*9+l)*FH,FW,FH,Math.round(p.x)-AX,Math.round(p.y)-PI,FW,FH)};'); R('o.p>file[i][0].y', 'o.p>(file[i][0].z||file[i][0].y)')
    for a, b in (('__AIDE__', '<br><kbd>1</kbd> à <kbd>4</kbd> : changer d\'armure &nbsp; <kbd>R</kbd> : changer de royaume &nbsp; <kbd>T</kbd> : changer de tête'), ('__D__', json.dumps(d)), ('__W__', str(L.W)), ('__H__', str(L.H)), ('__C__', str(L.CX)), ('__P__', str(L.SOL))): t = t.replace(a, b)
    f = os.path.join(L.D, 'scene-gardes.html'); open(f, 'w').write(t); print('scene-gardes', len(t)//1024, 'Ko,', len(GENS), 'gardes,', len(TETES), 'têtes', pl.size)
