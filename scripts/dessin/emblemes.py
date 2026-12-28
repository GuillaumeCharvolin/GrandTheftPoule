"""Les emblèmes à choisir (R, 28/12 : « est ce que ya pas un autre prédateur terrestre ? Peut-être un loup ? Ou mieux si tu trouves mieux » ; « j'aimerais bien des emblèmes pour la guilde, tu me proposes quoi ? »).
Le renard (plaines) et le vison (port) sont deux voleurs de poules : la même famille continue. Chaque bête est une demi-tête (la dernière colonne est l'axe) ; un objet est dessiné en entier. D l'or, I l'or sombre, W le clair, E l'œil, N le museau, comme dans `fort.TETE`. python3 emblemes.py → art/kit/emblemes.png"""
import sys; sys.dont_write_bytecode = True
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image
import fort as FO
LOUP = """
.D.......
.DD......
.DID.....
.DIID...D
.DIIDDDDD
.DDIDDDID
DDDDDDDID
DDDDDDDID
DWEEDDDID
IDWEEDDDD
IIDDDDDDW
.IIDDDDWW
IIIDDWDWW
..IIDWWWN
...IIWWNN
....IIWWN
......IWW
.......II"""
MONTAGNES = {"l'ours": """
.DDD.....
DDIDD....
DIIIDDDDD
DDIDDDDDD
.DDDDDDDD
.DIIDDDDD
DDDIIDDDD
DDDEEIDDD
DDDDDDDWW
IDDDDWWWN
IDDDDWNNN
.IDDDWWNN
.IDDWWWWN
.IDDWNNNN
..IDWNWNN
..IIDWNNN
....IIWWW""", 'le loup': LOUP, 'le lynx': """
W.........
.W........
.DD.......
.DID......
.DIID.....
.DDIDDDDDD
..DDDDIDDI
..DDDDDIDI
..DDDDDDDD
.WDWEEDDDD
.WWDWEDDDD
WWWDDDDDWW
WWWWDDDWNN
WWWWWWWWWN
.WWW.WWWWW
.WW...WWWW
..W....DDD"""}
GUILDE = {'la pie': """
...........KKK...
..........KKKKK..
.........KKKWKKI.
.........KKKKKKID
.........KKKKKKDD
........KKKKKK..D
.......KKWWWWK...
......KKWWWWWK...
.....KKKKWWWWW...
....KWWKKKWWWW...
...KKKWWKKWWWW...
...KKKKKKKWWW....
..KKKKKKKWWW.....
..KKKK.KWWW......
.KKKK...I.I......
.KKK....I.I......
KKKK..DDDDDDDD...
KKK...IIIIIIII...
KK...............""", 'la balance': """
.......DDD.......
......DD.DD......
.......DDD.......
........D........
..DDDDDDDDDDDDD..
..D.....D.....D..
.D.D....D....D.D.
.D.D....D....D.D.
.D.D....D...WWWD.
D...D...D...WWW.D
D.D.D...D..WWWWWD
DDDDD...D..WWWWWD
DDDDDDD.D.DDDDDDD
.IIIII..D..IIIII.
........D........
.......DDD.......
.....DDDDDDD.....
.....IIIIIII.....""", 'le loup d’Ysengrin': LOUP}
def banniere(G, pays, h=58):
    """la bannière du royaume (`fort.etendard`), avec cet emblème"""
    t = FO.TETE; garde = dict(t); t[pays] = G
    try: return FO.etendard(pays, h, entier=len(G.strip().split()[-1]) > 12 or 'K' in G or 'WWWD.' in G)
    finally: t.clear(); t.update(garde)
def planche():
    from base import ecrit
    Z = 4; o = Image.new('RGBA', (430*Z, 156*Z), (46, 104, 34, 255)); L = []
    for j, (titre, E, pays) in enumerate((('Les montagnes', MONTAGNES, 'montagnes'), ('La guilde', GUILDE, 'guilde'))):
        T = []
        for k, (nom, G) in enumerate(E.items()):
            x, y = 12+k*70+j*215, 28; mur = FO.STYLE['face'](58, 78, 21) if 'face' in FO.STYLE else None
            i = banniere(G, pays)
            m = Image.fromarray(mur.astype('uint8')).convert('RGBA').resize((58*Z, 78*Z), 0) if mur is not None else None
            if m: o.paste(m, (x*Z, y*Z))
            i4 = i.resize((i.width*Z, i.height*Z), 0); o.alpha_composite(i4, (x*Z+(58*Z-i4.width)//2, y*Z+8*Z)); L.append((x*Z, (y+80)*Z, f'{"ABCDEF"[k+3*j]}. {nom}')); o.alpha_composite(i, (x*Z+20, (y+90)*Z)); o.alpha_composite(i.resize((i.width*2, i.height*2), 0), (x*Z+90, (y+90)*Z))
        ecrit(o, (12+j*215)*Z, 20, titre, 22)
    [ecrit(o, x, y, t, 17) for x, y, t in L]; return o
if __name__ == '__main__': o = planche(); o.convert('RGB').save(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'art', 'kit', 'emblemes.png')); print(o.size)
