// Le carnet (touche Tab, v0.7) : six onglets (décidé, `16-interface.md` §4). Une mémoire, pas un manuel :
// on n'y lit que ce qu'on a vu ou appris, avec où et quand.
import { pronom } from '../sim/mots';
import Phaser from 'phaser';
import { COTE_VUE, ORIGINE_VUE, CASE_VUE } from '../sim/carnet';
import { type Monde } from '../sim/monde';
import { commandesDuJoueur, reperesDuRole } from '../sim/joueur';
import { OBJETS } from '../sim/objets';
import { REGLAGES } from '../sim/reglages';
import { avisEnMots, lien } from '../sim/relations';
import { ageDe, maisonA } from '../sim/societe';
import { effetTrait, METIERS, nomTrait } from '../sim/traits';
import { oeufs } from './panneaux';

const POLICE = 'DejaVu Sans, sans-serif', SERIF = 'DejaVu Serif, serif';
const ONGLETS = ['Moi', 'Commandes', 'Les gens', 'Les royaumes', 'La carte', 'Le journal'] as const;
export type Onglet = (typeof ONGLETS)[number];

export class PanneauCarnet {
  private c: Phaser.GameObjects.Container;
  private onglet: Onglet = 'Moi';
  private defile = 0;
  /** `plein` : la grande carte (M, décidé après les tests de la V2) : tout l'écran. */
  constructor(private s: Phaser.Scene, private m: Monde, private texCarte: string, private pasCarte: number, onglet?: Onglet, private plein = false) {
    if (onglet) this.onglet = onglet;
    this.c = s.add.container(0, 0).setDepth(60);
    this.dessiner();
    s.input.on('wheel', this.molette, this);
  }
  private molette = (_p: unknown, _o: unknown, _dx: number, dy: number) => { this.defile = Math.max(0, this.defile + (dy > 0 ? 3 : -3)); this.dessiner(); };
  fermer(): void { this.s.input.off('wheel', this.molette, this); this.c.destroy(); }
  ongletSuivant(): void { this.onglet = ONGLETS[(ONGLETS.indexOf(this.onglet) + 1) % ONGLETS.length]; this.defile = 0; this.dessiner(); }

  dessiner(): void {
    const { s } = this;
    this.c.removeAll(true);
    const grand = this.plein && this.onglet === 'La carte';
    const W = grand ? s.scale.width - 20 : Math.min(980, s.scale.width - 30), H = grand ? s.scale.height - 20 : Math.min(620, s.scale.height - 30), x0 = (s.scale.width - W) / 2, y0 = (s.scale.height - H) / 2;
    this.c.add(s.add.rectangle(x0, y0, W, H, 0x3a2a1a, 0.97).setOrigin(0).setStrokeStyle(3, 0x8a6a3e));
    this.c.add(s.add.rectangle(x0 + 10, y0 + 46, W - 20, H - 80, 0xefe3c6, 1).setOrigin(0));
    // Les onglets.
    let x = x0 + 14;
    for (const o of ONGLETS) {
      const t = s.add.text(x, y0 + 12, o, { fontFamily: SERIF, fontSize: '15px', color: o === this.onglet ? '#2b2116' : '#f3ecd9', backgroundColor: o === this.onglet ? '#efe3c6' : '#5a4630', padding: { x: 10, y: 5 } })
        .setInteractive({ useHandCursor: true }).on('pointerdown', () => { this.onglet = o; this.defile = 0; this.dessiner(); });
      this.c.add(t);
      x += t.width + 6;
    }
    this.c.add(s.add.text(x0 + W / 2, y0 + H - 18, 'Tab : onglet suivant · molette : faire défiler · Échap : fermer', { fontFamily: POLICE, fontSize: '12px', color: '#e0d2b0' }).setOrigin(0.5));
    const zone = { x: x0 + 26, y: y0 + 60, w: W - 52, h: H - 110 };
    if (this.onglet === 'La carte') { this.carte(zone); return; }
    const lignes = this.lignes();
    const parPage = Math.floor(zone.h / 19);
    this.defile = Math.min(this.defile, Math.max(0, lignes.length - parPage));
    const vues = lignes.slice(this.defile, this.defile + parPage);
    this.c.add(s.add.text(zone.x, zone.y, vues.join('\n'), { fontFamily: POLICE, fontSize: '13px', color: '#2b2116', lineSpacing: 4, wordWrap: { width: zone.w } }));
  }

  /** Le contenu de l'onglet, ligne par ligne. */
  private lignes(): string[] {
    const m = this.m, j = m.joueur, c = j.carnet, L: string[] = [];
    const nomDe = (id: string) => { if (id === 'joueur') return 'toi'; const h = m.habitants.find((x) => x.p.id === id); return h ? `${h.p.prenom} ${h.p.nom}${h.fiche.mort ? ' (†)' : ''}` : id; };
    switch (this.onglet) {
      case 'Moi': {
        const ma = maisonA(m.societe, 'joueur');
        L.push('LE NAUFRAGÉ', '');
        L.push(`🥚 ${oeufs(j.fiche.bourse)} · 🍲 ${j.fiche.faim > 70 ? 'rassasié' : j.fiche.faim > 35 ? 'a faim' : 'affamé'}`);
        L.push(`Ta place : ${j.place ? j.place.nom : 'aucune (tu es journalier)'}`);
        L.push(`Ta maison : ${ma ? `${ma.nom} (stade ${ma.stade})` : 'aucune'}`);
        L.push('', 'TES TRAITS');
        if (!j.fiche.traits.length) L.push("Aucun pour l'instant : tu en gagneras en jouant (à force de pratiquer un métier, par ce qui t'arrive).");
        for (const t of j.fiche.traits) L.push(`• ${nomTrait(t)} : ${effetTrait(t)}`);
        const pratique = Object.entries(j.fiche.pratique).filter(([r, h]) => METIERS.includes(r) && h > 0 && !j.fiche.traits.includes(`habile:${r}`));
        if (pratique.length) {
          L.push('', 'CE QUE TU APPRENDS');
          for (const [r, h] of pratique) { const f = h / REGLAGES.traits.habileApres; L.push(`• ${r} : ${f < 0.25 ? 'tu débutes' : f < 0.6 ? 'tu commences à connaître le métier' : 'tu y es presque habile'}`); }
        }
        // Les échelles (décidé, S19b) : où il en est, la marche suivante et ce qu'elle demande (telle que l'annonce la donne, jamais une liste de conditions).
        L.push('', 'LES ÉCHELLES');
        const pl = j.place?.place, role = pl?.role;
        const marche = (nomE: string, marches: string[], ici: number, suite: string) => L.push(`• ${nomE} : ${marches.map((x, i) => (i === ici ? `[${x}]` : x)).join(' → ')}${suite ? ` — ${suite}` : ''}`);
        marche('Un métier', ['journalier', 'une place', 'habile'], role && role !== 'garde' ? (j.fiche.traits.includes(`habile:${role}`) ? 2 : 1) : 0,
          role && role !== 'garde' ? (j.fiche.traits.includes(`habile:${role}`) ? '' : `à force de travailler à ta place, tu deviendras habile`) : "la prochaine marche : une place annoncée sur l'ardoise, choisie par le tavernier");
        const grades = ['journalier', 'recrue', 'garde', 'sergent', 'capitaine'];
        marche('La garde', grades, role === 'garde' ? Math.max(1, grades.indexOf(pl!.grade ?? 'recrue')) : 0, role === 'garde' ? 'la marche suivante : le grade au-dessus, quand il se libère (choisi par le capitaine)' : 'la prochaine marche : une place de recrue annoncée par le capitaine (il faut une arme)');
        marche('La cour', ['chevalier', 'héritier', 'roi'], -1, 'un haut fait, et que le roi t’apprécie : demande-lui l’adoubement');
        marche('La maison', ['aucune', 'bois', 'pierre', 'fer'], ma ? ma.stade : 0, ma ? (ma.stade < 3 ? 'agrandir sa propre maison : pas encore possible' : '') : 'les maisons à vendre sont sur l’ardoise');
        break;
      }
      case 'Commandes': {
        const miennes = commandesDuJoueur(m);
        L.push('EN COURS');
        if (!miennes.length) L.push("Aucune. (On les prend sur l'ardoise de la taverne, à la louée.)");
        for (const x of miennes) L.push(`• ${x.n} ${OBJETS[x.objet].nom} pour ${x.boutique.nom} · ${oeufs(x.prixUnite)} pièce · avant la fin du jour ${x.echeance}`);
        L.push('', 'TERMINÉES');
        if (!c.commandes.length) L.push('Aucune.');
        for (const x of [...c.commandes].reverse()) L.push(`• ${x.quand} : ${x.texte}`);
        break;
      }
      case 'Les gens': {
        const fiches = [...c.gens.values()].sort((a, b) => nomDe(a.id).localeCompare(nomDe(b.id)));
        if (!fiches.length) L.push("Tu n'as encore parlé à personne. (E près de quelqu'un : lui parler.)");
        for (const f of fiches) {
          const h = m.habitants.find((x) => x.p.id === f.id);
          if (!h) continue;
          const role = h.p.grade && h.p.grade !== h.p.role ? `${h.p.grade} (${h.p.role})` : h.p.role;
          L.push(`${h.p.prenom.toUpperCase()} ${h.p.nom.toUpperCase()}${h.fiche.mort ? ' (mort)' : ''} — ${role}, ${h.p.royaume === 'hors' ? 'le comptoir' : h.p.royaume}, ${Math.floor(ageDe(h, m.horloge))} ans · rencontré ${f.rencontre}`);
          L.push(`   traits : ${f.traits.length ? f.traits.map((t) => nomTrait(t, h.p.genre)).join(', ') : 'rien de marquant'} (vu ${f.vueLe})`);
          const l = lien(m.societe.relations, h.p.id, 'joueur');
          L.push(`   ${pronom(h.p)} ${avisEnMots(l?.avis)}${l?.pourquoi && l.pourquoi !== 'ils se côtoient' ? ` (${l.pourquoi})` : ''}`);
          const liens = [...c.liens.values()].filter((x) => x.a === h.p.id || x.b === h.p.id);
          for (const x of liens) L.push(`   ${x.palier} avec ${nomDe(x.a === h.p.id ? x.b : x.a)} (${x.appris})`);
        }
        const autres = [...c.liens.values()].filter((x) => !c.gens.has(x.a) && !c.gens.has(x.b));
        if (autres.length) {
          L.push('', "CE QU'ON T'A DIT DES AUTRES (le graphe n'est pas forcément à jour)");
          for (const x of autres) L.push(`• ${nomDe(x.a)} et ${nomDe(x.b)} : ${x.palier} (${x.appris})`);
        }
        break;
      }
      case 'Les royaumes': {
        L.push('LES LIEUX QUE TU CONNAIS (en lisant les panneaux, et ce que tu as vu)');
        if (!c.lieux.size) L.push("Aucun : lis les panneaux à l'entrée des villes et des forêts (E).");
        for (const l of c.lieux.values()) L.push(`• ${l.nom} (${l.appris})`);
        L.push('', 'LES ROYAUMES');
        for (const r of ['plaines', 'port', 'montagnes']) {
          const connus = [...c.gens.keys()].map((id) => m.habitants.find((h) => h.p.id === id)).filter((h) => h && h.p.royaume === r);
          const chefs = connus.filter((h) => h!.p.grade === 'roi' || h!.p.grade === 'capitaine' || h!.p.grade === 'intendant').map((h) => `${h!.p.grade} : ${h!.p.prenom} ${h!.p.nom}`);
          L.push(`• ${r} : ${connus.length} personne${connus.length > 1 ? 's' : ''} rencontrée${connus.length > 1 ? 's' : ''}${chefs.length ? ` · ${chefs.join(' · ')}` : ''}`);
        }
        L.push('', 'CE QUE TU AS APPRIS AUX LIEUX DE SAVOIR (parle à l’intendant, au capitaine ou à un sergent, à l’aubergiste du comptoir)');
        if (!c.savoirs.size) L.push('Rien encore.');
        for (const s of c.savoirs.values()) { L.push(`${s.titre.toUpperCase()} (${s.appris})`); for (const l of s.lignes) L.push(`   ${l}`); }
        L.push('', 'Qui tient la poule : tu ne le sais pas (le carnet ne la suit pas encore).');
        break;
      }
      case 'Le journal':
        if (!c.journal.length) L.push('Rien encore.');
        for (const x of [...c.journal].reverse()) L.push(`${x.quand} : ${x.texte}`);
        break;
    }
    return L;
  }

  /** La carte : l'île, là où l'on a vu (soi-même, ou en lisant un panneau) ; le reste est blanc. */
  private carte(z: { x: number; y: number; w: number; h: number }): void {
    const { s, m } = this, t = m.terrain, taille = Math.floor(t.n / this.pasCarte), ech = Math.min(z.w, z.h) / taille;
    const ox = z.x + (z.w - taille * ech) / 2, oy = z.y;
    this.c.add(s.add.image(ox, oy, this.texCarte).setOrigin(0).setScale(ech));
    // Le blanc de ce qu'on n'a pas vu (1 unité = taille / (n × tuile) pixels de la carte).
    const pxu = (taille * ech) / (t.n * t.tuile), g = s.add.graphics();
    g.fillStyle(0xefe3c6, 1);
    const c = m.joueur.carnet;
    for (let jj = 0; jj < COTE_VUE; jj++) for (let ii = 0; ii < COTE_VUE; ii++) {
      if (c.vu[jj * COTE_VUE + ii]) continue;
      const ux = ORIGINE_VUE + ii * CASE_VUE, uy = ORIGINE_VUE + jj * CASE_VUE;
      g.fillRect(ox + (ux - t.x0) * pxu - 0.5, oy + (uy - t.y0) * pxu - 0.5, CASE_VUE * pxu + 1, CASE_VUE * pxu + 1);
    }
    this.c.add(g);
    // Les lieux connus, et soi.
    // Les repères de sa place (T34) : ses chefs (là où ils sont), les lieux de son service.
    const poses: [number, number][] = [];
    for (const r of reperesDuRole(m)) {
      const px = ox + (r.x - t.x0) * pxu;
      let py = oy + (r.y - t.y0) * pxu;
      // (Deux repères au même endroit, le roi et le trésor au château : les étiquettes se rangent l'une sous l'autre.)
      while (poses.some(([x, y]) => Math.abs(x - px) < 140 && Math.abs(y - py) < 14)) py += 14;
      poses.push([px, py]);
      this.c.add(r.lieu ? s.add.rectangle(px, py, 8, 8, 0x8b5a2b).setStrokeStyle(2, 0x2b2116) : s.add.circle(px, py, 5, 0x5b8bd9).setStrokeStyle(2, 0x2b2116));
      this.c.add(s.add.text(px + 7, py - 7, r.qui, { fontFamily: POLICE, fontSize: '11px', color: '#2b2116', backgroundColor: '#efe3c6cc', padding: { x: 2, y: 1 } }));
    }
    const moi = s.add.circle(ox + (m.joueur.x - t.x0) * pxu, oy + (m.joueur.y - t.y0) * pxu, 5, 0xf2c94c).setStrokeStyle(2, 0x2b2116);
    this.c.add(moi);
    this.c.add(s.add.text(z.x + z.w, z.y, `Les lieux connus :\n${[...c.lieux.values()].map((l) => `• ${l.nom}`).join('\n') || '(aucun)'}`, { fontFamily: POLICE, fontSize: '12px', color: '#2b2116', align: 'right' }).setOrigin(1, 0));
  }
}
