// Récapitulatif lisible et vérifications des PNJ (docs/refonte/contenu/pnj.json → pnj.md).
// Usage : node scripts/pnj-recap.mjs
import { readFileSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const dir = join(dirname(fileURLToPath(import.meta.url)), '..', 'docs', 'refonte', 'contenu');
const { maisons, lieux_de_travail: works = [], pnj, coffres = [], poule } = JSON.parse(readFileSync(join(dir, 'pnj.json'), 'utf8'));
const byId = new Map(pnj.map((p) => [p.id, p]));
const house = new Map(maisons.map((h) => [h.id, h]));
const name = (id) => { const p = byId.get(id); return p ? `${p.prenom} ${p.nom}` : id; };

// Ordre des grades dans une équipe (le premier est le chef ; la relève est le suivant).
const GRADES = ['roi', 'héritier', 'conjoint', 'chevalier', 'intendant', 'clerc', 'capitaine', 'sergent', 'garde', 'recrue',
  'bailli', 'chef', 'lieutenant', 'bandit', 'maître', 'patron', 'compagnon', 'ouvrier', 'apprenti'];
// Âge en années : on naît à 10 ans ; jeune jusqu'à 20, adulte jusqu'à 40, vieux jusqu'à 50 (mort à 50).
const tranche = (a) => (a < 20 ? 'jeune' : a < 40 ? 'adulte' : 'vieux');
const rank = (p) => GRADES.indexOf(p.grade) * 100 - p.age;

// ─── Vérifications ─────────────────────────────────────────────────────────
const issues = [];
const OEUFS = 500000;
const totalOeufs = pnj.reduce((a, p) => a + (p.oeufs ?? 0), 0) + coffres.reduce((a, c) => a + c.oeufs, 0);
if (totalOeufs !== OEUFS) issues.push(`les œufs d'or font ${totalOeufs}, et non ${OEUFS}`);
if (poule && !byId.get(poule.tenue_par)) issues.push(`la poule est tenue par un inconnu (${poule.tenue_par})`);
for (const p of pnj) {
  const h = house.get(p.maison);
  if (!h) issues.push(`${name(p.id)} : maison inconnue (${p.maison})`);
  if (p.conjoint) {
    const c = byId.get(p.conjoint);
    if (!c) issues.push(`${name(p.id)} : conjoint inconnu`);
    else if (c.conjoint !== p.id) issues.push(`${name(p.id)} : le conjoint ne le désigne pas`);
    else if (c.maison !== p.maison) issues.push(`${name(p.id)} : ne vit pas avec son conjoint`);
    if (h && !h.fonction && h.stade < 1) issues.push(`${name(p.id)} : en couple sans maison (il faut le stade 1)`);
  }
  if (!(p.age >= 10 && p.age < 50)) issues.push(`${name(p.id)} : âge hors de 10 à 49 ans (${p.age})`);
  for (const par of p.parents ?? []) {
    const q = byId.get(par);
    if (!q) { issues.push(`${name(p.id)} : parent inconnu (${par})`); continue; }
    if (q.age < p.age + 10) issues.push(`${name(p.id)} : ${name(par)} n'a que ${q.age - p.age} ans de plus (il faut 10 ans au moins)`);
    if (q.maison === p.maison && h && !h.fonction && h.stade < 2) issues.push(`${name(p.id)} : vit chez ses parents dans une maison de stade ${h.stade} (avoir un enfant demande le stade 2)`);
  }
  if (p.travail && !works.some((w) => w.id === p.travail) && /_/.test(p.travail)) issues.push(`${name(p.id)} : lieu de travail inconnu (${p.travail})`);
  if (p.equipe && !GRADES.includes(p.grade)) issues.push(`${name(p.id)} : grade inconnu (${p.grade})`);
}
for (const h of maisons) {
  if (h.proprietaire !== 'royaume' && !h.proprietaire.startsWith('bande_') && !byId.has(h.proprietaire))
    issues.push(`maison ${h.id} : propriétaire inconnu`);
}
const teams = new Map();
for (const p of pnj) if (p.equipe) (teams.get(p.equipe) ?? teams.set(p.equipe, []).get(p.equipe)).push(p);
for (const [t, ms] of teams) {
  ms.sort((a, b) => rank(a) - rank(b));
  if (ms.length > 1 && ms[0].grade === ms[1].grade) issues.push(`équipe ${t} : deux chefs (${name(ms[0].id)}, ${name(ms[1].id)})`);
}

// ─── Récapitulatif ─────────────────────────────────────────────────────────
const KINGDOMS = [['plaines', 'Les plaines'], ['montagnes', 'Les montagnes'], ['port', 'Le port'], ['hors', 'Hors des royaumes']];
const count = (f) => pnj.filter(f).length;
const L = [];
L.push('# Tous les PNJ de l\'île (début de partie)', '');
L.push('> Fichier **généré** par `node scripts/pnj-recap.mjs` à partir de `pnj.json` : ne pas modifier à la main.');
L.push('> Règles des rôles : `../05-personnages-types.md` ; décisions communes : `../07-decisions.md`.', '');
L.push(`**${pnj.length} PNJ**, **${maisons.length} maisons et logements**, **${works.length} lieux de travail améliorables**.`, '');

L.push('## Vérifications', '');
L.push(issues.length ? issues.map((i) => `- ⚠️ ${i}`).join('\n') : '- ✅ Aucune incohérence (couples sous le même toit, dans une maison ; enfants vivant chez leurs parents en maison de stade 2 ou plus ; parents au moins 10 ans plus vieux ; âges de 10 à 49 ans ; parents, propriétaires et lieux de travail connus ; un seul chef par équipe).');
L.push('');

L.push('## En chiffres', '');
const roles = [...new Set(pnj.map((p) => p.role))].sort();
L.push('| Rôle | ' + KINGDOMS.map(([, k]) => k).join(' | ') + ' | Total |', '|---|' + KINGDOMS.map(() => '---|').join('') + '---|');
for (const r of roles) L.push(`| ${r} | ` + KINGDOMS.map(([k]) => count((p) => p.role === r && p.royaume === k) || '').join(' | ') + ` | ${count((p) => p.role === r)} |`);
L.push('| **Total** | ' + KINGDOMS.map(([k]) => `**${count((p) => p.royaume === k)}**`).join(' | ') + ` | **${pnj.length}** |`, '');

L.push('| Maisons (hors logements de fonction) | ' + KINGDOMS.map(([, k]) => k).join(' | ') + ' |', '|---|' + KINGDOMS.map(() => '---|').join(''));
for (const s of [1, 2, 3]) L.push(`| stade ${s} (${['', 'bois', 'bois + pierre', 'bois + pierre + fer'][s]}) | ` + KINGDOMS.map(([k]) => maisons.filter((h) => !h.fonction && h.royaume === k && h.stade === s).length || '').join(' | ') + ' |');
L.push('| à vendre (au royaume) | ' + KINGDOMS.map(([k]) => maisons.filter((h) => h.royaume === k && h.proprietaire === 'royaume' && !h.fonction).length || '').join(' | ') + ' |', '');

L.push('| Âge | ' + KINGDOMS.map(([, k]) => k).join(' | ') + ' |', '|---|' + KINGDOMS.map(() => '---|').join(''));
for (const t of ['jeune', 'adulte', 'vieux']) L.push(`| ${t} (${{ jeune: '10 à 19 ans', adulte: '20 à 39 ans', vieux: '40 à 49 ans' }[t]}) | ` + KINGDOMS.map(([k]) => count((p) => p.royaume === k && tranche(p.age) === t) || '').join(' | ') + ' |');
L.push('');
L.push('| Richesse | ' + KINGDOMS.map(([, k]) => k).join(' | ') + ' |', '|---|' + KINGDOMS.map(() => '---|').join(''));
for (const w of ['pauvre', 'modeste', 'aisé', 'riche']) L.push(`| ${w} | ` + KINGDOMS.map(([k]) => count((p) => p.royaume === k && p.richesse === w) || '').join(' | ') + ' |');
L.push('');
L.push(`| Œufs d'or (${OEUFS} en tout) | ` + KINGDOMS.map(([, k]) => k).join(' | ') + ' |', '|---|' + KINGDOMS.map(() => '---|').join(''));
for (const w of ['pauvre', 'modeste', 'aisé', 'riche']) L.push(`| dans la bourse des ${w}s | ` + KINGDOMS.map(([k]) => pnj.filter((p) => p.royaume === k && p.richesse === w).reduce((a, p) => a + (p.oeufs ?? 0), 0) || '').join(' | ') + ' |');
L.push('| **dans les bourses** | ' + KINGDOMS.map(([k]) => `**${pnj.filter((p) => p.royaume === k).reduce((a, p) => a + (p.oeufs ?? 0), 0)}**`).join(' | ') + ' |');
L.push('| dans les coffres | ' + KINGDOMS.map(([k]) => coffres.filter((c) => c.royaume === k).map((c) => `${c.nom} : ${c.oeufs}`).join(', ') || '').join(' | ') + ' |');
L.push('');
if (poule) L.push(`**La poule** : tenue par ${name(poule.tenue_par)}${poule.note ? ` (${poule.note})` : ''}.`, '');
L.push('| Outil au départ | ' + KINGDOMS.map(([, k]) => k).join(' | ') + ' |', '|---|' + KINGDOMS.map(() => '---|').join(''));
for (const o of [0, 1, 2, 3]) L.push(`| ${['aucun (à la main)', 'palier 1 (bois)', 'palier 2 (bois + pierre)', 'palier 3 (bois + pierre + fer)'][o]} | ` + KINGDOMS.map(([k]) => count((p) => p.royaume === k && p.outil === o) || '').join(' | ') + ' |');
L.push('');

for (const [k, label] of KINGDOMS) {
  L.push(`## ${label}`, '');
  const lieux = [...new Set(pnj.filter((p) => p.royaume === k).map((p) => p.lieu))];
  for (const lieu of lieux) {
    L.push(`### ${lieu[0].toUpperCase() + lieu.slice(1)}`, '');
    L.push('| Nom | Âge | Rôle | Grade | Équipe | Maison (stade) | Famille | Outil | Richesse | Œufs |', '|---|---|---|---|---|---|---|---|---|---|');
    const ps = pnj.filter((p) => p.royaume === k && p.lieu === lieu);
    for (const p of ps) {
      const h = house.get(p.maison);
      const fam = [p.conjoint && `époux·se de ${name(p.conjoint)}`, p.parents && `enfant de ${p.parents.map(name).join(' et ')}`].filter(Boolean).join(' ; ');
      L.push(`| **${p.prenom} ${p.nom}** ${p.genre === 'F' ? '♀' : '♂'} | ${p.age} ans (${tranche(p.age)}) | ${p.role} | ${p.grade ?? '—'} | ${p.equipe ?? '—'} | ${p.maison}${h ? ` (${h.fonction ? 'logement' : h.stade})` : ''} | ${fam || '—'} | ${p.outil} | ${p.richesse} | ${p.oeufs ?? 0} |`);
    }
    L.push('');
  }
}

L.push('## Les équipes : le chef, puis la relève dans l\'ordre', '');
for (const [t, ms] of [...teams].sort()) if (ms.length > 1) L.push(`- **${t}** : ${ms.map((p) => `${p.prenom} ${p.nom} (${p.grade})`).join(' → ')}`);
L.push('');
L.push('## Les lieux de travail améliorables (palier 1 à 3)', '');
for (const w of works) L.push(`- ${w.royaume}, ${w.lieu} : **${w.nom}**, palier ${w.palier} `);
L.push('');
L.push('## Les maisons à vendre au départ', '');
for (const h of maisons.filter((h) => h.proprietaire === 'royaume' && !h.fonction)) L.push(`- ${h.royaume}, ${h.lieu} : stade ${h.stade}`);
L.push('');

writeFileSync(join(dir, 'pnj.md'), L.join('\n'));
console.log(`${pnj.length} PNJ, ${maisons.length} maisons ; ${issues.length} incohérence(s).`);
for (const i of issues) console.log(' -', i);
