"""Les emblèmes à choisir (R, 28/12). Les montagnes ont pris l'ours (`fort.TETE`) ; reste la guilde, qui « ne vole pas la poule » : aucune bête qui mange les poules, pas de noir.
Le renard (plaines), le vison (port) et l'ours (montagnes) sont trois voleurs de poules ; Brichemer le cerf vient, comme le renard, l'ours et Ysengrin, du Roman de Renart. Un sanglier essayé : un casque, en petit. Chaque bête est une demi-tête (la dernière colonne est l'axe) ; un objet est dessiné en entier. D l'or, I l'or sombre, W le clair, E l'œil, N le museau, comme dans `fort.TETE`. python3 emblemes.py → art/kit/emblemes.png"""
import sys; sys.dont_write_bytecode = True
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image
import fort as FO
GUILDE = {'le cerf': """
D...D......
D...D..D...
DD..D..D...
.D..DD.D...
.DD.DD.D...
..DDDDDD...
...IDDDD...
.....IDD...
......DDD..
WD....IDDDD
DWWD..DDDDD
.DWWDDDDDDD
..IDDDDDIDD
...IIDDDIDD
.....DEEDDD
.....IDEDDD
.....IIDDDW
......IDDDW
......IIDWW
.......IDWW
.......IWNN
.......IWNN
........IWW""", "l'abeille": """
........D..
.........D.
.........DD
........DDD
.......DEDD
..WWW..DEDD
WWWWWW.IDDD
WWWWWWWDDDD
WWWWWWWDDDD
.WWWWWWIDDD
...WWWW.IID
..WWWW.NNNN
.WWWW.DDDDD
WWWWW.DDDDD
WWWW..NNNNN
.WW...DDDDD
......IDDDD
.......NNNN
.......IDDD
........IDD
.........NN
..........D""", "l'écureuil": """
............DDDD...
..........DDDDDDD..
..D......DDDIIDDDD.
..DD.....DDI..IDDDD
.DDDD....DD....IDDD
DDDDDD....D....IDDD
DDEDDDD........IDDD
NDDDDDD.......IDDDD
.WWDDDDD.....IDDDDD
...WDDDDD...IDDDDD.
..WWWDDDDD.IDDDDD..
DDIWWWDDDDDIDDDD...
WDDDWWDDDDDIDDD....
DD..WWWDIDDIDDD....
....WWDIDDDDIDD....
....WWDIDDDDIDD....
.....WDIDDDDID.....
....IDDDIIIII......
...DDDDDDDDD.......""", 'la pie, en or': """
...........DDD...
..........DDDDD..
.........DDDEDDI.
.........DDDDDDID
.........DDDDDDDD
........IDDDDI..D
.......IIWWWWD...
......IIWWWWWD...
.....IIIIWWWWW...
....IWWIIIWWWW...
...IIIWWIIWWWW...
...IIIIIIIWWW....
..IIIIIIIWWW.....
..IIII.IWWW......
.IIII...I.I......
.III....I.I......
IIII..DDDDDDDD...
III...IIIIIIII...
II..............."""}
def banniere(G, pays, h=58):
    """la bannière du royaume (`fort.etendard`), avec cet emblème"""
    t = FO.TETE; garde = dict(t); t[pays] = G
    try: return FO.etendard(pays, h, entier=len(G.strip().split()[-1]) > 12 or 'K' in G or 'WWWD.' in G)
    finally: t.clear(); t.update(garde)
def planche():
    from base import ecrit
    Z = 4; o = Image.new('RGBA', ((len(GUILDE)*70+14)*Z, 152*Z), (46, 104, 34, 255)); L = []
    for k, (nom, G) in enumerate(GUILDE.items()):
        x, y = 12+k*70, 24; i = banniere(G, 'guilde'); m = Image.fromarray(FO.STYLE['face'](58, 78, 21).astype('uint8')).convert('RGBA').resize((58*Z, 78*Z), 0); o.paste(m, (x*Z, y*Z))
        i4 = i.resize((i.width*Z, i.height*Z), 0); o.alpha_composite(i4, (x*Z+(58*Z-i4.width)//2, y*Z+8*Z)); L.append((x*Z, (y+80)*Z, f'{"ABCDE"[k]}. {nom}')); o.alpha_composite(i, (x*Z+20, (y+90)*Z)); o.alpha_composite(i.resize((i.width*2, i.height*2), 0), (x*Z+90, (y+90)*Z))
    ecrit(o, 12*Z, 20, 'La guilde', 22); [ecrit(o, x, y, t, 17) for x, y, t in L]; return o
if __name__ == '__main__': o = planche(); o.convert('RGB').save(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'art', 'archives', 'refuses', 'kit', 'emblemes.png')); print(o.size)
