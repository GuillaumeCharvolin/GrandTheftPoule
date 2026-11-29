// Le carnet du joueur : il ne retient que ce que le joueur a vécu, et chaque secret s'apprend en jeu.
import { World } from '../src/sim/world';
import { DAY_SECONDS } from '../src/sim/time';
import { carnetPeople, noteMet, notePanel, noteText, personSheet, palierOf, SECRETS, secretLines, nowLines } from '../src/sim/carnet';
import { customs, explainJustice, explainRole, explainTrial } from '../src/sim/talk';
import { panelFor } from '../src/sim/panel';
import { THOUGHTS_BY_CLASS, THOUGHTS_BY_ID } from '../src/data/thoughts';

describe('les secrets du village', () => {
  it('chaque secret se débloque par une vraie réplique du jeu', () => {
    const w = new World({ startDay: 4, startHour: 10 }); // veille de la fête
    const sources: string[] = [
      ...customs(w),
      explainRole(w, w.byId('josse')!).text, // paysan
      explainRole(w, w.byId('baudouin')!).text, // noble
      explainRole(w, w.byId('gautier')!).text, // garde
      explainRole(w, w.byId(w.charges.tavernier!)!).text,
      explainJustice(w, w.byId('josse')!).text,
      explainTrial(w, w.byId('hugo')!).text,
      THOUGHTS_BY_ID.ermengarde, THOUGHTS_BY_ID.perrin, THOUGHTS_BY_CLASS.garde!,
    ].filter(Boolean) as string[];
    const npc = w.byId('josse')!;
    for (const t of sources) noteText(w, npc, t);
    const missing = SECRETS.filter((s) => !w.notebook.secrets[s.id]).map((s) => s.id);
    expect(missing).toEqual([]);
  });

  it('au début, tous les secrets sont grisés, avec où les apprendre', () => {
    const w = new World({ startDay: 1, startHour: 8 });
    const lines = secretLines(w);
    expect(lines.every((l) => l.locked)).toBe(true);
    expect(lines[0].text).toMatch(/à débloquer : /);
  });
});

describe('les gens', () => {
  it('ceux qu\'on n\'a pas rencontrés sont grisés ; on note où on les a vus', () => {
    const w = new World({ startDay: 2, startHour: 10 });
    const josse = w.byId('josse')!;
    w.player.pos = { x: josse.pos.x + 1, y: josse.pos.y };
    for (let i = 0; i < 25; i++) w.step(1 / 20);
    let j = carnetPeople(w).find((x) => x.id === 'josse')!;
    expect(j.met).toBe(false);
    expect(j.seen).toMatch(/à l'instant/);
    noteMet(w, josse);
    j = carnetPeople(w).find((x) => x.id === 'josse')!;
    expect(j.met).toBe(true);
    expect(j.palier).toBe(palierOf(josse.opinions.joueur ?? 0).name);
    expect(carnetPeople(w)[0].met).toBe(true); // les gens rencontrés d'abord
  });

  it('la fiche : ce qui lui trotte dans la tête se débloque au palier Ami', () => {
    const w = new World({ startDay: 2, startHour: 10 });
    const josse = w.byId('josse')!;
    noteMet(w, josse);
    expect(personSheet(w, 'josse').some((l) => l.locked && /trotte.*à débloquer/.test(l.text))).toBe(true);
    josse.opinions.joueur = 30; // Ami
    notePanel(w, josse, panelFor(w, josse));
    expect(personSheet(w, 'josse').some((l) => !l.locked && /trotte dans la tête : «/.test(l.text))).toBe(true);
  });

  it('le carnet survit au retour en arrière et à la sauvegarde', () => {
    const w = new World({ startDay: 2, startHour: 10 });
    noteMet(w, w.byId('josse')!);
    const snap = w.snapshot();
    const w2 = new World({ startDay: 1, startHour: 6 });
    w2.restore(snap);
    expect(w2.notebook.met.josse).toBeDefined();
    void DAY_SECONDS;
  });
});

describe('en ce moment', () => {
  it('dit si on est recherché, son or, et les charges', () => {
    const w = new World({ startDay: 2, startHour: 10 });
    const text = nowLines(w).map((l) => l.text).join('\n');
    expect(text).toMatch(/Personne ne te recherche/);
    expect(text).toMatch(/roi : Aldric/);
  });
});
