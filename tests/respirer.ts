// Entre deux tests, on rend la main (la CI de GitHub, plus lente, coupait les tests synchrones longs :
// « Timeout calling onTaskUpdate » quand un fichier entier de tests tenait la boucle d'événements plus d'une minute).
import { afterEach, beforeEach } from 'vitest';
const respirer = () => new Promise((r) => setTimeout(r, 0));
beforeEach(respirer);
afterEach(respirer);
