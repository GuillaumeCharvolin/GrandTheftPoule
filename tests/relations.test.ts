// Les relations à la RimWorld (décidé, 21/12) : des souvenirs qui s'effacent, un plafond par sorte ; les actes et le cercle ;
// écouter ; acheter ce que quelqu'un porte. La même règle pour tous.
import { estGarde } from '../src/sim/capacites';
import { expect, it } from 'vitest';
import { avisDe, colporter, effacer, faireSavoir, nouvellesRelations, seSouvenir, souvenirsDe, type Personne } from '../src/sim/relations';
import { REGLAGES } from '../src/sim/reglages';
import { creerMonde, unPas } from '../src/sim/monde';
import { engager } from '../src/sim/combat';
import { confier } from '../src/sim/cerveau';
import { ecouter } from '../src/sim/dialogue';
import { enTropSur } from '../src/sim/garder';
import { ajouter } from '../src/sim/objets';
import { jusqua } from '../src/sim/scenarios';

const R = REGLAGES.relations;
const p = (id: string, plus: Partial<Personne> = {}): Personne => ({ id, traits: [], nom: id, ...plus });

it('un souvenir ne dépasse pas son plafond, et s’efface en ses jours', () => {
  const r = nouvellesRelations(), a = p('a'), b = p('b');
  for (let i = 0; i < 10; i++) seSouvenir(r, a, b, 'parler', R.parler, 'vous avez bavardé');
  expect(avisDe(r, 'a', 'b')).toBeCloseTo(R.souvenirs.parler.plafond);
  r.jour = R.souvenirs.parler.jours / 2; effacer(r, new Map());
  expect(avisDe(r, 'a', 'b')).toBeCloseTo(R.souvenirs.parler.plafond / 2);
  r.jour = R.souvenirs.parler.jours + 1; effacer(r, new Map());
  expect(avisDe(r, 'a', 'b')).toBe(0);
  expect(souvenirsDe(r, 'a', 'b')).toEqual([]);
});

it('le cercle l’apprend de la bouche d’un témoin ; assommé, le témoin ne dit rien', () => {
  const r = nouvellesRelations();
  const v = p('v', { conjoint: 'c' }), c = p('c', { conjoint: 'v', f: true }), w = p('w'), j = p('joueur');
  faireSavoir(r, 'vol', j, v, false, [w], [v, c, w, j]);
  // La victime (volée de dos) ne sait rien ; le témoin, si.
  expect(souvenirsDe(r, 'v', 'joueur')).toEqual([]);
  expect(avisDe(r, 'w', 'joueur')).toBe(R.actes.vol.temoin);
  const ici = (x: Personne, parle: boolean) => ({ ...x, x: 0, y: 0, parle });
  colporter(r, [ici(v, true), ici(c, true), ici(w, false), ici(j, true)]);
  expect(souvenirsDe(r, 'c', 'joueur')).toEqual([]);
  colporter(r, [ici(v, true), ici(c, true), ici(w, true), ici(j, true)]);
  expect(avisDe(r, 'v', 'joueur')).toBe(R.actes.vol.victime);
  expect(avisDe(r, 'c', 'joueur')).toBe(R.actes.vol.cercle);
  expect(souvenirsDe(r, 'c', 'joueur')[0].texte).toBe('tu as volé v, son mari');
  expect(r.nouvelles).toEqual([]);
});

it('se défendre ne laisse pas de rancune à l’agresseur ; la victime, elle, s’en souvient', async () => {
  const m = creerMonde();
  jusqua(m, 1, 10);
  const [x, y] = m.habitants.filter((h) => !h.fiche.mort && (estGarde(h.p) || h.p.role === 'fermier')).slice(0, 2);
  y.x = x.x + 0.1; y.y = x.y;
  y.fiche.traits.push('courageux');
  engager(m, x, y, 'battre', 'le test');
  for (let i = 0; i < 200 && (x.vie.reaction || y.vie.reaction); i++) unPas(m, 1);
  expect(souvenirsDe(m.societe.relations, y.p.id, x.p.id).some((s) => s.texte.includes('l’a frappé'))).toBe(true);
  expect(souvenirsDe(m.societe.relations, x.p.id, y.p.id).some((s) => s.texte.includes('l’a frappé'))).toBe(false);
});

it('écouter : il refuse s’il a un devoir ; il garde ses repas et ses outils quand il vend', () => {
  const m = creerMonde();
  jusqua(m, 1, 10);
  const g = m.habitants.find((h) => !h.fiche.mort && estGarde(h.p))!;
  g.vie.mission = confier('escorte', [g.x, g.y], [0, 24], { activite: 'escorte un marchand', bulle: '💰', raison: 'le test' });
  expect(ecouter(m, g)).toContain('Pas maintenant');
  const f = m.habitants.find((h) => !h.fiche.mort && h.p.role === 'fermier')!;
  f.fiche.sac.cases.fill(null);
  ajouter(f.fiche.sac, 'pain', 3); ajouter(f.fiche.sac, 'outil', 1); ajouter(f.fiche.sac, 'ble', 5);
  expect(enTropSur(f)).toEqual([['pain', 1], ['ble', 5]]);
});
