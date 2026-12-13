import { defineConfig } from 'vitest/config';

export default defineConfig({
  base: './',
  server: { host: true },
  // Deux pages : le jeu, et l'éditeur de carte (editeur.html).
  build: { rollupOptions: { input: { jeu: 'index.html', editeur: 'editeur.html' } } },
  // `npm test` : la non-régression (quelques minutes). Les longues simulations (l'économie, la population sur des mois) sont à part :
  // `npm run test:longs`.
  test: {
    globals: true, include: ['tests/**/*.test.ts'], setupFiles: ['tests/respirer.ts'], testTimeout: 30_000,
    exclude: [...(process.env.LONGS ? [] : ['tests/longs/**']), 'node_modules/**'],
  },
});
