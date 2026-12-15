// Les panneaux du joueur : l'échange avec une boutique, et le sac (à la Minecraft, décidé).
import { REGLAGES } from '../sim/reglages';
import Phaser from 'phaser';
import type { Boutique } from '../sim/economie';
import { type Monde } from '../sim/monde';
import { boire, acheterJoueur, commandesDuJoueur, expliquer, fabriquer, recettesDuJoueur, lireArdoise, livrerJoueur, nomObjet, prendreSurArdoise, prixPourAcheter, prixPourVendre, vendreJoueur } from '../sim/joueur';
import { compter, meilleurOutil } from '../sim/objets';
import { estLaLouee, lireHeure } from '../sim/temps';
import { apprendreAuLieu, demanderAuTavernier, parler, type Dialogue } from '../sim/dialogue';
import { demanderPardon } from '../sim/loi';
import { rendrePoule, vendrePoule } from '../sim/poule';
import type { Ordres } from '../sim/ordres';
import { adouber, marier } from '../sim/cour';
import type { Habitant } from '../sim/habitants';
import { capaciteDAchat, manger } from '../sim/economie';
import { capacite, OBJETS, type IdObjet } from '../sim/objets';
import { poserDans, prendreDans, type Contenant } from '../sim/contenants';

const POLICE = 'DejaVu Sans, sans-serif';
/** Un montant en œufs d'or (décidé : un œuf ne se coupe pas ; les grands nombres avec une espace : 12 500). */
export const oeufs = (n: number): string => `${Math.floor(n).toLocaleString('fr-FR').replace(/\u202f|\u00a0/g, ' ')} œuf${n >= 2 ? 's' : ''} d'or`;

/** Le panneau d'échange : à gauche ce que la boutique vend, à droite ce qu'on peut lui vendre. Clic : 1 ; Maj + clic : 10. */
export class PanneauEchange {
  private c: Phaser.GameObjects.Container;
  constructor(private s: Phaser.Scene, private m: Monde, readonly b: Boutique, private dire: (t: string) => void) {
    this.c = s.add.container(0, 0).setDepth(50);
    this.dessiner();
  }
  fermer(): void { this.c.destroy(); }
  dessiner(): void {
    const { s, m, b } = this;
    this.c.removeAll(true);
    const W = 640, H = 420, x0 = (s.scale.width - W) / 2, y0 = (s.scale.height - H) / 2;
    this.c.add(s.add.rectangle(x0, y0, W, H, 0x2b2116, 0.94).setOrigin(0).setStrokeStyle(2, 0xc9b98f));
    this.c.add(s.add.text(x0 + 16, y0 + 12, `${b.nom}`, { fontFamily: 'DejaVu Serif, serif', fontSize: '18px', color: '#f6d28a', fontStyle: 'bold' }));
    this.c.add(s.add.text(x0 + W - 16, y0 + 14, `ta bourse : 🥚 ${oeufs(m.joueur.fiche.bourse)}`, { fontFamily: POLICE, fontSize: '14px', color: '#fff' }).setOrigin(1, 0));
    this.c.add(s.add.text(x0 + 16, y0 + 44, 'Acheter (clic : 1 · Maj + clic : 10)', { fontFamily: POLICE, fontSize: '13px', color: '#c9b98f' }));
    this.c.add(s.add.text(x0 + W / 2 + 8, y0 + 44, 'Vendre (ce que la boutique achète)', { fontFamily: POLICE, fontSize: '13px', color: '#c9b98f' }));
    const ligne = (x: number, y: number, texte: string, ok: boolean, action: (n: number) => void) => {
      const t = s.add.text(x, y, texte, { fontFamily: POLICE, fontSize: '14px', color: ok ? '#ffffff' : '#7d7466', backgroundColor: ok ? '#3d3022' : undefined, padding: { x: 6, y: 3 } });
      if (ok) t.setInteractive({ useHandCursor: true }).on('pointerdown', (p: Phaser.Input.Pointer) => { action(p.event.shiftKey ? 10 : 1); this.dessiner(); });
      this.c.add(t);
    };
    // Ce que la boutique vend.
    let y = y0 + 68;
    const enVente = b.vend.filter((id) => (b.stock[id] ?? 0) > 0);
    if (!enVente.length) this.c.add(s.add.text(x0 + 16, y, 'Rien à vendre pour le moment.', { fontFamily: POLICE, fontSize: '13px', color: '#9a8f7c' }));
    for (const id of enVente.slice(0, 11)) {
      const p = prixPourAcheter(m, b, id), o = OBJETS[id];
      ligne(x0 + 16, y, `${o.icone} ${o.nom} · ${oeufs(p)} (${b.stock[id]})`, m.joueur.fiche.bourse >= p, (n) => {
        const k = acheterJoueur(m, b, id, n);
        this.dire(k ? `Tu achètes ${k} ${nomObjet(id).nom} (${oeufs(k * p)}).` : "Pas assez d'œufs d'or, ou plus de place dans ton sac.");
      });
      y += 28;
    }
    // Ce qu'on peut lui vendre.
    y = y0 + 68;
    const aVendre = [...new Set(m.joueur.fiche.sac.cases.filter((c) => c && b.achete.includes(c.id)).map((c) => c!.id))];
    if (!aVendre.length) this.c.add(s.add.text(x0 + W / 2 + 8, y, "Tu n'as rien que cette boutique achète.", { fontFamily: POLICE, fontSize: '13px', color: '#9a8f7c', wordWrap: { width: W / 2 - 24 } }));
    for (const id of aVendre.slice(0, 11)) {
      const p = prixPourVendre(m, b, id), o = OBJETS[id], n = m.joueur.fiche.sac.cases.reduce((a, c) => a + (c && c.id === id ? c.n : 0), 0);
      // (Pourquoi elle n'achète pas, dit tout de suite : plus d'argent, ou elle en a assez ; après les tests, déc. 2026.)
      const cap = capaciteDAchat(m.economie, b, id as IdObjet), pourquoi = cap.argent < 1 ? ' (plus d\'argent)' : cap.besoin < 1 ? ' (en a assez)' : ` (en prend ${Math.min(cap.argent, cap.besoin)})`;
      ligne(x0 + W / 2 + 8, y, `${o.icone} ${o.nom} ×${n} · ${oeufs(p)}${pourquoi}`, cap.argent >= 1 && cap.besoin >= 1, (k) => {
        const v = vendreJoueur(m, b, id as IdObjet, k);
        this.dire(v ? `Tu vends ${v} ${nomObjet(id as IdObjet).nom} (${oeufs(v * p)}).` : cap.argent < 1 ? `${b.nom} n'a plus d'argent (caisse : ${oeufs(b.caisse)}).` : `${b.nom} en a assez pour l'instant.`);
      });
      y += 28;
    }
    // Les commandes de l'ardoise à livrer ici.
    let yc = y0 + H - 52;
    for (const c of commandesDuJoueur(m, b)) {
      const o = OBJETS[c.objet], n = Math.min(c.n, compter(m.joueur.fiche.sac, c.objet));
      ligne(x0 + 16, yc, `📦 Livrer la commande : ${o.icone} ${o.nom} ${n}/${c.n} · ${oeufs(c.prixUnite)} pièce`, n > 0, () => {
        const k = livrerJoueur(m, c);
        this.dire(k ? `Tu livres ${k} ${o.nom} (${oeufs(k * c.prixUnite)}).${c.n > 0 ? ` Il en manque encore ${c.n}.` : ' Commande remplie !'}` : "La boutique n'a plus de quoi payer.");
      });
      yc -= 28;
    }
    this.c.add(s.add.text(x0 + W / 2, y0 + H - 22, 'E ou Échap : fermer', { fontFamily: POLICE, fontSize: '12px', color: '#c9b98f' }).setOrigin(0.5));
  }
}

/** Un contenant (l'audit, déc. 2026) : un coffre, une réserve, son étal, une tombe. À gauche ton sac (clic : poser), à droite ce qu'il
 *  garde (clic : prendre) ; clic : 1 (l'or : 10) ; Maj + clic : tout. Ce qui n'est pas à toi : on ne peut qu'y prendre (un vol). */
export class PanneauContenant {
  private c: Phaser.GameObjects.Container;
  constructor(private s: Phaser.Scene, private m: Monde, readonly ct: Contenant, private dire: (t: string) => void) {
    this.c = s.add.container(0, 0).setDepth(50);
    this.dessiner();
  }
  fermer(): void { this.c.destroy(); }
  dessiner(): void {
    const { s, m, ct } = this;
    this.c.removeAll(true);
    const W = 660, H = 460, x0 = (s.scale.width - W) / 2, y0 = (s.scale.height - H) / 2;
    this.c.add(s.add.rectangle(x0, y0, W, H, 0x2b2116, 0.94).setOrigin(0).setStrokeStyle(2, ct.aMoi ? 0xc9b98f : 0xd96b5a));
    this.c.add(s.add.text(x0 + 16, y0 + 12, ct.nom[0].toUpperCase() + ct.nom.slice(1), { fontFamily: 'DejaVu Serif, serif', fontSize: '18px', color: '#f6d28a', fontStyle: 'bold' }));
    this.c.add(s.add.text(x0 + W - 16, y0 + 14, `ta bourse : 🥚 ${oeufs(m.joueur.fiche.bourse)}`, { fontFamily: POLICE, fontSize: '14px', color: '#fff' }).setOrigin(1, 0));
    if (ct.explication) this.c.add(s.add.text(x0 + 16, y0 + 40, ct.explication, { fontFamily: POLICE, fontSize: '13px', color: '#c9b98f' }));
    else this.c.add(s.add.text(x0 + 16, y0 + 40, ct.aMoi ? 'C\'est à toi : prends et pose ce que tu veux (clic : 1, l\'or par 10 · Maj + clic : tout).' : "⚠ Ce n'est pas à toi : y prendre est un vol (si on te voit, on le saura).", { fontFamily: POLICE, fontSize: '13px', color: ct.aMoi ? '#c9b98f' : '#ff9a8a' }));
    const ligne = (x: number, y: number, texte: string, ok: boolean, action: (tout: boolean) => string) => {
      const t = s.add.text(x, y, texte, { fontFamily: POLICE, fontSize: '14px', color: ok ? '#ffffff' : '#7d7466', backgroundColor: ok ? '#3d3022' : undefined, padding: { x: 6, y: 3 } });
      if (ok) t.setInteractive({ useHandCursor: true }).on('pointerdown', (p: Phaser.Input.Pointer) => { this.dire(action(p.event.shiftKey)); this.dessiner(); });
      this.c.add(t);
    };
    const titre = (x: number, texte: string) => this.c.add(s.add.text(x, y0 + 66, texte, { fontFamily: POLICE, fontSize: '13px', color: '#c9b98f' }));
    const gauche = x0 + 16, droite = x0 + W / 2 + 8;
    titre(gauche, ct.poser || ct.poserOr ? 'Ton sac (clic : poser)' : 'Ton sac');
    if (ct.ouvert !== false) titre(droite, `${ct.nom} (clic : prendre)`);
    // Ton sac.
    let y = y0 + 90;
    const j = m.joueur, tien = [...new Set(j.fiche.sac.cases.filter((x) => x).map((x) => x!.id))];
    if (ct.poserOr && j.fiche.bourse > 0) { ligne(gauche, y, `🥚 tes œufs d'or (${oeufs(j.fiche.bourse)})`, true, (tout) => poserDans(m, ct, 'oeufs', tout ? j.fiche.bourse : 10)); y += 28; }
    if (!tien.length) this.c.add(s.add.text(gauche, y, 'Ton sac est vide.', { fontFamily: POLICE, fontSize: '13px', color: '#9a8f7c' }));
    for (const id of tien.slice(0, 10)) {
      const o = OBJETS[id], n = compter(j.fiche.sac, id);
      ligne(gauche, y, `${o.icone} ${o.nom} ×${n}`, ct.poser && id !== 'poule', (tout) => poserDans(m, ct, id, tout ? n : 1));
      y += 28;
    }
    // Ce qu'il garde (rien à voir chez quelqu'un à qui l'on donne).
    if (ct.ouvert === false) { this.c.add(s.add.text(x0 + W / 2, y0 + H - 22, 'E ou Échap : fermer', { fontFamily: POLICE, fontSize: '12px', color: '#c9b98f' }).setOrigin(0.5)); return; }
    y = y0 + 90;
    const or = ct.oeufs(), objets = ct.objets();
    if (or > 0) { ligne(droite, y, `🥚 ${oeufs(or)}`, true, (tout) => prendreDans(m, ct, 'oeufs', tout ? or : 10)); y += 28; }
    if (!or && !objets.length) this.c.add(s.add.text(droite, y, 'Vide.', { fontFamily: POLICE, fontSize: '13px', color: '#9a8f7c' }));
    for (const [id, n] of objets.slice(0, 10)) {
      const o = OBJETS[id];
      ligne(droite, y, `${o.icone} ${o.nom} ×${n}`, true, (tout) => prendreDans(m, ct, id, tout ? n : 1));
      y += 28;
    }
    this.c.add(s.add.text(x0 + W / 2, y0 + H - 22, 'E ou Échap : fermer', { fontFamily: POLICE, fontSize: '12px', color: '#c9b98f' }).setOrigin(0.5));
  }
}

/** L'ardoise de la taverne : les commandes, les places, les maisons. On la lit toute la journée ; on prend à la louée (7 h-8 h). */
export class PanneauArdoise {
  private c: Phaser.GameObjects.Container;
  constructor(private s: Phaser.Scene, private m: Monde, readonly royaume: string, private dire: (t: string) => void, private commercer: (() => void) | null, private lit: (() => void) | null = null) {
    this.c = s.add.container(0, 0).setDepth(50);
    this.dessiner();
  }
  fermer(): void { this.c.destroy(); }
  dessiner(): void {
    const { s, m } = this;
    this.c.removeAll(true);
    const W = 880, H = 560, x0 = (s.scale.width - W) / 2, y0 = (s.scale.height - H) / 2;
    const { commandes, annonces } = lireArdoise(m, this.royaume);
    const jour = lireHeure(m.horloge).jour;
    this.c.add(s.add.rectangle(x0, y0, W, H, 0x23272a, 0.97).setOrigin(0).setStrokeStyle(3, 0x8a6a3e));
    this.c.add(s.add.text(x0 + 16, y0 + 12, "📋 L'ardoise de la taverne", { fontFamily: 'DejaVu Serif, serif', fontSize: '19px', color: '#f3ecd9', fontStyle: 'bold' }));
    this.c.add(s.add.text(x0 + W - 16, y0 + 14, `ta bourse : 🥚 ${oeufs(m.joueur.fiche.bourse)}`, { fontFamily: POLICE, fontSize: '14px', color: '#fff' }).setOrigin(1, 0));
    // Comment ça marche, en une ligne (après les tests de déc. 2026 : « pas clair comment c'est censé fonctionner »).
    this.c.add(s.add.text(x0 + 16, y0 + 40, m.poule.cherchee === this.royaume ? '🐔 Le roi cherche sa poule : qui la lui rendra fera un haut fait.'
      : `Comment ça marche : on prend une commande ou une place ${estLaLouee(m.horloge) ? 'maintenant (c\'est la louée)' : 'à la louée, chaque matin de 7 h à 8 h'}, en cliquant dessus. Une commande : on récolte, puis on livre à la boutique (E : commercer → livrer) ; on est payé à la livraison.`,
      { fontFamily: POLICE, fontSize: '12px', color: '#d8d0bd', wordWrap: { width: W - 32 } }));
    // Une carte par ligne : ce que c'est, ce qu'on y gagne, ce qu'il faut, et pourquoi ce n'est pas possible maintenant.
    const carte = (x: number, y: number, a: Parameters<typeof expliquer>[1], action: () => string, largeur: number): number => {
      const e = expliquer(m, a), dispo = !e.pasMaintenant, prise = 'objet' in a && a.preneur === 'joueur';
      const t1 = s.add.text(x + 8, y + 5, e.titre + (prise ? '  ✔ prise par toi' : ''), { fontFamily: POLICE, fontSize: '13px', color: '#ffffff', fontStyle: 'bold', wordWrap: { width: largeur - 16 } });
      const t2 = s.add.text(x + 8, y + 7 + t1.height, `💰 ${e.gain}`, { fontFamily: POLICE, fontSize: '12px', color: '#a8d89a', wordWrap: { width: largeur - 16 } });
      const t3 = s.add.text(x + 8, y + 8 + t1.height + t2.height, `🧭 ${e.faut}`, { fontFamily: POLICE, fontSize: '12px', color: '#e6dcc4', wordWrap: { width: largeur - 16 } });
      const t4 = s.add.text(x + 8, y + 9 + t1.height + t2.height + t3.height, prise ? '' : dispo ? '👉 cliquer pour la prendre' : `⛔ pas maintenant : ${e.pasMaintenant}`, { fontFamily: POLICE, fontSize: '12px', color: dispo ? '#f6d28a' : '#e8955a', wordWrap: { width: largeur - 16 } });
      const h = 14 + t1.height + t2.height + t3.height + (prise ? 0 : t4.height);
      const fond = s.add.rectangle(x, y, largeur, h, dispo && !prise ? 0x3b3f42 : 0x2c3033, 1).setOrigin(0).setStrokeStyle(1, dispo && !prise ? 0xc9a45c : 0x55524c);
      fond.setInteractive({ useHandCursor: true }).on('pointerdown', () => { this.dire(prise ? `À livrer à ${(a as { boutique: { nom: string } }).boutique.nom}.` : dispo ? action() : `Pas maintenant : ${e.pasMaintenant}.`); this.dessiner(); });
      this.c.add([fond, t1, t2, t3, t4]);
      return h + 6;
    };
    const largeur = W / 2 - 24;
    // Les commandes.
    let y = y0 + 80;
    this.c.add(s.add.text(x0 + 16, y, 'Les commandes (récolter, livrer)', { fontFamily: POLICE, fontSize: '14px', color: '#f6d28a' })); y += 22;
    if (!commandes.length) { this.c.add(s.add.text(x0 + 16, y, 'Aucune pour le moment.', { fontFamily: POLICE, fontSize: '13px', color: '#8f887a' })); y += 22; }
    for (const c of commandes.slice(0, 5)) if (y < y0 + H - 110) y += carte(x0 + 16, y, c, () => prendreSurArdoise(m, c), largeur);
    // Les annonces.
    y = y0 + 80;
    const x1 = x0 + W / 2 + 4;
    this.c.add(s.add.text(x1, y, 'Les annonces (places, maisons)', { fontFamily: POLICE, fontSize: '14px', color: '#f6d28a' })); y += 22;
    if (!annonces.length) { this.c.add(s.add.text(x1, y, 'Aucune place libre, aucune maison à vendre.', { fontFamily: POLICE, fontSize: '13px', color: '#8f887a' })); y += 22; }
    for (const a of annonces.slice(0, 5)) if (y < y0 + H - 150) y += carte(x1, y, a, () => prendreSurArdoise(m, a), largeur);
    // Les chantiers du royaume : ils embauchent à la louée ; on peut aussi y aller travailler (E), payé à l'heure.
    for (const c of m.societe.chantiers.liste.filter((x) => x.royaume === this.royaume).slice(0, 3)) {
      const manque = Object.entries(c.matieres).filter(([, n]) => (n ?? 0) > 0).map(([k, n]) => `${n} ${OBJETS[k as keyof typeof OBJETS].nom}`);
      const t = s.add.text(x1, y, `🔨 ${c.nom} : ${REGLAGES.chantiers.paieHeure} œufs d'or l'heure, payés sur place · il reste ~${Math.ceil(c.heures)} h${manque.length ? ` · il manque ${manque.join(', ')}` : ''}`, { fontFamily: POLICE, fontSize: '13px', color: '#d8c9a8', wordWrap: { width: W / 2 - 30 } });
      this.c.add(t); y += t.height + 6;
    }
    // Où l'on en est.
    const miennes = commandesDuJoueur(m);
    const pied = [
      m.joueur.place ? `Ta place : ${m.joueur.place.nom}` : 'Pas de place (tu es journalier).',
      miennes.length ? `Tes commandes : ${miennes.map((c) => `${c.n} ${OBJETS[c.objet].nom} → ${c.boutique.nom} (jour ${c.echeance})`).join(' ; ')}` : '',
    ].filter(Boolean).join('\n');
    this.c.add(s.add.text(x0 + 16, y0 + H - 70, pied + `\n(jour ${jour})`, { fontFamily: POLICE, fontSize: '12px', color: '#d8d0bd', wordWrap: { width: W - 200 } }));
    // Un lit pour la nuit (décidé après les tests de la V2 : la fatigue ; on paie la taverne pour dormir).
    if (this.lit) {
      const l = s.add.text(x0 + W - 16, y0 + H - 74, `🛏 Un lit pour la nuit (${REGLAGES.vie.prixLit} œufs d'or)`, { fontFamily: POLICE, fontSize: '13px', color: '#fff', backgroundColor: '#5a4630', padding: { x: 8, y: 4 } }).setOrigin(1, 0)
        .setInteractive({ useHandCursor: true }).on('pointerdown', () => this.lit!());
      this.c.add(l);
    }
    if (this.commercer) {
      const b = s.add.text(x0 + W - 16, y0 + H - 44, '🍺 Commercer avec la taverne', { fontFamily: POLICE, fontSize: '13px', color: '#fff', backgroundColor: '#5a4630', padding: { x: 8, y: 4 } }).setOrigin(1, 0)
        .setInteractive({ useHandCursor: true }).on('pointerdown', () => this.commercer!());
      this.c.add(b);
    }
    this.c.add(s.add.text(x0 + W / 2, y0 + H - 18, 'E ou Échap : fermer', { fontFamily: POLICE, fontSize: '12px', color: '#c9b98f' }).setOrigin(0.5));
  }
}

/** Le sac (touche I) : les cases et leurs piles ; clic sur un plat : le manger. */
export class PanneauSac {
  private c: Phaser.GameObjects.Container;
  constructor(private s: Phaser.Scene, private m: Monde, private dire: (t: string) => void) {
    this.c = s.add.container(0, 0).setDepth(50);
    this.dessiner();
  }
  fermer(): void { this.c.destroy(); }
  dessiner(): void {
    const { s, m } = this, sac = m.joueur.fiche.sac;
    this.c.removeAll(true);
    const cols = 6, cote = 58, gap = 6, rangs = Math.ceil(capacite(sac.taille) / cols);
    const W = cols * (cote + gap) + 40, H = rangs * (cote + gap) + 132;
    const x0 = (s.scale.width - W) / 2, y0 = (s.scale.height - H) / 2;
    const noms: Record<string, string> = { poches: 'tes poches', besace: 'ta besace', sac: 'ton sac', sac_marchand: 'ton sac de marchand' };
    this.c.add(s.add.rectangle(x0, y0, W, H, 0x2b2116, 0.94).setOrigin(0).setStrokeStyle(2, 0xc9b98f));
    this.c.add(s.add.text(x0 + 16, y0 + 12, `Le sac : ${noms[sac.taille]} (${capacite(sac.taille)} cases)`, { fontFamily: 'DejaVu Serif, serif', fontSize: '17px', color: '#f6d28a', fontStyle: 'bold' }));
    this.c.add(s.add.text(x0 + 16, y0 + 40, `🥚 ${oeufs(m.joueur.fiche.bourse)} (la bourse : les œufs d'or ne prennent pas de place)`, { fontFamily: POLICE, fontSize: '13px', color: '#fff' }));
    // Ce qu'on a en main (après les tests de la V2 : « comment équiper un outil ? ») : le meilleur outil du sac, et l'épée.
    const pal = meilleurOutil(sac), outil = (['', 'outil', 'outil_pierre', 'outil_fer'] as const)[pal];
    const epee = compter(sac, 'arme') > 0 ? `🗡 épée (encore ~${m.joueur.fiche.arme} coups)` : '🗡 pas d\'épée (à mains nues)';
    this.c.add(s.add.text(x0 + 16, y0 + 60, `Équipé : ${outil ? `${OBJETS[outil].icone} ${OBJETS[outil].nom} (le meilleur de ton sac : tu t'en sers tout seul)` : '✋ pas d\'outil (à la main, lentement)'} · ${epee}`, { fontFamily: POLICE, fontSize: '12px', color: '#d8c9a8', wordWrap: { width: W - 32 } }));
    sac.cases.forEach((c, i) => {
      const x = x0 + 20 + (i % cols) * (cote + gap), y = y0 + 90 + Math.floor(i / cols) * (cote + gap);
      const r = s.add.rectangle(x, y, cote, cote, 0x4a3d2c).setOrigin(0).setStrokeStyle(3, i < 6 ? 0xc9b98f : 0x6b5b3e);
      this.c.add(r);
      if (!c) return;
      const o = OBJETS[c.id];
      this.c.add(s.add.text(x + cote / 2, y + cote / 2 - 4, o.icone, { fontSize: '26px' }).setOrigin(0.5));
      this.c.add(s.add.text(x + cote - 4, y + cote - 2, String(c.n), { fontFamily: POLICE, fontSize: '13px', color: '#fff', stroke: '#000', strokeThickness: 3 }).setOrigin(1, 1));
      r.setInteractive({ useHandCursor: !!o.nourrit }).on('pointerdown', () => {
        if (!o.nourrit) { this.dire(`${o.icone} ${o.nom} (${c.n} sur ${o.pile} par case)`); return; }
        // La bière, on la boit (moins fatigué ; décidé après les tests de la V2).
        if (c.id === 'biere') { this.dire(boire(m)); this.dessiner(); return; }
        const avant = c.id;
        // On mange d'abord ce sur quoi on a cliqué.
        const autres = m.joueur.fiche.sac.cases.map((x) => x);
        m.joueur.fiche.sac.cases = m.joueur.fiche.sac.cases.map((x) => (x && x.id === avant ? x : null));
        const mange = manger(m.joueur.fiche);
        m.joueur.fiche.sac.cases = autres.map((x) => (x && x.n > 0 ? x : null));
        this.dire(mange ? `Tu manges : ${OBJETS[mange].nom}.` : '');
        this.dessiner();
      });
    });
    this.c.add(s.add.text(x0 + W / 2, y0 + H - 22, 'I ou Échap : fermer · clic sur un plat : le manger · sur une bière : la boire', { fontFamily: POLICE, fontSize: '12px', color: '#c9b98f' }).setOrigin(0.5));
  }
}

/** Parler à quelqu'un : en bas de l'écran, le PNJ reste visible dans le monde. */
export class PanneauDialogue {
  private c: Phaser.GameObjects.Container;
  private d: Dialogue;
  /** Un groupe d'ordres ouvert (le joueur roi ou capitaine, V2). */
  private sous: Ordres | null = null;
  constructor(private s: Phaser.Scene, private m: Monde, readonly h: Habitant, private dire: (t: string) => void,
    private ouvrir: (sorte: 'commercer' | 'ardoise' | 'donner', d: Dialogue) => void) {
    this.c = s.add.container(0, 0).setDepth(50);
    this.d = parler(m, h);
    this.dessiner();
  }
  fermer(): void { this.c.destroy(); }
  dessiner(): void {
    const { s, d } = this;
    this.c.removeAll(true);
    const n = this.sous ? this.sous.choix.length + 1 : d.actions.length + d.ordres.length;
    const W = Math.min(860, s.scale.width - 40), H = Math.max(210, 70 + n * 40), x0 = (s.scale.width - W) / 2, y0 = Math.max(10, s.scale.height - H - 56);
    this.c.add(s.add.rectangle(x0, y0, W, H, 0x2b2116, 0.94).setOrigin(0).setStrokeStyle(2, 0xc9b98f));
    this.c.add(s.add.text(x0 + 14, y0 + 10, d.titre, { fontFamily: 'DejaVu Serif, serif', fontSize: '16px', color: '#f6d28a', fontStyle: 'bold' }));
    const lignes = [
      // (Sans répéter le lieu quand ce qu'il fait le dit déjà : « Le château · siège (Le château…) ».)
      d.fait.includes(d.place) ? d.fait : `${d.place} · ${d.fait}`,
      `Traits : ${d.traits.length ? d.traits.join(', ') : 'rien de marquant'}`,
      d.avis,
      ...d.dit,
    ];
    this.c.add(s.add.text(x0 + 14, y0 + 36, lignes.join('\n'), { fontFamily: POLICE, fontSize: '13px', color: '#ffffff', lineSpacing: 3, wordWrap: { width: W - 260 } }));
    let y = y0 + 36;
    // Les ordres : un bouton par groupe ; ouvert, ses choix (grisés avec leur raison), et « retour ».
    const bouton = (texte: string, raison: string | null, clic: () => void) => {
      const t = s.add.text(x0 + W - 14, y, texte + (raison ? `\n(${raison})` : ''), { fontFamily: POLICE, fontSize: '13px', color: raison ? '#8f887a' : '#fff', backgroundColor: raison ? undefined : '#3f5a30', padding: { x: 6, y: 3 }, align: 'right', wordWrap: { width: 300 } }).setOrigin(1, 0);
      if (!raison) t.setInteractive({ useHandCursor: true }).on('pointerdown', clic);
      this.c.add(t); y += t.height + 6;
    };
    if (this.sous) {
      for (const o of this.sous.choix) bouton(o.texte, o.raison, () => { this.dire(o.faire()); this.sous = null; this.d = parler(this.m, this.h); this.dessiner(); });
      bouton('← Retour', null, () => { this.sous = null; this.dessiner(); });
    } else for (const g of d.ordres) bouton(g.texte, null, () => { this.sous = g; this.dessiner(); });
    if (!this.sous) for (const a of d.actions) {
      const t = s.add.text(x0 + W - 14, y, a.texte + (a.raison ? `\n(${a.raison})` : ''), { fontFamily: POLICE, fontSize: '13px', color: a.raison ? '#8f887a' : '#fff', backgroundColor: a.raison ? undefined : '#5a4630', padding: { x: 6, y: 3 }, align: 'right', wordWrap: { width: 230 } }).setOrigin(1, 0);
      if (!a.raison) t.setInteractive({ useHandCursor: true }).on('pointerdown', () => {
        if (a.sorte === 'taverne') { this.dire(demanderAuTavernier(this.m, this.h)); this.d = parler(this.m, this.h); this.dessiner(); }
        else if (a.sorte === 'intendance' || a.sorte === 'caserne' || a.sorte === 'comptoir') this.dire(apprendreAuLieu(this.m, this.h, a.sorte));
        else if (a.sorte === 'vendrePoule') { this.dire(vendrePoule(this.m, this.h)); this.d = parler(this.m, this.h); this.dessiner(); }
        else if (a.sorte === 'rendrePoule') { this.dire(rendrePoule(this.m, this.h)); this.d = parler(this.m, this.h); this.dessiner(); }
        else if (a.sorte === 'adouber') { this.dire(adouber(this.m, this.h)); this.d = parler(this.m, this.h); this.dessiner(); }
        else if (a.sorte === 'marier') { this.dire(marier(this.m, this.h)); this.d = parler(this.m, this.h); this.dessiner(); }
        else if (a.sorte === 'pardon') { this.dire(demanderPardon(this.m, this.h)); this.d = parler(this.m, this.h); this.dessiner(); }
        else this.ouvrir(a.sorte, d);
      });
      this.c.add(t);
      y += t.height + 6;
    }
    this.c.add(s.add.text(x0 + W / 2, y0 + H - 16, 'E ou Échap : fermer · Tab : le carnet', { fontFamily: POLICE, fontSize: '12px', color: '#c9b98f' }).setOrigin(0.5));
  }
}

/** Fabriquer (touche F, v0.8) : une liste de recettes (décidé) ; tout le monde peut tout faire, lentement ; à son atelier, le spécialiste va plus vite. */
export class PanneauFabriquer {
  private c: Phaser.GameObjects.Container;
  constructor(private s: Phaser.Scene, private m: Monde, private dire: (t: string) => void, private fermerTout: () => void) {
    this.c = s.add.container(0, 0).setDepth(50);
    this.dessiner();
  }
  fermer(): void { this.c.destroy(); }
  dessiner(): void {
    const { s, m } = this;
    this.c.removeAll(true);
    const liste = recettesDuJoueur(m);
    const W = 720, H = 90 + liste.length * 30, x0 = (s.scale.width - W) / 2, y0 = Math.max(10, (s.scale.height - H) / 2);
    this.c.add(s.add.rectangle(x0, y0, W, H, 0x2b2116, 0.95).setOrigin(0).setStrokeStyle(2, 0xc9b98f));
    this.c.add(s.add.text(x0 + 16, y0 + 12, 'Fabriquer', { fontFamily: 'DejaVu Serif, serif', fontSize: '18px', color: '#f6d28a', fontStyle: 'bold' }));
    this.c.add(s.add.text(x0 + 16, y0 + 38, "Tout le monde peut tout faire, lentement ; à ton atelier (ta place), tu vas plus vite.", { fontFamily: POLICE, fontSize: '12px', color: '#c9b98f' }));
    liste.forEach((x, i) => {
      const o = OBJETS[x.r.sortie], ent = Object.entries(x.r.entrees).map(([id, n]) => `${n} ${OBJETS[id as IdObjet].icone}`).join(' + ');
      const t = s.add.text(x0 + 16, y0 + 62 + i * 30, `${o.icone} ${o.nom} ← ${ent} · ${x.heures} h (${x.r.metier})${x.manque ? `   (${x.manque})` : ''}`, { fontFamily: POLICE, fontSize: '13px', color: x.manque ? '#7d7466' : '#fff', backgroundColor: x.manque ? undefined : '#3d3022', padding: { x: 6, y: 3 } });
      if (!x.manque) t.setInteractive({ useHandCursor: true }).on('pointerdown', () => { this.dire(fabriquer(m, i)); this.fermerTout(); });
      this.c.add(t);
    });
    this.c.add(s.add.text(x0 + W / 2, y0 + H - 16, 'F ou Échap : fermer', { fontFamily: POLICE, fontSize: '12px', color: '#c9b98f' }).setOrigin(0.5));
  }
}

/** Un choix pressant : un garde te somme de te rendre ; des bandits te barrent la route. */
export class PanneauChoix {
  private c: Phaser.GameObjects.Container;
  constructor(s: Phaser.Scene, titre: string, texte: string, choix: { texte: string; faire: () => void }[]) {
    this.c = s.add.container(0, 0).setDepth(55);
    const W = 600, x0 = (s.scale.width - W) / 2, y0 = s.scale.height / 2 - 80;
    const fond = s.add.rectangle(x0, y0, W, 100, 0x3a1d16, 0.96).setOrigin(0).setStrokeStyle(3, 0xd96b4a);
    this.c.add(fond);
    this.c.add(s.add.text(x0 + 16, y0 + 12, titre, { fontFamily: 'DejaVu Serif, serif', fontSize: '17px', color: '#ffd9a8', fontStyle: 'bold' }));
    const t0 = s.add.text(x0 + 16, y0 + 40, texte, { fontFamily: POLICE, fontSize: '14px', color: '#fff', wordWrap: { width: W - 32 } });
    this.c.add(t0);
    // Les boutons, à la ligne quand la ligne est pleine (après les tests de la V2 : ils sortaient du cadre).
    let x = x0 + 16, y = y0 + 52 + t0.height;
    for (const [i, ch] of choix.entries()) {
      // Numérotés (1 à 9, puis 0) : on choisit au clavier (après les tests de la V2).
      const t = s.add.text(x, y, i < 10 ? `[${(i + 1) % 10}] ${ch.texte}` : ch.texte, { fontFamily: POLICE, fontSize: '14px', color: '#fff', backgroundColor: '#6b3a2a', padding: { x: 10, y: 6 } })
        .setInteractive({ useHandCursor: true }).on('pointerdown', () => ch.faire());
      if (x > x0 + 16 && x + t.width > x0 + W - 16) { x = x0 + 16; y += t.height + 8; t.setPosition(x, y); }
      this.c.add(t); x += t.width + 12;
    }
    fond.setSize(W, y - y0 + 46);
  }
  fermer(): void { this.c.destroy(); }
}

/** Une liste de choix les uns sous les autres, au clavier (1 à 9, puis 0) ou à la souris (les scénarios de test). */
export class PanneauListe {
  private c: Phaser.GameObjects.Container;
  private touche: (ev: KeyboardEvent) => void;
  constructor(private s: Phaser.Scene, titre: string, texte: string, choix: { texte: string; detail?: string; faire: () => void }[]) {
    this.c = s.add.container(0, 0).setDepth(55);
    const W = Math.min(760, s.scale.width - 40), H = 96 + choix.length * 34, x0 = (s.scale.width - W) / 2, y0 = Math.max(20, (s.scale.height - H) / 2);
    this.c.add(s.add.rectangle(x0, y0, W, H, 0x1e1810, 0.96).setOrigin(0).setStrokeStyle(3, 0xf6d28a));
    this.c.add(s.add.text(x0 + 16, y0 + 12, titre, { fontFamily: 'DejaVu Serif, serif', fontSize: '17px', color: '#f6d28a', fontStyle: 'bold' }));
    this.c.add(s.add.text(x0 + 16, y0 + 40, texte, { fontFamily: POLICE, fontSize: '13px', color: '#d8c9a8', wordWrap: { width: W - 32 } }));
    choix.forEach((ch, i) => {
      const t = s.add.text(x0 + 16, y0 + 72 + i * 34, `${(i + 1) % 10}. ${ch.texte}${ch.detail ? `  ·  ${ch.detail}` : ''}`, { fontFamily: POLICE, fontSize: '14px', color: '#fff', backgroundColor: '#3b3f42', padding: { x: 8, y: 5 } })
        .setInteractive({ useHandCursor: true }).on('pointerdown', () => ch.faire());
      this.c.add(t);
    });
    this.touche = (ev) => { const k = Number(ev.key); if (Number.isInteger(k) && ev.key !== ' ') { const ch = choix[(k + 9) % 10]; if (ch) ch.faire(); } };
    s.input.keyboard!.on('keydown', this.touche);
  }
  fermer(): void { this.s.input.keyboard!.off('keydown', this.touche); this.c.destroy(); }
}
