# REFUSÉ PAR GUILLAUME, NE PAS REPRENDRE : le raid et le monstre (2/1/2027 ; `reserve.md`). Gardé seulement parce que d'autres programmes ou le plan s'en servent encore, ou pour mémoire.
"""La guerre : un raid devant la porte d'un royaume. La troupe arrive groupée derrière son capitaine, les gardes de la porte se jettent sur elle, trois duels ; boum, deux tombent ; chacun emporte celui qu'il a pris (la règle du jeu), les autres rompent.
Rien de nouveau : la course, le coup, la chute et le porté de `vie.py`, à plusieurs. python3 batailles.py [noms] -> raid.gif, monstre.gif ; python3 batailles.py vue <png> raid <t,t,…> [k] [colonnes]"""
import sys; sys.dont_write_bytecode = True
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from moments import *
from moments import va, marche, SURSAUT
import functools
def court(im, x, y, qui, vue, t):
    """courir l'arme à la main : la marche, plus vite, et l'épée tenue comme en garde"""
    pas = (t*3//4) % 8; s = 1 if vue == 'E' else -1; pose_(im, x, y, qui, vue, pas); h = (0, 1, 1, 0)[pas % 4]; mx, my = round(x)+s*8-(s < 0), round(y)-13-h; colle(im, mx, my, O.dessin('épée', 3, s, 22.5)); colle(im, mx, my, main(qui))
def garde_(im, x, y, qui, vue, j=0): frappe(im, x+(1 if vue == 'E' else -1)*j, y, qui, vue, 0)
def emporte(im, k, x, y, g, b, s, part, but, vite=2.3):
    """g a frappé, b tombe (il y a k images) ; il s'approche, s'accroupit, le charge sur ses épaules et part avec lui vers `but` (à gauche ou à droite : `part`) ; (x, y) : les pieds de g ; s : de quel côté il a frappé"""
    v = 'E' if s > 0 else 'O'; X = x+s*44
    if k < 30: return [(y-1, lambda: assomme(im, x+s*31, y, b, 'O' if s > 0 else 'E', k, s=s)), (y, lambda: frappe(im, x, y, g, v, k+V.IMPACT))]
    if k < 44: u = va(k, 30, 44); return [(y-1, lambda: assomme(im, x+s*31, y, b, 'O' if s > 0 else 'E', k, s=s)), (y-8*u-.5, lambda: marche(im, x+s*u*44, y-round(u*7), g, v, k))]
    if k < 60: return [(y-1, lambda: assomme(im, x+s*31, y, b, 'O' if s > 0 else 'E', k, s=s, astres=k < 50)), (y-8.5, lambda: accroupi(im, X, y-7, g, v, b=(4, 7, 7, 7, 7, 7, 7, 7)[min(7, (k-44)//2)]))]
    if k < 66:
        h = round((k-60)*1.2); w = y-7+h
        def leve(): pose_(im, X, w, g, v); im.alpha_composite(couche(b, s if k < 63 else -part), (round(X+s*(5-h*.7))-16, y-22-h)); [colle(im, X+u, y-h-3, main(g)) for u in (-4, 9)]
        return [(y, leve)]
    l = math.hypot(but[0]-X, but[1]-y); u = min(1, (k-66)*vite/l); xx, yy = X+(but[0]-X)*u, round(y+(but[1]-y)*u); return [(yy, lambda: V.porte(im, xx, yy, g, b, k-66, s=part, marche=u < 1) if xx > -40 else None)]
@functools.lru_cache(None)
def porte_royale():
    s = Lieu(30, 16); s.trait('route', [(20.6, 5), (20.6, 9.4), (16, 11.2), (8, 11.2), (-1, 11.2)], 3); s.bat('muraille', 330, 122, 2, 'plaines'); s.arbres(('1B', 40, 90), ('1C', 118, 72), ('2A', 452, 222), ('1E', 188, 90)); s.fleurs(76, 128, 6, 3); s.fleurs(410, 150, 6, 5); return s
LIGNES = (142, 178, 212); PLACES = (196, 164, 214); MELEE, TOUR = 60, 26; FIN = MELEE+4*TOUR+V.IMPACT      # le coup qui décide
def raid(t):
    s = porte_royale(); im = SO.terrain(np.array(s.carte)).copy(); L = [(y, k, lambda f=f: f(im)) for y, k, f in s.L]; A_ = [Q(i) for i in ('ida_roide', 'brunehaut_poingdacier', 'odo_tranchemont')]; D = [Q(i) for i in ('thibaut_lagrille', 'hugo_ferrand', 'agnes_rudebrise')]; dec = (9, 0, 17); C = []
    for i, y in enumerate(LIGNES):
        a, d = A_[i], D[i]; XA = PLACES[i]; XD = XA+31; u = t-MELEE-dec[i]; fin = FIN+dec[i]
        if t < MELEE+dec[i]:
            xa = -34-(30, 0, 44)[i]+t*5; k = va(t, 24, 46); x0, y0 = ((296, 146), (330, 148), (362, 146))[i]; xd, yd = x0+(XD-x0)*k, y0+(y-y0)*k; j = (t//4) % 2 if t >= 48 else 0
            L.append((y, 90, lambda a=a, xa=xa, y=y, j=j, XA=XA: court(im, xa, y, a, 'E', t) if xa < XA else garde_(im, XA, y, a, 'E', j)))
            L.append((yd, 91, lambda d=d, xd=xd, yd=round(yd), k=k, j=j: (garde_(im, xd, yd, d, 'O', j if k else 0) if k in (0, 1) else court(im, xd, yd, d, 'O', t))))
            if i == 1 and 14 <= t < 26: C.append(lambda: colle(im, 330, 148-42-(2 if t < 17 else 0), SURSAUT))
        elif t < fin or i == 0:
            n, w = divmod(u, TOUR); qui_a = n % 2 == (0 if i != 2 else 1); c = w-V.IMPACT      # chacun son tour
            if i == 0 and t >= FIN+22:      # le capitaine est pris ou a pris : on rompt ; il recule de trois pas, se retourne et court ; l'autre le laisse filer
                r = t-FIN-22; xa = XA-min(r, 14)*1.2-max(0, r-14)*4.4; L.append((y, 90, lambda a=a, xa=xa, r=r, y=y: (garde_(im, xa, y, a, 'E') if r < 14 else court(im, xa, y, a, 'O', t)) if xa > -40 else None)); xd = XD-8*va(r, 16, 24)
                L.append((y, 91, lambda d=d, xd=xd, y=y: garde_(im, xd, y, d, 'O') if r < 60 else pose_(im, xd, y, d, 'O' if r < 90 else 'S')))
            else:
                P, S_ = (XA, a, 'E', 1), (XD, d, 'O', -1); P, S_ = (P, S_) if qui_a else (S_, P)
                L.append((y, 91, lambda P=P, w=w, y=y: frappe(im, P[0], y, P[1], P[2], w))); L.append((y, 90, lambda S_=S_, c=c, y=y, e=P[3]: encaisse(im, S_[0], y, S_[1], S_[2], c, (e, 0)) if 0 <= c < 6 else garde_(im, S_[0], y, S_[1], S_[2])))
                if 0 <= c < 5: C.append(lambda P=P, S_=S_, c=c, y=y: choc(im, S_[0]+(-8 if P[3] > 0 else 8), y-16, c))
        else:
            k = t-fin; g, b, x, sens, part = (a, d, XA, 1, -1) if i == 1 else (d, a, XD, -1, 1); L += [(q, 92, f) for q, f in emporte(im, k, x, y, g, b, sens, part, (-60, y) if part < 0 else (330, 150))]
            if k < 5: C.append(lambda x=x, sens=sens, k=k, y=y: choc(im, x+sens*23, y-16, k))
    [f() for _, _, f in sorted(L, key=lambda q: q[:2])]; [f() for f in C]; return im.crop((0, 0, 480, 240))
# ─── la nuit, un monstre sort de son antre ───
import betes as BT
@functools.lru_cache(None)
def sous_bois():
    s = Lieu(26, 14, 'noire'); s.trait('chemin', [(-1, 9.6), (9, 9.6), (17, 9.4), (27, 9.4)], 3); s.zone('herbe', [(17, 4), (22, 4), (24, 7), (24, 12), (18, 13), (15, 9)]); s.arbres(('8A', 150, 78), ('8F', 226, 70), ('2B', 372, 84), ('8E', 20, 218), ('8B', 396, 220)); s.bat('reverbere', 300, 124, 1); return s
YA, NUIT_ = 160, 201      # la ligne du combat ; le coup qui décide
def monstre(t):
    """la nuit : deux yeux s'ouvrent au fond de l'antre, le monstre sort ; elle court prévenir le garde sous la lanterne ; il mord une fois, prend un coup, bondit encore, et boum ; elle reprend sa route"""
    s = sous_bois(); sol = SO.terrain(np.array(s.carte)); im = sol.copy(); elle, g = Q('gwenola_serpolet'), Q('soazig_rivage'); C = []; ouvert = 48 <= t < 52 or 57 <= t < 68
    L = [(y, k, lambda f=f: f(im)) for y, k, f in s.L]; a, ox, oy = DE.antre(var=2 if ouvert else 1); L.append((100, 50, lambda: im.alpha_composite(a, (70-ox, 100-oy))))
    def lui():
        if t < 66: return
        if t < 86: u = va(t, 66, 86); BT.pose(im, 72+u*30, 108+u*44, BT.loup('SE', t//2 % 8, robe='noir'))
        elif t < 96: BT.pose(im, 102, 152, BT.loup('E', geste='guette', robe='noir'))
        elif t < 126: u = va(t, 96, 126); BT.pose(im, 102+u*108, 152+u*(YA-152), BT.loup('E', t*3//4 % 8, robe='noir'))
        elif t < 156: BT.attaque(im, 210, YA, 'E', t-126, 'noir') if t < 150 else BT.pose(im, 232, YA, BT.loup('E', robe='noir'))
        elif t < 180: k = t-167; r = (8, 11, 10, 10)[k] if 0 <= k < 4 else 10+12*va(k, 4, 12) if k >= 4 else 0; BT.pose(im, 232-r, YA, BT.loup('E', None if k < 4 or k >= 12 else t//2 % 8, geste='elan' if 0 <= k < 4 else None, robe='noir'))
        elif t < NUIT_: BT.attaque(im, 210, YA, 'E', t-183 if t >= 183 else 0, 'noir')
        else: BT.tombe(im, 226-min(t-NUIT_, 5)*2, YA, 'E', t-NUIT_, 'noir', s=-1)
    L.append((YA if t >= 96 else 101+max(0, t-66)*2.4, 90, lui))
    def garde():
        x = 266
        if t < 112: pose_(im, 322, 150, g, 'O' if t >= 98 else 'S')
        elif t < 126: u = va(t, 112, 126); court(im, 322-u*56, round(150+u*(YA-150)), g, 'O', t)
        elif 144 <= t < 150: encaisse(im, x, YA, g, 'O', t-144, (1, 0))
        elif t < 150: garde_(im, x, YA, g, 'O')
        elif t < 184: frappe(im, x, YA, g, 'O', t-156)
        elif t < 238: frappe(im, x, YA, g, 'O', t-NUIT_+V.IMPACT)
        elif t < 260: u = va(t, 238, 260); marche(im, x+u*56, round(YA+u*(150-YA)), g, 'E', t)
        else: pose_(im, 322, 150, g, 'S')
    L.append((YA+.5 if 112 <= t < 240 else 150, 91, garde))
    def court_(x0, x1, a, b, y, vue): marche(im, x0+(x1-x0)*va(t, a, b), y, elle, vue, round(t*1.5) if vue == 'E' else t)
    def cueilleuse():
        y = 172
        if t < 76: court_(366, 154, 0, 76, y, 'O')
        elif t < 90: k = t-76; saute(im, 154, y, elle, 'O', (0, 3, 5, 6, 5, 3)[k] if k < 6 else 0, 0 if k < 6 else None); 2 <= k and C.append(lambda: colle(im, 154, y-40-(2 if k < 4 else 0), SURSAUT))
        elif t < 120: court_(154, 300, 90, 120, y, 'E')
        elif t < 236: k = (t-205) % 9; saute(im, 300, y, elle, 'O', (0, 2, 4, 5, 4, 2, 0, 0, 0)[k] if 205 <= t < 223 else 0, None)
        else: court_(300, -30, 236, 354, y, 'O')
    L.append((172, 92, cueilleuse)); [f() for _, _, f in sorted(L, key=lambda q: q[:2])]
    if 100 <= t < 112: C.append(lambda: colle(im, 322, 150-40-(2 if t < 103 else 0), SURSAUT))
    for q, x in ((144, 258), (167, 240), (NUIT_, 236)):
        if 0 <= t-q < 5: C.append(lambda x=x, q=q: choc(im, x, YA-14, t-q))
    import nuit as NU
    jour = np.array(im.convert('RGB')).astype(int); n = np.array(NU.nuit(im, [(x, y, r*IL_U) for x, y, r in s.feux], .95).convert('RGBA')); rouge = np.any([(jour == hx(c)[:3]).all(-1) for c in ('ff5a20', 'b82410')], axis=0) & (jour != np.array(sol.convert('RGB'))).any(-1); n[rouge, :3] = jour[rouge]; im = Image.fromarray(n).copy(); [f() for f in C]; return im
IL_U = 106.7      # l'île resserrée d'un tiers (`ile.py`) : ce que porte une lanterne
SCENES = {'raid': (raid, 350), 'monstre': (monstre, 356)}
if __name__ == '__main__':
    v = sys.argv[1:]
    if v[:1] == ['vue']: f = SCENES[v[2]][0]; I = [f(int(t)) for t in v[3].split(',')]; k, c = (int(q) for q in (v[4:6]+['2', '2'][len(v)-4:])); W = Image.new('RGB', ((I[0].width*k+6)*c, (I[0].height*k+6)*((len(I)+c-1)//c))); [W.paste(a.resize((a.width*k, a.height*k), 0).convert('RGB'), (j % c*(a.width*k+6), j//c*(a.height*k+6))) for j, a in enumerate(I)]; W.save(v[1])
    else: [O.gif(n+'.gif', [(lambda a: a.resize((a.width*3, a.height*3), 0))(f(t)) for t in range(d)], 50) for n, (f, d) in SCENES.items() if not v or n in v]
