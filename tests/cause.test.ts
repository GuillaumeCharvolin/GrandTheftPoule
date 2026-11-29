// v0.2 B6 : la justice dit sa cause (pourquoi la garde te recherche, qui l'a raconté).
import { World } from '../src/sim/world';
import { learn } from '../src/sim/memory';
import { judge } from '../src/sim/justice';
import { askJustice } from '../src/sim/talk';
import { isAsleep, lineOfSight } from '../src/sim/perception';
import type { Character } from '../src/sim/character';

const theft = (w: World) => w.addFact({ actor: 'joueur', verb: 'prend', item: 'poule', itemOwner: 'josse', crime: 'vol', pos: { x: 14.5, y: 22.5 } });

describe('la justice dit sa cause', () => {
  it('vu par un garde : « pour le vol chez Josse (aujourd\'hui) : Thibaut l\'a vu »', () => {
    const w = new World({ startDay: 2, startHour: 10 });
    const g = w.byId('thibaut')!;
    learn(w, g, theft(w), 'vu');
    judge(w, g);
    expect(w.wanted.joueur?.reason).toBe('le vol chez Josse (aujourd\'hui) : Thibaut l\'a vu');
    expect(w.messages.at(-1)!.text).toMatch(/^La garde te recherche pour le vol chez Josse/);
    expect(askJustice(w, g).text).toContain('toi (le vol chez Josse)');
  });

  it('raconté : « Josse l\'a raconté à Thibaut », et on sait de quand ça date', () => {
    const w = new World({ startDay: 2, startHour: 10 });
    const e = theft(w);
    learn(w, w.byId('josse')!, e, 'vu');
    w.clock.t += 600; // le lendemain
    learn(w, w.byId('thibaut')!, e, 'entendu', 'josse');
    // (un vol connu par un seul témoin qui l'a raconté : il y a un témoin, Josse, mais il faut 2 preuves)
    learn(w, w.byId('aude')!, e, 'vu');
    judge(w, w.byId('thibaut')!);
    expect(w.wanted.joueur?.reason).toBe('le vol chez Josse (hier) : Josse l\'a raconté à Thibaut');
  });
});

describe('recherché = toute la garde le sait', () => {
  it('un autre garde éveillé le sait aussitôt ; il ne te voit pas dans son dos, mais t\'arrête s\'il te voit', () => {
    const w = new World({ startDay: 2, startHour: 10 });
    const t = w.byId('thibaut')!;
    learn(w, t, theft(w), 'vu');
    judge(w, t);
    // Un garde éveillé, avec une case libre juste derrière lui et juste devant lui.
    const at = (g: Character, k: number) => ({ x: g.pos.x + g.facing.x * k, y: g.pos.y + g.facing.y * k });
    const free = (g: Character, k: number) => w.map.walkable(Math.floor(at(g, k).x), Math.floor(at(g, k).y)) && lineOfSight(w.map, g.pos, at(g, k));
    const g = w.npcs.find((n) => n.cls === 'garde' && n !== t && !isAsleep(n) && free(n, -1.8) && free(n, 1.8))!;
    expect(g).toBeDefined();
    expect(g.memory.some((m) => m.eventId === w.wanted.joueur!.eventId)).toBe(true);
    const facing = { ...g.facing };
    w.player.pos = at(g, -1.8); // dans son dos
    w.step(1 / 20);
    expect(g.brain.mode).not.toBe('arrestation');
    g.facing = facing;
    w.player.pos = at(g, 1.8); // devant lui
    let arrested = false;
    for (let i = 0; i < 20 && !arrested; i++) { w.step(1 / 20); arrested = g.brain.mode === 'arrestation'; }
    expect(arrested).toBe(true);
  });
});

describe('un meurtre sans témoin', () => {
  it('le roi poignardé dans le dos ne « voit » pas son assassin : personne ne te recherche', async () => {
    const { attack } = await import('../src/sim/actions');
    const w = new World({ startDay: 5, startHour: 20.3 }); // la fête : le roi est seul
    const k = w.byId('aldric')!;
    const p = w.player;
    p.pos = { x: k.pos.x - k.facing.x * 0.9, y: k.pos.y - k.facing.y * 0.9 };
    p.facing = { ...k.facing };
    w.giveItem(p, w.createItem('dague', p.id));
    p.held = p.inventory.length - 1;
    attack(w, p, k);
    expect(k.alive).toBe(false);
    for (let i = 0; i < 20 * 20; i++) w.step(1 / 20);
    expect(w.wanted.joueur).toBeUndefined();
  });
});
