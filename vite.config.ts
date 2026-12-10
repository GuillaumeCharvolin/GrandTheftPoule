import { defineConfig } from 'vitest/config';

export default defineConfig({
  base: './',
  server: { host: true },
  // Deux pages : le jeu, et l'éditeur de carte (editeur.html).
  build: { rollupOptions: { input: { jeu: 'index.html', editeur: 'editeur.html' } } },
  test: { globals: true, include: ['tests/**/*.test.ts'], setupFiles: ['tests/respirer.ts'] },
});
