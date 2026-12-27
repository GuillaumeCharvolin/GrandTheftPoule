"""La page de validation des têtes (art/gens/revue-tetes.html) : textures, couleurs, accords, toute l'île. python3 archives/revue_tetes.py"""
import os, sys; sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')]      # archivé : lit les scripts du dossier d'au-dessus
from base import art_
import sys; sys.dont_write_bytecode = True
import json, os, io, base64
import rotations as R, tetes as T, accords as A, ile_tetes as I
from PIL import Image
CW, CH = 24, 30; TOUR = R.L.DIRS
class Feuille:
    """une image de têtes : une ligne de 8 directions par tête, sur plusieurs colonnes"""
    def __init__(s, n, col=4): s.col, s.n = col, 0; s.im = Image.new('RGBA', (CW*8*col, CH*-(-n//col)), (0, 0, 0, 0))
    def met(s, **k):
        x, y = s.n % s.col*CW*8, s.n//s.col*CH
        for i, d in enumerate(TOUR): s.im.alpha_composite(R.habille(d, **k).crop((4, 2, 4+CW, 2+CH)), (x+CW*i, y))
        s.n += 1; return s.n-1
    def url(s): b = io.BytesIO(); s.im.quantize(255, method=2, dither=0).save(b, 'PNG', optimize=True); return 'data:image/png;base64,'+base64.b64encode(b.getvalue()).decode()
HAB = dict(habit='6a5a4c 4a3c32 2a201a'); G = dict(R.GENS); C = I.CODES
G_ = {n.split()[0]: k for n, k in R.GENS}
def page():
    D = {}; NOUV = {'F4a', 'F9a', 'F9b'}
    barbes = [(n, k) for n, k in R.OBJETS if n[0] in 'BL']; l = [g for g in R.GENS if g[0].split()[0] not in A.COUPES_ATTENTE]+barbes; f = Feuille(len(l)); D['textures'] = [dict(k=n.split()[0], n=n, i=f.met(**k), neuf=n.split()[0] in NOUV) for n, k in l]; F = [f]
    # les couleurs : des choix entre deux ou quatre images, et le tableau peau x cheveux
    f = Feuille(400); F.append(f); ch = D['couleurs'] = []
    for o in ('cicatrice', 'rousseur'): ch.append(dict(n=A.ACCESSOIRES[o], l=[dict(k=f'{o} {m} sur peau {p}', p=m, r='peau '+p, n=f'{A.ACCESSOIRES[o]} {m}, peau {p}', non='' if m in A.marques(o, p) else 'ne se voit presque pas', i=f.met(coupe='court', poil='noir', peau=p, yeux='marron', objets=[o], couleurs={'r': c(p)}, **HAB)) for p in A.PEAUX for m, c in A.MARQUES.items()]))
    ch.append(dict(n='Boucles d\'oreilles', l=[dict(k=f'boucles {a} sur cheveux {h}', p=a, r=h, n=f'Boucles en {a}, cheveux {h}', non='' if a in A.metaux(h) else 'se perd dans les cheveux', i=f.met(coupe='court', poil=c, peau='rose', objets=["boucles d'oreilles"], couleurs=b, **HAB)) for h, c in A.POILS.items() for a, b in A.METAL.items()]))
    for r, nom in (('plaines', 'Tissus des plaines'), ('port', 'Tissus du port'), ('montagnes', 'Tissus des montagnes'), ('hors', 'Tissus hors des royaumes')):
        ch.append(dict(n=nom, l=[dict(k=f'{x} sur cheveux {h}', p=x, r=h, n=f'Tissu {x}, cheveux {h}', non='' if x in A.tissus(r, h) else 'se confond avec les cheveux', i=f.met(coupe='bol', poil=c, peau='rose', objets=['bandeau'], accent=A.TISSUS[x], **HAB)) for h, c in A.POILS.items() for x in A.ROYAUME[r]]))
    D['peaux'] = [dict(k=f'cheveux {h} sur peau {p}', n=f'{h}, peau {p}', g=p, i=f.met(coupe='H5b' if h != 'gris' else 'court', poil=c, peau=p, yeux='marron' if p in ('mate', 'foncée') else 'bleu', barbe='courte', **HAB), non='' if h in I.poils(p, 'H5b', 'courte')+['gris'] else 'se confond avec la peau') for p in A.PEAUX for h, c in A.POILS.items()]
    # chaque accessoire sur chaque coiffure
    f = Feuille(len(C)*len(A.ACCESSOIRES), 6); F.append(f); D['accords'] = []
    for o, nom in A.ACCESSOIRES.items():
        if o in A.RETIRES: continue
        L = []
        for c, (coupe, n) in C.items():
            if c in A.COUPES_ATTENTE: continue
            k = {**G_[c], **HAB}; h = next((q for q, v in A.POILS.items() if v == k.get('poil', 'brun')), 'brun'); r = 'plaines' if h in ('blond', 'roux', 'noir') else 'montagnes'
            k.update(objets=[o], accent=A.TISSUS[A.tissus(r, h)[-1]], couleurs=A.couleurs(o, k.get('peau', 'claire'), (A.teintes(o, r, k.get('peau', 'claire'), h) or [None])[0])); L.append(dict(k=f'{o} + {c}', n=f'{nom}, {c} {n}', i=f.met(**k), non=A.refus(o, coupe)))
        D['accords'].append(dict(n=nom, l=L))
    # l'île
    gens, t = I.donner(); f = Feuille(len(gens), 4); F.append(f); lieux = {}
    for x in gens:
        q = t[x['id']]; de = ', '.join([C[q['coupe']][1], 'cheveux '+q['poil']+('' if q['poil'] in ('roux', 'gris') else 's') if q['coupe'] != 'H6a' else 'crâne nu']+([I.BARBES[q['barbe']]] if 'barbe' in q else [])+([A.ACCESSOIRES[q['objet']].lower()] if 'objet' in q else []))
        lieux.setdefault((x['royaume'], x['lieu']), []).append(dict(k=x['id'], n=x['prenom']+' '+x['nom'], p=x['prenom'], r=x['role'], d=de, i=f.met(**I.dessin(x, q), **HAB)))
    ordre = ['plaines', 'port', 'montagnes', 'hors']; NR = {'plaines': 'Les plaines', 'port': 'Le port', 'montagnes': 'Les montagnes', 'hors': 'Hors des royaumes'}
    D['ile'] = [dict(n=f'{NR[r]} : {l}', l=v) for (r, l), v in sorted(lieux.items(), key=lambda z: ordre.index(z[0][0]))]
    D['feuilles'] = [dict(u=f.url(), c=f.col, w=f.im.width, h=f.im.height) for f in F]
    h = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'revue_tetes.html')).read().replace('__DONNEES__', json.dumps(D, ensure_ascii=False).replace('</', '<\\/')); p = art_('revue-tetes.html'); open(p, 'w').write(h); print(p, len(h)//1024, 'Ko', [f.n for f in F])
if __name__ == '__main__': page()
