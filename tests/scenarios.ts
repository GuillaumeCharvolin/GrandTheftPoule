// Les scénarios de test du jeu (F2 → L) : chacun prépare le monde, et ce qu'il promet arrive bien (sinon, il a vieilli).
import { expect, it } from 'vitest';
import { creerMonde, unPas } from '../src/sim/monde';
import { REGLAGES } from '../src/sim/reglages';
import { SCENARIOS } from '../src/sim/scenarios';

const respirer = () => new Promise((r) => setTimeout(r, 0));
const H = REGLAGES.dureeJournee / 24;

/** Un scénario sur quatre (Vitest ne répartit que des fichiers sur les cœurs : `scenarios-1` à `scenarios-4`). */
export const lancer = (part: number): void => { for (const s of SCENARIOS.filter((_, i) => i % 4 === part)) {
  it(`scénario « ${s.titre} » : ${s.promet.quoi}`, async () => {
    const m = creerMonde();
    const etat = s.preparer(m);
    await respirer();
    let tenu = s.promet.vrai(m, etat);
    for (let h = 0; h < s.promet.heures && !tenu; h++) {
      const fin = m.horloge.t + H;
      while (m.horloge.t < fin) unPas(m, 1);
      tenu = s.promet.vrai(m, etat);
      await respirer();
    }
    if (!tenu) console.log(`${s.id} : rien en ${s.promet.heures} h\n${m.societe.journal.slice(-8).join('\n')}`);
    expect(tenu).toBe(true);
  }, 180_000);
} };
