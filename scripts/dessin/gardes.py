"""La tenue de base du garde, à choisir (26/12) : elle doit aller avec les protections. python3 gardes.py -> art/patrons/gardes-choix.png et gardes-choix-marche.gif"""
import sys; sys.dont_write_bytecode = True
import os
import lambda_ as L, tenues as T, tenues8 as U, protections as P
from PIL import Image, ImageDraw
hx = P.hx; ROYAUMES = ('plaines', 'port', 'montagnes')
# le torse de face (8 rangées ; 5 cases puis 7), de dos, de côté (l'arrière d'abord) ; les bras (droit, gauche) de l'épaule au poignet ; la jambe, de la hanche au pied
MODELES = {      # G8 plaît (26/12) : la cotte de mailles sous une tunique du royaume, et ses variantes ; une seule couleur du royaume. M : des mailles
 'G8': ('la tunique\nde départ', 'MMMMM MhhhM hhhhh hhhhh hhhhhhh cccYccc hhhhhhh MMMMMMM', 'MMMMMMM MhhhhhM hhhhhhh hhhhhhh hhhhhhh ccccccc hhhhhhh MMMMMMM', 'MMMMMMM hhhhhhh hhhhhhh hhhhhhh hhhhhhh ccccccY hhhhhhh MMMMMMM', 'MMMMc', 'nnnkkkk'),
 'G8a': ('encolure en V', 'hMMMh hMMMh hhMhh hhhhh hhhhhhh cccYccc hhhhhhh MMMMMMM', 'hhhhhhh hhhhhhh hhhhhhh hhhhhhh hhhhhhh ccccccc hhhhhhh MMMMMMM', 'hhhhhhM hhhhhhh hhhhhhh hhhhhhh hhhhhhh ccccccY hhhhhhh MMMMMMM', 'MMMMc', 'nnnkkkk'),
 'G8b': ('baudrier de cuir\nen travers', 'ccMMM hcchM hhcch hhhcc hhhhhcc cccYccc hhhhhhh MMMMMMM', 'MMMMMcc Mhhhcch hhhcchh hhcchhh hcchhhh ccccccc hhhhhhh MMMMMMM', {'E': 'cccMMMM hhhhhhh hhhhhhh hhhhhhh hhhhhhh ccccccY hhhhhhh MMMMMMM', 'O': 'MMMMMMM hhhhhhh hhhhhhh hhhhhhh chhhhhc Yaccccc hhhhhhh MMMMMMM'.replace('Ya', 'Yc')}, 'MMMMc', 'nnnkkkk'),
 'G8c': ('tunique courte,\njupe de mailles', 'MMMMM MhhhM hhhhh hhhhh hhhhhhh dddYddd MMMMMMM MMMMMMM', 'MMMMMMM MhhhhhM hhhhhhh hhhhhhh hhhhhhh ddddddd MMMMMMM MMMMMMM', 'MMMMMMM hhhhhhh hhhhhhh hhhhhhh hhhhhhh ddddddY MMMMMMM MMMMMMM', 'MMMMc', 'nnnkkkk'),
 'G8d': ('épaules et col\nde cuir', 'ccccc cchcc hhhhh hhhhh hhhhhhh cccYccc hhhhhhh MMMMMMM', 'ccccccc ccchccc hhhhhhh hhhhhhh hhhhhhh ccccccc hhhhhhh MMMMMMM', 'ccccccc ccccccc hhhhhhh hhhhhhh hhhhhhh ccccccY hhhhhhh MMMMMMM', 'ccMMc', 'nnnkkkk'),
 'G8e': ('manches courtes,\npantalon assorti', 'MMMMM hMMMh hhhhh hhhhh hhhhhhh cccYccc hhhhhhh MMMMMMM', 'MMMMMMM hhhhhhh hhhhhhh hhhhhhh hhhhhhh ccccccc hhhhhhh MMMMMMM', 'MMMMMMM hhhhhhh hhhhhhh hhhhhhh hhhhhhh ccccccY hhhhhhh MMMMMMM', 'hhMMc', 'qqqkkkk'),
 'G8f': ('casaque ouverte\nsur les mailles', 'hMMMh hhMhh hhMhh hhMhh hhhMhhh cccYccc hhhMhhh hhMMMhh', 'hhhhhhh hhhhhhh hhhhhhh hhhhhhh hhhhhhh ccccccc hhhMhhh hhMMMhh', 'hhhhhhM hhhhhhM hhhhhhM hhhhhhM hhhhhhM ccccccY hhhhhhM hhhhhhM', 'MMMMc', 'bbbkkkk')}
def tr(b, i, n): return ''.join('Gg'[(x+i) % 2] for x in range(n)) if b[i] == 'M' else b[i]*n
def mailles(g, dx=0): return ' '.join(''.join('Gg'[(x+y+dx) % 2] if c == 'M' else c for x, c in enumerate(r)) for y, r in enumerate(g.split()))
MODELES = {k: (n, mailles(f), mailles(d), {a: mailles(x) for a, x in (e if isinstance(e, dict) else {'E': e}).items()}, b, b, j) for k, (n, f, d, e, b, j) in MODELES.items()}
for k, (_, f, d, e, bd, bg, j) in MODELES.items():
    f = f.split(); r = ['.....###########.....', f'....#{tr(bd,0,2)}#{f[0]}#{tr(bg,0,2)}#....', *[f'...#{tr(bd,i,3)}#{f[i]}#{tr(bg,i,3)}#...' for i in (1, 2, 3)], f'...#{tr(bd,4,2)}#{f[4]}#{tr(bg,4,2)}#...', f'....###{f[5]}###....', *[f'...#mm#{f[i]}#mm#...' for i in (6, 7)], f'....###{j[0]*3}#{j[0]*3}###....', *[f'......#{j[i]*3}#{j[i]*3}#......' for i in range(1, 7)], '.......###.###.......']
    T.TENUES[k] = [('1', _, ' '.join(r))]; U.CHOIX[k] = 0; U.RETENUES[k] = 0; e = e if isinstance(e, dict) else {'E': e}; U.VARIANTES[k] = [('a', _, {'N': d, **e})]; U.MEMBRES[k] = (bd, bg, j)
QUI = {r: next(i for i, x in sorted(P.gens.items(), key=lambda c: U.COURTES.index(P.tt[c[0]]['coupe']) if P.tt[c[0]]['coupe'] in U.COURTES else 99) if x['role'] == 'garde' and x['royaume'] == r) for r in ROYAUMES}
def un(k, r, dir, niv, pas=0, marche=None): return P.porte(k, r, dir, niv, 0, pas, marche, qui=QUI[r])
U.DISSYM.add('G8b')
LIGNES = [*[(k, m[0]) for k, m in MODELES.items()], ('chevalier', 'pour comparer :\nle chevalier')]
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
    anime('gardes-choix-marche.gif', [[lambda i, k=k, d=d, r=ROYAUMES[j % 3]: un(k, r, d, 0, i, 'V1') for d in L.DIRS] for j, (k, _) in enumerate(LIGNES[:-1])])
