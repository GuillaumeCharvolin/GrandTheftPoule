"""Les tenues des métiers, de face, à choisir : python3 tenues.py -> art/patrons/tenues-1-terre.png
Une tenue est une grille de 21 colonnes (x de 6 à 26) sur les rangées 20 à 36 : une lettre par matière, le ton vient de la lumière du corps ;
en majuscule : le ton clair ; les lettres de SOMBRE : le ton foncé ; # : le trait noir ; _ : le corps tel quel."""
import sys; sys.dont_write_bytecode = True
import json, os
from PIL import Image, ImageDraw, ImageFont
import lambda_ as L, rotations as R, ile_tetes as I
from tetes import MAINS
from habiller import ROYAUME, ACCENT
hx = R.hx
M = dict(l='f4ecd8 d0c4a4 a09070', c='9a5c2c 6c3c18 40220c', t='e0c890 b89c64 80683c', w='fffaf0 e4d8c0 b0a084', f='ffffff e6e6ea b4b4c0', j='c8a468 98763c 64481c', b='8a7a64 665846 443a30', n='5a5450 3e3a38 262424', k='7a4a24 54300f 341c08', s='e0b060 b07c38 74481c', g='8c94a0 666e7a 444a54', y='ffe070 d8a030 98681c')
SOMBRE = dict(d='c', u='l', v='w', z='f', q='h', x='j', r='t', o='a')
TENUES = {
 'fermier': [
  ('1', 'tunique, manches\nretroussées', '''.....###########..... ....#ll#hlllh#ll#.... ...#lll#hhlhh#lll#... ...#lll#hhhhh#lll#... ...#uuu#hhhhh#uuu#... ...#mm#hhhhhhh#mm#... ....###yxyYyxy###.... ...#mm#hhhYhhh#mm#... ...#mm#hhhxhhh#mm#... ....###qhhqhhq###.... ......#bbb#bbb#...... ......#bbb#bbb#...... ......#jbb#bbj#...... ......#bbb#bbb#...... ......#kkk#kkk#...... ......#kkk#kkk#...... .......###.###.......'''),
  ('2', 'tablier de toile\net sabots', '''.....###########..... ....#hh#thhht#hh#.... ...#hhh#thhht#hhh#... ...#hhh#ttttt#hhh#... ...#qqq#ttttt#qqq#... ...#mm#httttth#mm#... ....###ccCcccc###.... ...#mm#tttTttt#mm#... ...#mm#trrrrrt#mm#... ....###trTtTrt###.... ......#trrrrrt#...... ......#ttttttt#...... ......#rtttttr#...... ......#bb###bb#...... .....#sSs#.#sSs#..... .....#sss#.#sss#..... ......###...###......'''),
  ('3', 'salopette', '''.....###########..... ....#ll#hlllh#ll#.... ...#lll#hlllh#lll#... ...#lll#YhhhY#lll#... ...#uuu#hqqqh#uuu#... ...#mm#hhqhqhh#mm#... ....###hhqqqhh###.... ...#mm#hhhhhhh#mm#... ...#mm#hhhhhhh#mm#... ....###hhh#hhh###.... ......#hhh#hhh#...... ......#hhh#hhh#...... ......#jjh#hhh#...... ......#qqq#qqq#...... ......#kkk#kkk#...... ......#kkk#kkk#...... .......###.###.......''')],
 'journalier': [
  ('1', 'gilet rapiécé,\npieds nus', '''.....###########..... ....#ll#hlllh#ll#.... ...#lll#hlulh#lll#... ...#lll#hlllh#lll#... ...#uuu#jjulh#uuu#... ...#ll#hjjulhh#ll#... ....###hhululh###.... ...#mm#hhlulyy#mm#... ...#mm##hlulh##mm#... ....###bbb#bbb###.... ......#bbb#bbb#...... ......#yyb#bbb#...... ......#bb###bb#...... ......#mm#.#mm#...... ......#mm#.#mm#...... ......#mmm#mmm#...... .......###.###.......'''),
  ('2', 'jute et corde,\nfoulard au cou', '''.....###########..... ....#jj#hhHhh#jj#.... ...#jjj#qhhhq#jjj#... ...#jjj#jqhqj#jjj#... ...#jjj#jjqjj#jjj#... ...#xx#jjjjjjj#xx#... ....###LlLuLlL###.... ...#mm#jjjuLjj#mm#... ...#mm#jjjuljj#mm#... ....###jxjujxj###.... ......#bbb#bbb#...... ......#bbb#bbb#...... ......#bbb#bbb#...... ......#jjj#jjj#...... ......#xkx#xkx#...... ......#kkk#kkk#...... .......###.###.......'''),
  ('3', 'chemise ouverte,\nceinture de tissu', '''.....###########..... ....#ll#lmmml#ll#.... ...#lll#llmll#lll#... ...#lll#lluml#lll#... ...#uuu#lluul#uuu#... ...#mm#lllulll#mm#... ....###hhHhhhh###.... ...#mm#qhhhhqh#mm#... ...#mm#lluluhh#mm#... ....###bbb#bhh###.... ......#bbb#bqh#...... ......#bbb#bbb#...... ......#jjj#jjj#...... ......#mm#.#mm#...... ......#kk#.#kk#...... ......#kkk#kkk#...... .......###.###.......''')],
 'berger': [
  ('1', 'gilet de mouton', '''.....###########..... ....#wW#whhhw#Ww#.... ...#wwww#whw#wWww#... ...#vwvw#whw#wvwv#... ...#hhh#wWhWw#hhh#... ...#hh#wvwhwvw#hh#... ....###WwwhwWw###.... ...#mm#vwvhvwv#mm#... ...#mm#wvw#wvw#mm#... ....###bbb#bbb###.... ......#bbb#bbb#...... ......#bbb#bbb#...... ......#ccc#ccc#...... ......#ccc#ccc#...... ......#kkk#kkk#...... ......#kkk#kkk#...... .......###.###.......'''),
  ('2', 'grande cape,\ncol de laine', '''.....###########..... ....#WwvwWYwvwWw#.... ...#hhwwvwvwvwwhh#... ...#hhhqlllllqhhh#... ..#hhhhqlllllqhhhh#.. ..#hhhhqlllllqhhhh#.. ..#hhhq#ccYcc#qhhh#.. ..#hhhq#lllll#qhhh#.. ..#hhqmm#lll#mmqhh#.. ..#qhq##b###b##qhq#.. ...#q##bbb#bbb##q#... ....#.#bbb#bbb#.#.... ......#bbb#bbb#...... ......#ccc#ccc#...... ......#kkk#kkk#...... ......#kkk#kkk#...... .......###.###.......'''),
  ('3', 'peau sur l\'épaule,\njambes de laine', '''.....###########..... ....#hh#hhhww#Ww#.... ...#hhh#hhwWw#wWw#... ...#hhh#hwwvw#wvw#... ...#hhh#wWwvh#vwv#... ...#hh#wwvwhhh#hh#... ....###cccYccc###.... ...#mm#hhhhhhh#mm#... ...#mm#hhhhhhh#mm#... ....###qhhqhhq###.... ......#bbb#bbb#...... ......#wWw#wWw#...... ......#cwc#cwc#...... ......#wcw#wcw#...... ......#kkk#kkk#...... ......#kkk#kkk#...... .......###.###.......''')],
 'meunier': [
  ('1', 'blouse blanche', '''.....###########..... ....#ff#hhhhh#ff#.... ...#fff#fhhhf#fff#... ...#fff#ffhff#fff#... ...#fff#fffff#fff#... ...#hh#fffffff#hh#... ....###hhHhhhh###.... ...#mm#fffffff#mm#... ...#mm#fffffff#mm#... ....###fzffzff###.... ......#fzffzff#...... ......#zzz#zzz#...... ......#bbb#bbb#...... ......#fbb#bbf#...... ......#kfk#kkf#...... ......#kkk#kkk#...... .......###.###.......'''),
  ('2', 'tablier et farine', '''.....###########..... ....#hh#fhhhf#hh#.... ...#hhh#fhhhf#hhh#... ...#fhh#fffff#hhf#... ...#mmm#fffff#mmm#... ...#mm#hfffffh#mm#... ....###zfzfzfz###.... ...#Fm#hfffffh#mF#... ...#mm#hfffffh#mm#... ....###hfffffh###.... ......#bfffffb#...... ......#bzfzfzb#...... ......#bb###bb#...... ......#bbb#bbb#...... ......#kfk#kkk#...... ......#kkk#kfk#...... .......###.###.......'''),
  ('3', 'toile de porteur\nsur les épaules', '''....#############.... ...#tTtttttttTttt#... ...#ttrttttttrttt#... ...#trr#ttttt#rrt#... ...#hhh##rtr##hhh#... ...#hh#hh#r#hh#hh#... ....###cccYccc###.... ...#mm#hFhhhhh#mm#... ...#mm#hhhhFhh#mm#... ....###qhhqhhq###.... ......#bbb#bbb#...... ......#bbb#bbb#...... ......#fbb#bbb#...... ......#bbb#bbf#...... ......#kkk#kfk#...... ......#kfk#kkk#...... .......###.###.......''')],
}
def verifie():
    for m, l in TENUES.items():
        for n, _, g in l:
            r = g.split(); assert len(r) == 17, (m, n, len(r))
            for y, s in enumerate(r):
                if len(s) != 21: print('largeur', m, n, 20+y, len(s), s)
def tenue(metier, i, royaume, tete):
    L.rendu('A'); L.TONS['main'] = T = MAINS[tete.get('peau', 'claire')]; im = L.perso('2', 'S', nu=True); p = im.load(); q = L.DERNIER['q']; place = L.DERNIER['tete']
    G = {k: [hx(c) for c in v.split()] for k, v in {**M, 'h': ROYAUME[royaume], 'a': ACCENT[royaume]+' '+ACCENT[royaume].split()[1]}.items()}; G['m'] = T
    for y in range(20, 40):
        for x in range(32): p[x, y] = (0, 0, 0, 0)
    for y, r in enumerate(TENUES[metier][i][2].split()):
        for i_, k in enumerate(r):
            x = 6+i_; z = q.get((x-L.CX, 20+y)) or q.get((x, 20+y)); t = z[4] if z else 1
            if k == '.': continue
            p[x, 20+y] = (0, 0, 0, 255) if k == '#' else G[SOMBRE[k]][2] if k in SOMBRE else G[k.lower()][0] if k.isupper() else G[k][t]
    return R.peindre(im, 'S', place=place, **tete)
def planche(metiers, nom, Z=7):
    gens, t = I.gens(), json.load(open(I.FIC)); CW, CH, TI, GA = 22, 34, 12, 26; W = GA+3*(3*CW+6); im = Image.new('RGBA', (W, (CH+TI)*len(metiers)), hx('5a8a3c')); g = ImageDraw.Draw(im); g.rectangle((0, 0, GA-1, im.height), fill=hx('16240f')); txt = []
    for j, m in enumerate(metiers):
        qui = [x for x in gens if x['role'] == m]; ou = [r for r in ('plaines', 'port', 'montagnes', 'hors') if any(x['royaume'] == r for x in qui)]; y0 = j*(CH+TI); txt.append((GA/2, y0+TI+CH/2, m, 30)); n = 0
        for i, (num, d, _) in enumerate(TENUES[m]):
            x0 = GA+3+i*(3*CW+6); g.rectangle((x0-1, y0+1, x0+3*CW, y0+TI+CH-2), fill=hx('4f7c34')); txt.append((x0+1.5*CW, y0+6.5, f'{m[0].upper()}{num}  '+d.replace('\n', ' '), 21))
            for a in range(3):                                 # seulement les royaumes où ce métier existe ; s'il n'y en a qu'un, trois habitants différents
                r = ou[a % len(ou)]; l = [x for x in qui if x['royaume'] == r]; x = l[(i*3+a) % len(l)]; k = I.dessin({**x, 'royaume': r}, t[x['id']]); im.alpha_composite(tenue(m, i, r, k).crop((5, 4, 27, 38)), (x0+CW*a, y0+TI))
    im = im.convert('RGB').resize((im.width*Z, im.height*Z), 0); g = ImageDraw.Draw(im)
    for x, y, s, c in txt: g.multiline_text((x*Z, y*Z), s, font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', c), fill='#ffd84a' if c > 25 else '#ffffff', anchor='mm', align='center')
    im.save(os.path.join(L.D, nom)); print(nom, im.size)
if __name__ == '__main__': verifie(); planche(('fermier', 'journalier', 'berger', 'meunier'), 'tenues-1-terre.png')
