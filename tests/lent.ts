// Les tests lents (des jours d'île simulés) ne tournent pas avec `npm test` (décidé, 24/12 : « on parle d'un jeu vidéo, pas d'un service
// critique ») : `npm run test:tout` les lance, sur demande ou quand un lot touche à la guerre, aux chantiers ou à la sauvegarde.
import { it } from 'vitest';
const env = (globalThis as unknown as { process: { env: Record<string, string | undefined> } }).process.env;
export const lent = it.skipIf(!env.TOUT);
