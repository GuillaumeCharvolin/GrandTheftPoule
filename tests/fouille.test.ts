// La fouille trouve l'objet du crime, même quand le garde croit déjà savoir qui est coupable.
import { World } from '../src/sim/world';
import { attack } from '../src/sim/actions';
import { tellFact } from '../src/sim/talk';
import { search } from '../src/sim/evidence';
import { discoverBody } from '../src/sim/memory';

function kingKilled() {
  const w = new World({ startDay: 5, startHour: 20.3 }); // la fête : le roi est seul
  const k = w.byId('aldric')!;
  const p = w.player;
  p.pos = { x: k.pos.x - k.facing.x * 0.9, y: k.pos.y - k.facing.y * 0.9 };
  p.facing = { ...k.facing };
  const dague = w.createItem('dague', p.id);
  w.giveItem(p, dague);
  p.held = p.inventory.length - 1;
  attack(w, p, k);
  return { w, dague };
}

describe('accuser puis faire fouiller', () => {
  it('Isaure accusée du meurtre du roi : la dague glissée dans sa poche est trouvée', () => {
    const { w, dague } = kingKilled();
    const g = w.byId('gautier')!;
    discoverBody(w, g, w.byId('aldric')!);
    const isaure = w.byId('isaure')!;
    w.giveItem(isaure, dague); // glissée dans sa poche
    g.opinions.joueur = 50;
    expect(tellFact(w, g, 'isaure', 'meurtre', 'aldric').ok).toBe(true); // il croit l'accusation
    const r = search(w, g, isaure, w.player);
    expect(r.found).toBe(true);
    expect(r.text).toMatch(/une dague sur elle/);
  });
});
