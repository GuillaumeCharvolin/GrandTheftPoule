"""La tenue de base du garde, à choisir (26/12) : elle doit aller avec les protections. python3 gardes.py -> art/patrons/gardes-choix.png et gardes-choix-marche.gif"""
import sys; sys.dont_write_bytecode = True
import os
import lambda_ as L, tenues as T, tenues8 as U, protections as P
from PIL import Image, ImageDraw
hx = P.hx; ROYAUMES = ('plaines', 'port', 'montagnes')
# le torse de face (8 rangées ; 5 cases puis 7), de dos, de côté (l'arrière d'abord) ; les bras (droit, gauche) de l'épaule au poignet ; la jambe, de la hanche au pied
MODELES = {
 'G1': ('veste matelassée', 'aaaaa hqhqh hqhqh hqhqh hqhqhqh dddYddd hqhqhqh hqhqhqh', 'aaaaaaa hqhqhqh hqhqhqh hqhqhqh hqhqhqh ddddddd hqhqhqh hqhqhqh', 'aaaaaaa qhqhqhq qhqhqhq qhqhqhq qhqhqhq ddddddY qhqhqhq qhqhqhq', 'hqhqc', 'hqhqc', 'nnnkkkk'),
 'G2': ('tabard au chevron,\nmanches sombres', 'hhhhh hhahh hahah ahhha hhhhhhh cccYccc hhhhhhh aaaaaaa', 'hhhhhhh hhhahhh hhahahh hahhhah hhhhhhh ccccccc hhhhhhh aaaaaaa', 'hhhhhhh hhhhhhh hhhhhhh ahhhhha hhhhhhh ccccccY hhhhhhh aaaaaaa', 'nnnnc', 'nnnnc', 'nnnkkkk'),
 'G3': ('brigandine :\ncuir et clous,\npantalon vif', 'hchch cgcgc ccccc cgcgc ccccccc hhhYhhh cgcgcgc ccccccc', 'chchchc cgcgcgc ccccccc cgcgcgc ccccccc hhhhhhh cgcgcgc ccccccc', 'ccccccc gcgcgcg ccccccc gcgcgcg ccccccc hhhhhhY gcgcgcg ccccccc', 'hhhhc', 'hhhhc', 'hhhkkkk'),
 'G4': ('bandes de\nla garde royale', 'hahah hahah hahah hahah hhahahh dddYddd hhahahh hhahahh', 'hhahahh hhahahh hhahahh hhahahh hhahahh ddddddd hhahahh hhahahh', 'hhhhhhh hhhhhhh hhhhhhh hhhhhhh hhhhhhh ddddddY hhhhhhh hhhhhhh', 'hahac', 'hahac', 'hhhkkkk'),
 'G5': ('mi-parti :\ndeux couleurs', 'hhhaa hhhaa hhhaa hhhaa hhhhaaa dddYddd hhhhaaa hhhhaaa', 'aaahhhh aaahhhh aaahhhh aaahhhh aaahhhh ddddddd aaahhhh aaahhhh', {'E': 'hhhhhhh hhhhhhh hhhhhhh hhhhhhh hhhhhhh ddddddY hhhhhhh hhhhhhh', 'O': 'aaaaaaa aaaaaaa aaaaaaa aaaaaaa aaaaaaa Yaddddd aaaaaaa aaaaaaa'.replace('Yaddddd', 'Yoooooo'.replace('o', 'd'))}, 'aaaac', 'hhhhc', 'nnnkkkk'),
 'G6': ('tunique,\nlarge écharpe', 'aahhh haahh hhaah hhhaa hhhhhaa dddYdaa hhhhhha hhhhhhh', 'hhhhhaa hhhhaah hhhaahh hhaahhh haahhhh aaddddd ahhhhhh hhhhhhh', {'E': 'hhhhhha hhhhhhh hhhhhhh hhhhhhh hhhhhhh ddddddY hhhhhhh hhhhhhh', 'O': 'hhhhhhh hhhhhhh hhhhhhh hhhhhhh aahhhaa Yaaaaad hhhhhhh hhhhhhh'}, 'hhhhc', 'hhhhc', 'nnnkkkk')}
for k, (_, f, d, e, bd, bg, j) in MODELES.items():
    f = f.split(); r = ['.....###########.....', f'....#{bd[0]*2}#{f[0]}#{bg[0]*2}#....', *[f'...#{bd[i]*3}#{f[i]}#{bg[i]*3}#...' for i in (1, 2, 3)], f'...#{bd[4]*2}#{f[4]}#{bg[4]*2}#...', f'....###{f[5]}###....', *[f'...#mm#{f[i]}#mm#...' for i in (6, 7)], f'....###{j[0]*3}#{j[0]*3}###....', *[f'......#{j[i]*3}#{j[i]*3}#......' for i in range(1, 7)], '.......###.###.......']
    T.TENUES[k] = [('1', _, ' '.join(r))]; U.CHOIX[k] = 0; U.RETENUES[k] = 0; e = e if isinstance(e, dict) else {'E': e}; U.VARIANTES[k] = [('a', _, {'N': d, **e})]; U.MEMBRES[k] = (bd, bg, j)
U.DISSYM |= {'G5', 'G6'}
QUI = {r: next(i for i, x in sorted(P.gens.items(), key=lambda c: U.COURTES.index(P.tt[c[0]]['coupe']) if P.tt[c[0]]['coupe'] in U.COURTES else 99) if x['role'] == 'garde' and x['royaume'] == r) for r in ROYAUMES}
def un(k, r, dir, niv, pas=0, marche=None): return P.porte(k, r, dir, niv, 0, pas, marche, qui=QUI[r])
LIGNES = [('garde', "aujourd'hui"), *[(k, m[0]) for k, m in MODELES.items()]]
def planche():
    CW, CH, GA, TI = 24, 36, 34, 14; im = Image.new('RGBA', (GA+CW*12, TI+CH*len(LIGNES)), hx('4f7c34')); g = ImageDraw.Draw(im); txt = []; g.rectangle((0, 0, GA-1, im.height), fill=hx('16240f')); g.rectangle((0, 0, im.width, TI-1), fill=hx('16240f'))
    for a, r in enumerate(ROYAUMES):
        txt.append((GA+CW*(4*a+2), 4, r, 18, '#ffffff')); txt += [(GA+CW*(4*a+k+.5), 10, n, 15, '#ffd84a') for k, n in enumerate(('sans', '1', '2', '3'))]
    for j, (k, nom) in enumerate(LIGNES):
        y = TI+CH*j; txt.append((GA/2, y+CH/2, (k+'\n' if k in MODELES else '')+nom, 17, '#ffffff'))
        for a, r in enumerate(ROYAUMES):
            for n in range(4): im.alpha_composite(un(k, r, 'S', n).crop((4, 3, 28, 38)), (GA+CW*(4*a+n), y))
        g.rectangle((GA, y+CH-1, im.width, y+CH-1), fill=hx('5a8a3c'))
    for a in (1, 2): g.rectangle((GA+CW*4*a-1, 0, GA+CW*4*a, im.height), fill=hx('16240f'))
    im = P.ecrit(im, txt, 6); im.save(os.path.join(L.D, 'gardes-choix.png')); print(im.size)
def anime(nom, cases, CW=26, CH=37, Z=5):
    """cases : les lignes, chacune une liste de fonctions pas -> image"""
    f = []
    for i in range(8):
        im = Image.new('RGBA', (CW*len(cases[0]), CH*len(cases)), hx('4f7c34'))
        for j, l in enumerate(cases):
            for k, c in enumerate(l): im.alpha_composite(c(i).crop((3, 3, 29, 39)), (CW*k, CH*j))
        f.append(im.convert('RGB').resize((im.width*Z, im.height*Z), 0))
    pal = f[0].quantize(255, dither=0); g = [x.quantize(palette=pal, dither=0) for x in f]; g[0].save(os.path.join(L.D, nom), save_all=True, append_images=g[1:], duration=80, loop=0); f[0].save('/tmp/claude-0/s/817795955648/scratchpad/'+nom[:-3]+'png')
if __name__ == '__main__':
    planche()
    anime('gardes-choix-marche.gif', [[lambda i, k=k, d=d, r=ROYAUMES[j % 3]: un(k, r, d, 0, i, 'V1') for d in L.DIRS] for j, (k, _) in enumerate(LIGNES[1:])])
    anime('sacs-retenus-marche.gif', [[lambda i, me=me, r=r, s=s, d=d: P.porte(me, r, d, 0, s, i, 'V1') for d in L.DIRS] for me, r, s in (('fermier', 'plaines', 1), ('mineur', 'port', 1), ('chevalier', 'montagnes', 1), ('marchand', 'plaines', 3), ('marchand', 'port', 3), ('marchand', 'montagnes', 3))])
