import { defineConfig } from 'vitest/config';

export default defineConfig({
  base: './',
  server: { host: true },
  test: { globals: true, include: ['tests/**/*.test.ts'], setupFiles: ['tests/respirer.ts'] },
});
