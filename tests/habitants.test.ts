// Les habitants (v0.4) : chacun a un lit et un travail, et suit sa journée sans joueur.
import { beforeAll, describe, expect, it } from 'vitest';
import { creerMonde, type Monde } from '../src/sim/monde';
import { faireVivre, introuvables, type Habitant } from '../src/sim/habitants';
import { praticable, trouverChemin } from '../src/sim/chemins';
import { lireHeure } from '../src/sim/temps';
import { REGLAGES } from '../src/sim/reglages';

let m: Monde;
const pres = (h: Habitant, p: readonly [number, number], r: number) => Math.hypot(h.x - p[0], h.y - p[1]) <= r;
/** Fait tourner le monde, sans joueur, jusqu'au jour j à l'heure h. */
function jusqua(jour: number, heure: number) {
  const fin = ((jour - 1) * 24 + heure) / 24 * REGLAGES.dureeJournee;
  while (m.horloge.t < fin) { m.horloge.t += 1; faireVivre(m.habitants, m.navigation, m.horloge, 1); }
}

beforeAll(() => { m = creerMonde(); }, 60_000);

describe('les habitants', () => {
  it('les 153 PNJ ont un lit, et ceux qui ont un travail savent où il est', () => {
    expect(m.habitants.length).toBe(153);
    expect(introuvables).toEqual([]);
    for (const h of m.habitants) expect(praticable(m.navigation, h.couchage[0], h.couchage[1]), h.p.id).toBe(true);
  });

  it('chacun trouve son chemin de son lit à chacun de ses lieux (travail, soirée)', () => {
    const bloques: string[] = [];
    for (const h of m.habitants) {
      const buts = [...(h.travail?.points ?? []), ...(h.travail?.tourneeDuMatin ?? []), h.soiree.point];
      for (const b of buts) if (!trouverChemin(m.navigation, h.couchage, b)) bloques.push(`${h.p.prenom} ${h.p.nom} : ${h.chezSoi} → ${b.map((v) => v.toFixed(1))}`);
    }
    expect(bloques).toEqual([]);
  });

  it("à 10 h, chacun est au travail (les marchands et les rondes sont en route) ; à midi, on mange", () => {
    jusqua(1, 10.5);
    const absents = m.habitants.filter((h) => h.travail && h.travail.facon !== 'tournee' && !h.travail.tourneeDuMatin && h.travail.quart !== 'nuit'
      && !(h.poste ? [h.poste.lieu.postes[h.poste.i]] : h.travail.points).some((p) => pres(h, p, 0.5)));
    expect(absents.map((h) => `${h.p.prenom} ${h.p.nom} (${h.intention?.activite})`)).toEqual([]);
    jusqua(1, 12.5);
    expect(m.habitants.filter((h) => h.intention?.activite.startsWith('mange')).length).toBeGreaterThan(80);
  }, 120_000);

  it('la nuit, tout le monde dort chez soi, et le lendemain tout recommence', () => {
    jusqua(2, 3);
    const dehors = m.habitants.filter((h) => h.travail?.quart !== 'nuit' && !pres(h, h.couchage, 0.4));
    expect(dehors.map((h) => `${h.p.prenom} ${h.p.nom} (${h.intention?.activite})`)).toEqual([]);
    // Le quart de nuit (déc. 2026) : ces gardes-là sont à leur poste (au guet, aux portes, en ronde).
    const deNuit = m.habitants.filter((h) => h.travail?.quart === 'nuit');
    expect(deNuit.length).toBeGreaterThan(3);
    const auPoste = deNuit.filter((h) => h.travail!.facon === 'tournee' || h.travail!.points.some((p) => pres(h, p, 0.6)));
    expect(auPoste.length, deNuit.map((h) => `${h.p.prenom} (${h.intention?.activite})`).join(', ')).toBeGreaterThanOrEqual(deNuit.length - 1);
    jusqua(2, 10.5);
    expect(lireHeure(m.horloge).jour).toBe(2);
    expect(m.habitants.filter((h) => h.intention?.activite.includes('(') && !h.intention.activite.startsWith('le soir')).length).toBeGreaterThan(100);
  }, 120_000);

  it("chaque décision garde sa raison (Quand · Si · Alors)", () => {
    for (const h of m.habitants) expect(h.intention?.raison).toMatch(/^Quand .* · Alors /);
  });

  it('personne ne marche dans un mur ni dans l\'eau', () => {
    for (const h of m.habitants) expect(praticable(m.navigation, h.x, h.y), `${h.p.id} en ${h.x.toFixed(2)};${h.y.toFixed(2)}`).toBe(true);
  });
});
