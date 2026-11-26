// Capture d'écran du jeu (pour vérifier l'affichage sans écran).
// Usage : node scripts/screenshot.cjs <url> <fichier.png> [secondes d'attente]
const { chromium } = require('playwright');

(async () => {
const [url = 'http://localhost:5173/', out = 'screenshots/jeu.png', wait = '2'] = process.argv.slice(2);
const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 1280, height: 720 } });
const errors = [];
page.on('pageerror', (e) => errors.push(String(e)));
page.on('console', (m) => { if (m.type() === 'error') errors.push(m.text()); });
await page.goto(url);
await page.waitForTimeout(Number(wait) * 1000);
await page.screenshot({ path: out });
await browser.close();
if (errors.length) { console.error('Erreurs dans la page :\n' + errors.join('\n')); process.exit(1); }
console.log('Capture :', out);
})();
