"""La page où l'utilisateur relit les dessins (la façon de faire lui va : un dessin à la fois, il touche l'endroit qui cloche). Toujours la même page, un nouveau contenu.
python3 page_revue.py revue.json dossier → le dossier prêt à mettre en ligne (index.html et ses images), puis `node scripts/dessin/page_revue_test.cjs dossier` l'essaie (ordinateur, téléphone, zooms entiers).
revue.json : {"titre": "Revue : les ponts", "dessins": [{"image": "art/kit/ponts.png", "nom": "Les trois ponts", "question": "Lequel pour la guilde ?", "sais": "ce qui a changé, ou ce qui est encore faible"}]}
Une image .gif reste un .gif : elle bouge sur la page.
La mettre en ligne : mettre à jour la page « Revue : … » qui existe déjà (la retrouver dans la liste des artefacts, par son titre), jamais une deuxième ; ses avis sont dans la collection `avis`, seuls ceux d'après la création de la page comptent."""
import sys; sys.dont_write_bytecode = True
import os, json, re, shutil, time
ICI = os.path.dirname(os.path.abspath(__file__)); RAC = os.path.join(ICI, '..', '..')
if __name__ == '__main__':
    q = json.load(open(sys.argv[1])); D = sys.argv[2]; os.makedirs(D, exist_ok=True); V = []; t = int(time.time()*1000)
    for d in q['dessins']: k = re.sub(r'\W+', '-', os.path.basename(d['image'])[:-4]); shutil.copy(os.path.join(RAC, d['image']), os.path.join(D, k+d['image'][-4:])); V.append(dict(k=k, e=d['image'][-4:], n=d['nom'], g=d['question'], s=d.get('sais', '')))
    h = open(os.path.join(ICI, 'page_revue.html')).read()
    for a, b in (('__DESSINS__', json.dumps(V, ensure_ascii=False).replace('</', '<\\/')), ('__TITRE__', q['titre']), ('__CLE__', f'revue-{t}'), ('__DEPUIS__', str(t))): h = h.replace(a, b)
    open(os.path.join(D, 'index.html'), 'w').write(h); print(len(V), 'dessins →', D)
