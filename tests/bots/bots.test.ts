// Les joueurs automatiques (`npm run bots`) : chaque route, sur plusieurs îles ; le rapport s'écrit dans docs/bots/rapport.md.
// BOTS_ROUTES=maison,garde · BOTS_GRAINES=1,2,3 · BOTS_JOURS=12
import { it } from 'vitest';
import { jouer, rapport } from '../../src/bots/rapport';
import { ROUTES } from '../../src/bots/routes';

const env = (globalThis as unknown as { process: { env: Record<string, string | undefined> } }).process.env;
const respirer = () => new Promise((r) => setTimeout(r, 0));

it.skipIf(!env.BOTS)('les joueurs automatiques jouent leurs routes', async () => {
  const routes = (env.BOTS_ROUTES ?? Object.keys(ROUTES).join(',')).split(',');
  const graines = (env.BOTS_GRAINES ?? '1,2').split(',').map(Number);
  const jours = Number(env.BOTS_JOURS ?? 12);
  const parties = [];
  // (Pas de types de Node dans le projet : on charge `fs` sans eux.) Le rapport s'écrit après chaque partie.
  const fs = (await import(/* @vite-ignore */ `node:${'fs'}`)) as { writeFileSync(p: string, s: string): void; mkdirSync(p: string, o: object): void };
  fs.mkdirSync('docs/bots', { recursive: true });
  for (const r of routes) for (const g of graines) {
    const p = await jouer(r, g, jours, respirer, Number(env.BOTS_MINUTES ?? 6));
    parties.push(p);
    console.log(`${r} (île ${g}) : ${p.bot.etapes.map((e) => e.nom).join(' → ') || 'rien'}${p.erreur ? ' — PLANTÉ' : ''}`);
    fs.writeFileSync(env.BOTS_SORTIE ?? 'docs/bots/rapport.md', rapport(parties, jours));
  }
}, 3_600_000);
