// L'intendant (24/12) : l'or de l'impôt et des maisons passe de main en main ; un par royaume ; on peut être remplacé.
import { expect, it } from 'vitest';
import { avancer, creerMonde, unPas } from '../src/sim/monde';
import { annonces, donnerPlaceAuJoueur, payerALaLouee, perdreSaPlace, placesTenues } from '../src/sim/societe';
import { avancerTournees, commencerTournees } from '../src/sim/societe/intendance';
import { idDuTresor } from '../src/sim/economie';
import { devenirIntendant, jusqua } from '../src/sim/scenarios';
import { prochainesEtapes } from '../src/sim/etapes';
import { empechement } from '../src/sim/joueur';
import { deReserve } from '../src/sim/contenants';
import { reserves } from '../src/sim/reserves';
import { ordresPour } from '../src/sim/ordres';
import { devenir } from '../src/sim/ordres';

const or = (m: ReturnType<typeof creerMonde>) => m.habitants.reduce((a, h) => a + h.fiche.bourse, 0) + m.joueur.fiche.bourse
  + Object.values(m.economie.tresors).reduce((a, k) => a + k, 0) + m.economie.boutiques.reduce((a, b) => a + b.caisse, 0);

it("l'impôt : l'intendant le porte sur lui, le trésor ne bouge pas, puis il l'y dépose ; aucun œuf ne se perd", () => {
  const m = creerMonde();
  expect(m.societe.places.filter((p) => p.role === 'intendant').map((p) => p.royaume).sort()).toEqual(['montagnes', 'plaines', 'port']);
  jusqua(m, 1, 19);
  const col = m.habitants.find((h) => h.p.role === 'intendant' && h.p.royaume === 'plaines')!, id = idDuTresor('plaines');
  col.vie.mission = null; col.vie.reaction = null;
  commencerTournees(m.societe, m.habitants, m.economie, m.horloge);
  const t = m.societe.tournees.find((x) => x.royaume === 'plaines')!, e = t.etapes.find((x) => x.maison.startsWith('taverne'))!;
  t.i = t.etapes.indexOf(e); col.x = e.point[0]; col.y = e.point[1];
  const payeur = m.habitants.find((h) => h.p.royaume === 'plaines' && h.p.role === 'journalier' && !h.fiche.mort)!;
  payeur.x = e.point[0] + 0.5; payeur.y = e.point[1]; payeur.fiche.bourse = 100; payeur.fiche.koJusqua = null;
  const total = or(m), tresor = m.economie.tresors.plaines;
  avancerTournees(m.societe, m.habitants, m.economie, m.horloge);
  expect(payeur.fiche.bourse).toBeLessThan(100);
  expect(col.eco.pour![id]).toBe(t.leve);
  expect(m.economie.tresors.plaines).toBe(tresor);
  expect(or(m)).toBe(total);
  // La nuit passe, il va le déposer.
  jusqua(m, 2, 12);
  expect(col.eco.pour?.[id] ?? 0).toBe(0);
});

it("la louée : sans intendant sur place, rien ne se vend ; avec lui, c'est lui qui a l'or ; le joueur intendant ne se vend rien", () => {
  const m = creerMonde(), soc = m.societe;
  jusqua(m, 2, 7.2);
  const a = annonces(soc, 'plaines', 2).find((x) => x.sorte === 'maison')!, col = m.habitants.find((h) => h.p.role === 'intendant' && h.p.royaume === 'plaines')!;
  m.joueur.fiche.bourse = 1000;
  expect(empechement(m, a)).toBeNull();
  const acheteur = m.habitants.find((h) => h.p.role === 'fermier')!, ou = [col.x, col.y]; acheteur.fiche.bourse = 1000;
  col.x += 30;
  expect(empechement(m, a)).toMatch(/intendant n'est pas là/);
  expect(payerALaLouee(soc, m.habitants, m.economie, m.horloge, 'plaines', 120, acheteur, 'une maison')).toBe(false);
  expect(acheteur.fiche.bourse).toBe(1000);
  [col.x, col.y] = ou;
  const avant = col.fiche.bourse, tresor = m.economie.tresors.plaines;
  expect(payerALaLouee(soc, m.habitants, m.economie, m.horloge, 'plaines', 120, acheteur, 'une maison')).toBe(true);
  expect([acheteur.fiche.bourse, col.fiche.bourse, m.economie.tresors.plaines]).toEqual([880, avant + 120, tresor]);
  devenirIntendant(m, 'plaines');
  const tav = soc.placeur.taverne('plaines')!; m.joueur.x = tav.x; m.joueur.y = tav.y;
  m.joueur.fiche.koJusqua = null; m.joueur.fiche.prisonnier = null; // (resté seul dehors toute la nuit)
  expect(empechement(m, a)).toMatch(/à toi-même/);
});

it("être remplacé : le joueur perd sa place (plus de rôle, plus de poste) ; le roi joueur renvoie son intendant et l'ardoise ne la donne pas à sa place", () => {
  const m = creerMonde(), soc = m.societe;
  jusqua(m, 1, 10);
  // (Le roi le choisit parmi les nobles : sa place n'est pas sur l'ardoise.)
  expect(placesTenues(soc, m.habitants, 'plaines', 10).some((a) => a.place!.role === 'intendant')).toBe(false);
  devenirIntendant(m, 'plaines');
  const pl = m.joueur.place!.place;
  perdreSaPlace(soc, m.habitants, m.economie, m.horloge, pl, 'remplacé');
  expect([m.joueur.place, pl.titulaire]).toEqual([null, null]);
  expect(m.joueur.fiche.traits.some((t) => t.includes('intendant'))).toBe(false);
  devenir(m, 'roi', 'montagnes');
  const int = m.habitants.find((h) => h.p.role === 'intendant' && h.p.royaume === 'montagnes')!;
  const renvoi = ordresPour(m, int).find((o) => o.texte.includes('Reprendre sa place'))!;
  renvoi.choix[0].faire!();
  expect(int.p.role).toBe('journalier');
  for (let i = 0; i < 24 * 25; i++) unPas(m, 1);
  expect(soc.places.find((p) => p.role === 'intendant' && p.royaume === 'montagnes')!.titulaire).toBeNull();
  donnerPlaceAuJoueur(soc, pl);
});

it("le trésor : l'intendant y dépose et prend sa part, le reste est un vol ; seul le roi peut tout prendre", () => {
  const m = creerMonde();
  jusqua(m, 1, 11);
  const tresor = () => deReserve(m, reserves(m).find((x) => x.royaume === 'plaines')!);
  devenirIntendant(m, 'plaines');
  expect([tresor().aMoi, tresor().poserOr, !!tresor().part]).toEqual([false, true, true]);
  devenir(m, 'roi', 'plaines');
  expect(tresor().aMoi).toBe(true);
});

it("le savoir du rôle : devenir intendant, capitaine ou tavernier remplit le carnet ; le taux fixé par le roi s'y lit ; il reste après", () => {
  const m = creerMonde(), c = m.joueur.carnet;
  jusqua(m, 1, 10);
  expect(c.savoirs.has('intendance:plaines')).toBe(false);
  m.societe.impotDuRoi = { plaines: 0.4 };
  devenirIntendant(m, 'plaines'); avancer(m, 1, 0, 0);
  const texte = () => c.savoirs.get('intendance:plaines')!.lignes.join('\n');
  expect(texte()).toMatch(/40 % \(fixé par le roi\).*prochaine tournée : jour 5/);
  expect(texte()).toMatch(/avec 100, on paie 28/);
  expect(texte()).toMatch(/l'intendant : toi/);
  expect(prochainesEtapes(m).some((e) => e.titre === 'Prochain impôt : jour 5, 19 h')).toBe(true);
  const pl = (role: string) => m.societe.places.find((p) => p.role === role && p.royaume === 'plaines')!;
  devenir(m, 'capitaine', 'plaines'); avancer(m, 1, 0, 0);
  expect(c.savoirs.get('caserne:plaines')!.lignes[0]).toContain('le capitaine : toi');
  expect(c.savoirs.has('intendance:plaines')).toBe(true);
  const liens = c.liens.size;
  donnerPlaceAuJoueur(m.societe, pl('tavernier')); avancer(m, 1, 0, 0);
  expect(c.liens.size).toBeGreaterThan(liens);
});
