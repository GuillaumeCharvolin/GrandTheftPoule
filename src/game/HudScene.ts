// Le HUD (dans les coins, décidé) : l'heure, le bandeau du lieu, ce qu'on peut faire ; la nuit ; le mode triche.
import Phaser from 'phaser';
import { lumieresDe } from '../sim/lumieres';
import { gardeEnHauteurQuiVoit } from '../sim/vue';
import { effacerSauvegarde } from './stockage';
import { ici } from '../sim/ici';
import { couleurBandeau } from './couleurs';
import { taverneDe } from '../sim/lieux';
import { devenir } from '../sim/ordres';
import { portee, type Monde } from '../sim/monde';
import { abriIci, pourquoiLent, reperesDuRole, travailIci, commencerTravail, estimerTravail, dormirParTerre, dormirALaTaverne, attendre, commandesDuJoueur, ouSuisJe, taverneIci } from '../sim/joueur';
import { ageDe, maisonA, population } from '../sim/societe';
import { manger, type Boutique } from '../sim/economie';
import { OBJETS } from '../sim/objets';
import { oeufs, PanneauArdoise, PanneauChoix, PanneauListe, PanneauContenant, PanneauDialogue, PanneauEchange } from './panneaux';
import { dePersonne, type Contenant } from '../sim/contenants';
import { ecouter, finEcoute, garderEcoute } from '../sim/dialogue';
import { fuir, seRendre } from '../sim/loi';
import { repondreEmbuscade } from '../sim/bandes';
import type { Habitant } from '../sim/habitants';
import { PanneauCarnet, type Page } from './carnet';
import { nomTrait } from '../sim/traits';
import { REGLAGES } from '../sim/reglages';
import { NOMS_SOL, solA } from '../sim/terrain';
import { estLaLouee, lireHeure, noirceurNuit, texteHeure } from '../sim/temps';
import { ouEstLaPoule } from '../sim/poule';
import { IleScene, PXU } from './IleScene';
import { dessinerCarte } from './rendu';
import { SCENARIOS, scenario } from '../sim/scenarios';

const POLICE = 'DejaVu Sans, sans-serif', SERIF = 'DejaVu Serif, serif';
const PAS_CARTE = 4;
/** Une barre de dix cases (de 0 à 1). */
const barre = (k: number) => { const n = Math.max(0, Math.min(10, Math.round(k * 10))); return '▮'.repeat(n) + '▯'.repeat(10 - n); };

export class HudScene extends Phaser.Scene {
  private ile!: IleScene;
  private vision!: Phaser.GameObjects.Image;
  private nuit!: Phaser.Textures.CanvasTexture;
  private heure!: Phaser.GameObjects.Text;
  private bandeau!: Phaser.GameObjects.Text;
  private action!: Phaser.GameObjects.Text;
  private aide!: Phaser.GameObjects.Text;
  private triche!: Phaser.GameObjects.Text;
  private fiche!: Phaser.GameObjects.Text;
  private messages!: Phaser.GameObjects.Text;
  private journal: { t: string; jusqua: number }[] = [];
  echange?: PanneauEchange;
  contenant?: PanneauContenant;
  ardoise?: PanneauArdoise;
  dialogue?: PanneauDialogue;
  carnet?: PanneauCarnet;
  choix?: PanneauChoix;
  /** N : attendre (comme le MVP). */
  attente?: PanneauChoix;
  /** La liste des scénarios de test (triche : L). */
  scenarios?: PanneauListe;
  /** Le scénario en cours (?scenario=…) : ce qu'il faut observer. */
  private encadre!: Phaser.GameObjects.Text;
  private choixPour = '';
  private carte?: Phaser.GameObjects.Container;
  private dernierEndroit = '';
  private bandeauJusqua = 0;

  /** L'écran de la mort (dans un raid, une fois sur dix). */
  private mort!: Phaser.GameObjects.Text;
  /** L'œil : un garde en hauteur te voit (déc. 2026). */
  private guet!: Phaser.GameObjects.Text;
  private guetVu = -1;
  /** Celui à qui l'on parle (il écoute tant que dure la conversation : le dialogue, et ce qu'on ouvre depuis lui). */
  private interlocuteur?: Habitant;
  /** Les points de vie vus au dernier pas (on te frappe : les panneaux se ferment). */
  private pvVu = 0;
  constructor() { super('hud'); }

  private get monde(): Monde { return this.ile.monde; }

  create(): void {
    this.ile = this.scene.get('ile') as IleScene;
    // La nuit (après les tests de la V2 : un liseré noir apparaissait au bord de la vue) : une seule couche sombre, où l'on creuse
    // la vue autour du joueur (et, plus tard, la lumière des torches) ; pas de raccord, donc pas de liseré.
    this.nuit = this.textures.createCanvas('nuit', 16, 16)!;
    this.vision = this.add.image(0, 0, 'nuit').setOrigin(0);
    const boite = { fontFamily: POLICE, fontSize: '15px', color: '#ffffff', backgroundColor: 'rgba(30,24,16,0.72)', padding: { x: 10, y: 6 } };
    this.heure = this.add.text(12, 12, '', boite);
    this.guet = this.add.text(0, 60, '', { ...boite, fontSize: '14px', color: '#fff1a8' }).setOrigin(0.5, 0).setVisible(false);
    this.bandeau = this.add.text(0, 14, '', { fontFamily: SERIF, fontSize: '24px', fontStyle: 'bold', color: '#ffffff', padding: { x: 18, y: 8 } }).setOrigin(0.5, 0).setAlpha(0);
    this.action = this.add.text(0, 0, '', { ...boite, fontSize: '14px' }).setOrigin(0.5, 1);
    this.mort = this.add.text(0, 0, '☠ Tu es mort.\n\nN : recommencer la journée (depuis la sauvegarde de l\'aube)', { fontFamily: SERIF, fontSize: '28px', color: '#ffffff', backgroundColor: 'rgba(20,8,8,0.85)', align: 'center', padding: { x: 30, y: 20 } }).setOrigin(0.5).setDepth(50).setVisible(false);
    this.messages = this.add.text(12, 0, '', { fontFamily: POLICE, fontSize: '13px', color: '#ffffff', backgroundColor: 'rgba(30,24,16,0.6)', padding: { x: 8, y: 4 } }).setOrigin(0, 1);
    this.aide = this.add.text(0, 0, 'ZQSD : marcher · E : agir · V : voler · Espace : frapper · R : manger · le carnet : Tab, I, F, M, C, G, K · N : attendre · P : pause · F2 : triche',
      { fontFamily: POLICE, fontSize: '12px', color: '#f3ecd9', backgroundColor: 'rgba(30,24,16,0.55)', padding: { x: 8, y: 4 } }).setOrigin(1, 1);
    this.triche = this.add.text(0, 12, '', { ...boite, fontSize: '13px', color: '#f6d28a' }).setOrigin(1, 0).setVisible(false);
    this.fiche = this.add.text(12, 0, '', { ...boite, fontSize: '13px', wordWrap: { width: 560 } }).setOrigin(0, 1).setVisible(false);
    // Le scénario de test en cours (?scenario=…) : son titre et ce qu'il faut observer.
    const sc = scenario(new URLSearchParams(window.location.search).get('scenario'));
    this.encadre = this.add.text(12, 0, sc ? [`🧪 Scénario : ${sc.titre}`, ...sc.observer.map((l) => `• ${l}`), '(F2 puis L : les autres scénarios)'].join('\n') : '',
      { fontFamily: POLICE, fontSize: '13px', color: '#f3ecd9', backgroundColor: 'rgba(20,40,30,0.82)', padding: { x: 10, y: 8 }, wordWrap: { width: 520 } }).setVisible(!!sc).setDepth(5);
    const kb = this.input.keyboard!;
    // Le carnet (déc. 2026, décidé : « tout dans le carnet ») : chaque touche l'ouvre à sa page ; Échap le ferme.
    // Les flèches dans un panneau (décidé : une main sur ZQSD, l'autre sur les flèches ; les mêmes touches partout) : choisir ; E : valider.
    // (Le carnet a les siennes.)
    this.cadreFocus = this.add.graphics().setDepth(70);
    for (const [k, d] of [['UP', [0, -1]], ['DOWN', [0, 1]], ['LEFT', [-1, 0]], ['RIGHT', [1, 0]]] as [string, [number, number]][]) kb.on(`keydown-${k}`, () => this.bougerFocus(d));
    kb.on('keydown-I', () => this.ouvrirCarnet('Sac'));
    kb.on('keydown-C', () => this.ouvrirCarnet('Commandes'));
    kb.on('keydown-G', () => this.ouvrirCarnet('Les gens'));
    kb.on('keydown-K', () => this.ouvrirCarnet('Le savoir'));
    // Échap : fermer ce qui est ouvert ; sinon, la pause (P aussi).
    kb.on('keydown-ESC', () => { if (this.panneauOuvert && !this.pause) this.fermerPanneaux(); else this.basculerPause(); });
    kb.on('keydown-P', () => this.basculerPause());
    // M : la grande carte (ce qu'on a découvert) ; en triche, toute l'île (plus bas).
    kb.on('keydown-M', () => { if (!this.monde.triche.actif) this.ouvrirCarnet('Carte'); });
    // Les chiffres : choisir dans le menu ouvert, sans la souris (après les tests de la V2).
    kb.on('keydown', (ev: KeyboardEvent) => {
      if (!/^[0-9]$/.test(ev.key) || this.scenarios || (!this.panneauOuvert && !this.choix)) return;
      const choix = this.choixDuMenu()[(Number(ev.key) + 9) % 10];
      if (choix) choix.emit('pointerdown', { event: { shiftKey: false } });
    });
    kb.on('keydown-F', () => this.ouvrirCarnet('Fabriquer'));
    kb.addCapture('TAB');
    kb.on('keydown-TAB', () => { if (this.carnet) this.carnet.ongletSuivant(); else this.ouvrirCarnet('Moi'); });
    kb.on('keydown-R', () => { const id = manger(this.monde.joueur.fiche); this.dire(id ? `Tu manges : ${OBJETS[id].nom}.` : "Tu n'as rien à manger dans ton sac."); });
    kb.on('keydown-N', () => { if (this.attente) this.fermerPanneaux(); else this.ouvrirAttente(); });
    kb.on('keydown-F2', () => { this.monde.triche.actif = !this.monde.triche.actif; if (!this.monde.triche.actif) this.fermerCarte(); });
    kb.on('keydown', (ev: KeyboardEvent) => {
      const tr = this.monde.triche;
      if (!tr.actif) return;
      if (ev.key === 'l' || ev.key === 'L') { if (this.scenarios) this.fermerPanneaux(); else this.ouvrirScenarios(); return; }
      if (this.scenarios) return;
      if (ev.key === 'm' || ev.key === 'M') this.carte ? this.fermerCarte() : this.ouvrirCarte();
      if (ev.key === 'x' || ev.key === 'X') tr.fantome = !tr.fantome;
      if (ev.key === 'b' || ev.key === 'B') tr.vues = !tr.vues;
      if (ev.key === 'h' || ev.key === 'H') this.monde.horloge.t += REGLAGES.dureeJournee / 24;
      if (ev.key === 'o' || ev.key === 'O') { this.monde.joueur.fiche.bourse += 100; this.dire("Triche : +100 œufs d'or."); }
      if (ev.key === 'y' || ev.key === 'Y' || ev.key === 'j' || ev.key === 'J') { const r = ouSuisJe(this.monde).royaume; this.dire(r ? devenir(this.monde, ev.key.toLowerCase() === 'y' ? 'roi' : 'capitaine', r) : 'Triche : va dans un royaume.'); }
      if (ev.key === '+' || ev.key === '=') tr.vitesseTemps = Math.min(240, tr.vitesseTemps * 4);
      if (ev.key === '-' || ev.key === '6') tr.vitesseTemps = Math.max(1, tr.vitesseTemps / 4);
    });
  }

  update(): void {
    this.dessinerFocus();
    const W = this.scale.width, H = this.scale.height, m = this.monde, cam = this.ile.cameras.main;
    // On te frappe (décidé, 21/12) : tout panneau se ferme (sauf la pause).
    if (m.joueur.fiche.pv < this.pvVu && this.panneauOuvert && !this.pause) { this.fermerPanneaux(); this.dire('On te frappe !'); }
    this.pvVu = m.joueur.fiche.pv;
    // La conversation (décidé, 21/12) : il écoute tant qu'elle dure ; elle cesse s'il a plus pressé, si tu t'éloignes, s'il doit y aller.
    if (this.interlocuteur) { const pourquoi = garderEcoute(m, this.interlocuteur); if (pourquoi) { this.fermerPanneaux(); this.dire(pourquoi); } }
    this.mort.setPosition(W / 2, H / 2).setVisible(!!m.joueur.fiche.mort);
    // Un garde en hauteur te voit : l'œil (on le vérifie quelques fois par seconde).
    if (Math.floor(this.time.now / 250) !== this.guetVu) {
      this.guetVu = Math.floor(this.time.now / 250);
      const g = gardeEnHauteurQuiVoit(m);
      this.guet.setText(g ? `👁 Un garde te voit, de là-haut (${g.p.prenom})` : '').setVisible(!!g);
    }
    this.guet.setPosition(W / 2, 64);
    // La nuit, la forêt noire, le point de vue : la portée de vue (décidé : réduite, normale, grande).
    const p = portee(m, noirceurNuit(m.horloge));
    const sx = Math.round((m.joueur.x * PXU - cam.worldView.x) * cam.zoom), sy = Math.round((m.joueur.y * PXU - cam.worldView.y) * cam.zoom);
    const d = Math.round(p.rayon * PXU * cam.zoom * 2);
    this.vision.setVisible(p.noirceur > 0.01);
    if (p.noirceur > 0.01) {
      if (this.nuit.width !== W || this.nuit.height !== H) this.nuit.setSize(W, H);
      const c = this.nuit.getContext();
      c.globalCompositeOperation = 'source-over'; c.clearRect(0, 0, W, H);
      c.fillStyle = `rgba(8,10,24,${p.noirceur})`; c.fillRect(0, 0, W, H);
      // On creuse la vue : au centre, il ne reste qu'une part de la nuit (même tout près, la nuit est sombre) ; au bord, toute.
      c.globalCompositeOperation = 'destination-out';
      const g = c.createRadialGradient(sx, sy, 0, sx, sy, d / 2);
      g.addColorStop(0, `rgba(0,0,0,${1 - REGLAGES.noirceurDePres})`); g.addColorStop(0.55, `rgba(0,0,0,${(1 - REGLAGES.noirceurDePres) * 0.85})`); g.addColorStop(1, 'rgba(0,0,0,0)');
      c.fillStyle = g; c.fillRect(sx - d / 2, sy - d / 2, d, d);
      // Les lumières (déc. 2026) : elles s'allument seules à la nuit ; on voit de loin ce qu'elles éclairent.
      if (p.noirceur > 0.3) for (const q of lumieresDe(m.terrain)) {
        const lx = (q.x * PXU - cam.worldView.x) * cam.zoom, ly = (q.y * PXU - cam.worldView.y) * cam.zoom, lr = q.rayon * PXU * cam.zoom;
        if (lx < -lr || ly < -lr || lx > W + lr || ly > H + lr) continue;
        const gl = c.createRadialGradient(lx, ly, 0, lx, ly, lr);
        gl.addColorStop(0, 'rgba(0,0,0,0.85)'); gl.addColorStop(0.6, 'rgba(0,0,0,0.6)'); gl.addColorStop(1, 'rgba(0,0,0,0)');
        c.fillStyle = gl; c.fillRect(lx - lr, ly - lr, lr * 2, lr * 2);
      }
      c.globalCompositeOperation = 'source-over';
      // Une lueur chaude sur ce qui est éclairé.
      if (p.noirceur > 0.3) for (const q of lumieresDe(m.terrain)) {
        const lx = (q.x * PXU - cam.worldView.x) * cam.zoom, ly = (q.y * PXU - cam.worldView.y) * cam.zoom, lr = q.rayon * PXU * cam.zoom * 0.8;
        if (lx < -lr || ly < -lr || lx > W + lr || ly > H + lr) continue;
        const gl = c.createRadialGradient(lx, ly, 0, lx, ly, lr);
        gl.addColorStop(0, 'rgba(255,170,60,0.22)'); gl.addColorStop(1, 'rgba(255,170,60,0)');
        c.fillStyle = gl; c.fillRect(lx - lr, ly - lr, lr * 2, lr * 2);
      }
      this.nuit.refresh();
    }
    // L'heure, la bourse, la faim (décidé : dans les coins, des mots plutôt que des chiffres).
    const f = m.joueur.fiche.faim, faim = f > 70 ? 'rassasié' : f > 35 ? 'a faim' : f > 0 ? 'affamé' : 'affamé (tu faiblis)';
    const chezMoi = maisonA(m.societe, 'joueur'), miennes = commandesDuJoueur(m);
    this.heure.setText([
      `${texteHeure(m.horloge)}${estLaLouee(m.horloge) ? '  · la louée' : ''}${m.joueur.dort ? '  · 💤 tu dors' : ''}`,
      `${m.economie.pouleChez === 'joueur' ? '🐔 ' : ''}🥚 ${oeufs(m.joueur.fiche.bourse)}`,
      // Les barres, toujours visibles (après les tests de la V2 : « une barre plutôt qu'une phrase » ; affamé, elle clignote).
      `❤ ${barre(m.joueur.fiche.pv / m.joueur.fiche.pvMax)}   🍲 ${f <= 0 && Math.floor(this.time.now / 400) % 2 ? '          ' : barre(f / 100)} ${f <= 35 ? faim : ''}`,
      `💤 ${barre(m.joueur.fiche.fatigue / 100)} ${m.joueur.fiche.fatigue < REGLAGES.fatigue.seuil ? 'fatigué (va dormir : chez toi, à la taverne, dans un abri, ou par terre : N)' : ''}${m.joueur.ivresse >= REGLAGES.fatigue.ivre ? ' · 🍺 ivre' : ''}`,
      (() => { const l = pourquoiLent(m); return l.length ? `🐢 tu avances moins vite : ${l.join(', ')}` : ''; })(),
      ...reperesDuRole(m).filter((r) => !r.lieu).map((r) => `🧭 ${r.qui} : ${r.dir}${r.dist >= 1 ? ` (${r.dist} pas)` : ''}`),
      (() => { const r = ouSuisJe(m).royaume ?? ''; const n = m.joueur.fiche.etoiles[r] ?? 0; return n ? `${'★'.repeat(n)} ${n >= 3 ? 'banni' : 'recherché'} ici${m.joueur.enFuite[r] ? ' (en fuite)' : ''}` : ''; })(),
      m.joueur.place || chezMoi ? `${m.joueur.place ? `⚒ ${m.joueur.place.nom}` : ''}${m.joueur.place && chezMoi ? ' · ' : ''}${chezMoi ? `🏠 ${chezMoi.nom}` : ''}` : '',
      miennes.length ? `📦 ${miennes.map((c) => `${c.n} ${OBJETS[c.objet].nom} → ${c.boutique.nom}`).join(' ; ')}` : '',
    ].filter(Boolean).join('\n'));
    if (this.panneauOuvert) this.numeroter();
    this.encadre.setPosition(12, this.heure.y + this.heure.height + 8).setVisible(this.encadre.text !== '' && !this.panneauOuvert);
    // Le bandeau du lieu, en changeant d'endroit.
    const e = ouSuisJe(m);
    if (e.nom !== this.dernierEndroit) {
      this.dernierEndroit = e.nom;
      if (e.nom) {
        this.bandeau.setText(e.nom).setBackgroundColor(couleurBandeau(e.royaume) ?? 'rgba(30,24,16,0.78)');
        this.bandeauJusqua = this.time.now + 3500;
      }
    }
    this.bandeau.setPosition(W / 2, 14).setAlpha(Phaser.Math.Clamp((this.bandeauJusqua - this.time.now) / 600, 0, 1));
    // Ce qu'on peut faire, et où l'on est.
    // (Une seule liste, celle que la touche E suit aussi : src/sim/ici.ts.)
    const { texte, risque } = ici(m);
    this.action.setText(texte).setVisible(!!texte).setPosition(W / 2, H - 42).setColor(risque ? '#ffb0a0' : '#ffffff');
    this.aide.setPosition(W - 10, H - 10);
    // Les choix pressants : la sommation d'un garde, une embuscade.
    const pour = m.sommation ? `s:${m.sommation.garde}` : m.embuscade ? 'e' : '';
    if (pour !== this.choixPour) {
      this.choix?.fermer(); this.choix = undefined; this.choixPour = pour;
      // (Une sommation, une embuscade : ce qui était ouvert se ferme, décidé 21/12.)
      if (pour) this.fermerPanneaux();
      if (m.sommation) {
        const g = m.habitants.find((h) => h.p.id === m.sommation!.garde);
        this.choix = new PanneauChoix(this, `✋ ${g ? g.p.prenom : 'Un garde'} te somme de te rendre`, `« Au nom du royaume, rends-toi ! » (${'★'.repeat(m.joueur.fiche.etoiles[m.sommation.royaume] ?? 1)}) — se rendre : on te prend tout ce que tu portes (et, si tu as frappé, le cachot jusqu'au matin). Fuir : les gardes te poursuivront.`,
          [{ texte: 'Se rendre', faire: () => this.dire(seRendre(this.monde)) }, { texte: 'Fuir', faire: () => this.dire(fuir(this.monde)) }]);
      } else if (m.embuscade) {
        const e = m.embuscade;
        this.choix = new PanneauChoix(this, `🗡 Des bandits te barrent la route (${e.n})`, `« Ton or ou la vie ! » Ils demandent ${oeufs(e.peage)}.`,
          [{ texte: `Payer (${oeufs(e.peage)})`, faire: () => this.dire(repondreEmbuscade(this.monde, 'payer')) }, { texte: 'Se battre', faire: () => this.dire(repondreEmbuscade(this.monde, 'battre')) }, { texte: 'Fuir', faire: () => this.dire(repondreEmbuscade(this.monde, 'fuir')) }]);
      }
    }
    // Ce qui est arrivé au joueur (un trait gagné, une commande ratée…).
    for (const t of m.evenements.splice(0)) this.dire(t);
    const maintenant = this.time.now;
    this.journal = this.journal.filter((j) => j.jusqua > maintenant);
    this.messages.setText(this.journal.map((j) => j.t).join('\n')).setVisible(this.journal.length > 0 && !(this.ile.suivi && m.triche.actif)).setPosition(12, H - 12);
    // Le mode triche.
    this.triche.setVisible(m.triche.actif).setPosition(W - 12, 12);
    if (m.triche.actif) {
      const tr = m.triche;
      this.triche.setText([
        'MODE TRICHE (F2)',
        `position : ${m.joueur.x.toFixed(1)} ; ${m.joueur.y.toFixed(1)} · ${NOMS_SOL[solA(m.terrain, m.joueur.x, m.joueur.y)]}`,
        `temps : ×${tr.vitesseTemps} (+ / -) · H : une heure de plus · O : +100 œufs d'or · Y : devenir roi ici · J : devenir capitaine ici`,
        `Maj : courir ×8 · X : traverser les murs (${tr.fantome ? 'oui' : 'non'}) · B : la vue des PNJ (${tr.vues ? 'oui' : 'non'})`,
        'M : la carte de l\'île, avec la poule 🐔 (clic : y aller) · L : les scénarios de test',
        'clic sur un habitant : le suivre · l\'éditeur de carte : …/v0.3/editeur.html',
        `trésors : plaines ${oeufs(m.economie.tresors.plaines)} · port ${oeufs(m.economie.tresors.port)} · montagnes ${oeufs(m.economie.tresors.montagnes)}`,
        ...(() => {
          const pop = population(m.societe, m.habitants, m.horloge), st = m.societe.stats;
          return [
            `gens : ${Object.entries(pop).map(([k, v]) => `${k} ${v.gens}`).join(' · ')}`,
            `places libres : ${Object.entries(pop).filter(([, v]) => v.places).map(([k, v]) => `${k} ${v.places}`).join(' · ') || 'aucune'} · maisons à vendre : ${Object.values(pop).reduce((a, v) => a + v.maisons, 0)}`,
            `naissances ${st.naissances} · morts : vieillesse ${st.vieillesse}, faim ${st.faim} · couples ${st.couples} · naufragés ${st.naufrages} · migrations ${st.migrations}`,
            `poule : ${(() => { const id = m.economie.pouleChez; const h = m.habitants.find((x) => x.p.id === id); return id === 'joueur' ? 'chez toi' : h ? `${h.p.prenom} ${h.p.nom} (${h.p.role}${h.p.grade ? `, ${h.p.grade}` : ''}, ${h.p.royaume})` : id; })()} · usure ${Math.round(m.poule.usure)} · cherchée par ${m.poule.cherchee ?? 'personne'} · hauts faits : ${m.joueur.fiche.hautsFaits.join(', ') || 'aucun'}`,
            `ardoise : ${m.societe.ardoise.commandes.length} commandes · ${m.societe.ardoise.stats.livrees} livrées · bandits ${m.habitants.filter((h) => !h.fiche.mort && h.p.role === 'bandit').length} · crimes ${m.societe.loi.stats.crimes} (vus ${m.societe.loi.stats.vus}) · embuscades en cours ${m.societe.embuscades.length}`,
            (() => { const g = m.societe.guerre; return `guerre : ${g.guerres.map((w) => `${w.a} ⚔ ${w.b} (usure ${Math.round(w.usure[w.a] ?? 0)}/${Math.round(w.usure[w.b] ?? 0)})`).join(', ') || 'la paix'}${g.raids.length ? ` · raids : ${g.raids.map((r) => `${r.de}→${r.contre} (${r.but}, ${r.phase})`).join(', ')}` : ''} · prisonniers ${m.habitants.filter((h) => h.fiche.prisonnier && !h.fiche.mort).length}${g.journal.length ? ` · › ${g.journal[g.journal.length - 1].slice(0, 80)}` : ''}`; })(),
            ...m.societe.journal.slice(-3).map((l) => `› ${l.length > 110 ? l.slice(0, 110) + '…' : l}`),
          ];
        })(),
      ].join('\n'));
    }
    // L'habitant suivi (mode triche) : qui il est, ce qu'il fait, et pourquoi.
    const h = this.ile.suivi;
    this.fiche.setVisible(!!h && m.triche.actif).setPosition(12, H - 12);
    if (h && m.triche.actif) {
      const p = h.p, grade = p.grade && p.grade !== p.role ? `, ${p.grade}` : '';
      this.fiche.setText([
        `SUIVI : ${p.prenom} ${p.nom} — ${p.role}${grade} (${p.royaume}), ${Math.floor(ageDe(h, m.horloge))} ans${h.fiche.mort ? ' (mort)' : ''}`,
        `Chez soi : ${h.chezSoi}${maisonA(m.societe, p.id) ? ' (à lui)' : ''} · Travail : ${h.travail ? h.travail.nom : 'aucun (journalier)'}`,
        `Famille : ${[h.fiche.conjoint ? `en couple avec ${this.nomDe(h.fiche.conjoint)}` : 'seul', p.parents?.length ? `enfant de ${p.parents.map((x) => this.nomDe(x)).join(' et ')}` : '', (() => { const e = m.habitants.filter((o) => !o.fiche.mort && o.p.parents?.includes(p.id)); return e.length ? `${e.length} enfant${e.length > 1 ? 's' : ''} (${e.map((o) => o.p.prenom).join(', ')})` : ''; })()].filter(Boolean).join(' · ')}${h.vie.commande ? ` · commande : ${h.vie.commande.n} ${OBJETS[h.vie.commande.objet].nom} → ${h.vie.commande.nom}` : ''}`,
        `Traits : ${h.fiche.traits.map((t) => nomTrait(t, p.genre)).join(', ') || 'aucun'}`,
        `Fait : ${h.intention?.activite ?? '…'}`,
        `Bourse : ${oeufs(h.fiche.bourse)} · faim ${h.fiche.faim.toFixed(0)} · outil palier ${h.eco.outil.palier} · sac : ${h.fiche.sac.cases.filter(Boolean).map((c) => `${OBJETS[c!.id].icone}${c!.n}`).join(' ') || 'vide'}`,
        ...m.economie.boutiques.filter((b) => b.tenanciers.includes(h)).map((b) => `${b.proprio ? 'Son étal' : `Boutique (à ceux qui y travaillent) : ${b.nom}`} · ${b.proprio ? 'sa bourse' : `caisse ${oeufs(b.caisse)}`} · stock : ${(Object.entries(b.stock) as [keyof typeof OBJETS, number][]).filter(([, n]) => n > 0).map(([id, n]) => `${OBJETS[id].icone}${n}`).join(' ') || 'vide'}`),
        `Pourquoi : ${h.intention?.raison ?? '…'}`,
        '(clic ailleurs : revenir au joueur)',
      ].join('\n'));
    }
    if (this.carte) this.majCarte();
  }

  /** Un message, qui reste quelques secondes (en bas à gauche). */
  dire(t: string): void {
    if (!t) return;
    this.journal.push({ t, jusqua: this.time.now + 10000 });
    if (this.journal.length > 4) this.journal.shift();
  }

  private nomDe(id: string): string { const o = this.monde.habitants.find((x) => x.p.id === id); return o ? `${o.p.prenom} ${o.p.nom}${o.fiche.mort ? ' (†)' : ''}` : id; }

  /** L'ardoise de la taverne (et, de là, commercer avec la taverne). */
  ouvrirArdoise(royaume: string): void {
    this.fermerPanneaux();
    const b = this.monde.economie.boutiques.find((x) => x.id === taverneDe(royaume));
    this.ardoise = new PanneauArdoise(this, this.monde, royaume, (t) => this.dire(t), b ? () => this.ouvrirEchange(b) : null, () => this.prendreUnLit(royaume));
  }

  ouvrirDialogue(h: Habitant): void {
    this.fermerPanneaux();
    // Il s'arrête pour t'écouter, ou il refuse (décidé, 21/12 : le jeu ne se fige pas).
    const non = ecouter(this.monde, h);
    if (non) { this.dire(non); return; }
    this.interlocuteur = h;
    this.dialogue = new PanneauDialogue(this, this.monde, h, (t) => this.dire(t), (sorte, d) => {
      if (sorte === 'commercer' && d.boutique) this.ouvrirEchange(d.boutique, true);
      if (sorte === 'ardoise') { const r = taverneIci(this.monde); if (r) this.ouvrirArdoise(r); }
      if (sorte === 'donner' || sorte === 'acheter') this.ouvrirContenant(dePersonne(this.monde, h), true);
    });
  }

  /** Ouvrir le carnet à une page (déjà ouvert : y aller ; seul Échap le ferme, décidé). */
  ouvrirCarnet(page: Page): void {
    if (this.carnet) { this.carnet.allerA(page); return; }
    this.fermerPanneaux(); this.texteCarte();
    this.carnet = new PanneauCarnet(this, this.monde, 'carte', PAS_CARTE, page, (t) => this.dire(t), () => this.fermerPanneaux());
  }

  /** Ouvrir un contenant (un coffre, une réserve, son étal, une tombe) : prendre, poser. */
  ouvrirContenant(c: Contenant, garderLaConversation = false): void {
    this.fermerPanneaux(garderLaConversation);
    this.contenant = new PanneauContenant(this, this.monde, c, (t) => this.dire(t));
  }

  ouvrirEchange(b: Boutique, garderLaConversation = false): void {
    this.fermerPanneaux(garderLaConversation);
    this.echange = new PanneauEchange(this, this.monde, b, (t) => this.dire(t));
  }

  fermerPanneaux(garderLaConversation = false): void {
    if (!garderLaConversation && this.interlocuteur) { finEcoute(this.interlocuteur); this.interlocuteur = undefined; }
    this.echange?.fermer(); this.echange = undefined;
    this.contenant?.fermer(); this.contenant = undefined;
    this.ardoise?.fermer(); this.ardoise = undefined;
    this.dialogue?.fermer(); this.dialogue = undefined;
    this.carnet?.fermer(); this.carnet = undefined;
    this.attente?.fermer(); this.attente = undefined;
    this.scenarios?.fermer(); this.scenarios = undefined;
    this.pause?.fermer(); this.pause = undefined;
  }

  /** E sur un lieu de récolte ou un chantier : travailler jusqu'à une heure (le temps file ; décidé après les tests de la V2). */
  ouvrirTravail(): void {
    const w = travailIci(this.monde);
    if (!w) return;
    this.fermerPanneaux();
    const h = lireHeure(this.monde.horloge).heure;
    const aller = (heure: number) => () => { this.fermerPanneaux(); this.dire(commencerTravail(this.monde, heure)); };
    // Chaque durée dit ce qu'on y gagnera (à peu près) ; on ne propose que celles qui rapportent quelque chose (après les tests, déc. 2026).
    const durees: [string, number][] = [['une heure', Math.min(23.9, Math.floor(h) + 1 + (h % 1))]];
    if (h < 12) durees.push(["jusqu'à midi", 12]);
    if (h < 18) durees.push(["jusqu'au soir (18 h)", 18]);
    if (h < 22) durees.push(["jusqu'à la nuit (22 h)", 22]);
    const choix: { texte: string; faire: () => void }[] = [];
    for (const [texte, heure] of durees) { const e = estimerTravail(this.monde, heure); if (e && e.n >= 1) choix.push({ texte: `${texte} : ≈ ${e.n} ${e.quoi}`, faire: aller(heure) }); }
    if (!choix.length) { const e = estimerTravail(this.monde, durees.at(-1)![1]); this.dire(w.sorte === 'boutique' ? 'Il est trop tard pour travailler aujourd\'hui.' : w.sorte === 'chantier' ? `Le chantier ne te paierait rien aujourd'hui (${e && e.n === 0 ? 'il attend ses matières, ou sa caisse est vide' : 'il est trop tard'}).` : `Ici, tu ne récolterais rien d'ici ${durees.at(-1)![1]} h (${OBJETS[w.id].nom} : trop lent à la main, ou ton sac est plein).`); return; }
    choix.push({ texte: 'Fermer', faire: () => this.fermerPanneaux() });
    this.attente = new PanneauChoix(this, w.sorte === 'boutique' ? `⚒ Travailler à ${w.b.nom}` : w.sorte === 'chantier' ? `🔨 Travailler au chantier (${w.c.nom})` : `⛏ Récolter ici (${OBJETS[w.id].nom})`,
      `Le temps file pendant que tu travailles (≈ : ce que tu y gagneras).${w.sorte === 'chantier' ? ` ${REGLAGES.chantiers.paieHeure} œufs d'or l'heure, payés sur place.` : w.sorte === 'boutique' ? ' Tu tiens la boutique avec tes collègues (on t’achète, on fabrique) ; en t\'arrêtant, tu prends ta part de la caisse selon tes heures.' : ''} Fatigué, on travaille moins bien.`, choix);
  }
  /** La taverne : un lit pour la nuit. */
  prendreUnLit(royaume: string): void { this.fermerPanneaux(); this.dire(dormirALaTaverne(this.monde, royaume)); }

  /** Triche, L : les scénarios de test (chacun prépare l'île et dit ce qu'il faut observer). */
  private ouvrirScenarios(): void {
    this.fermerPanneaux();
    this.scenarios = new PanneauListe(this, '🧪 Les scénarios de test', "Chacun repart d'une île neuve, préparée pour montrer un système (un chiffre ou un clic ; L ou Échap : fermer).",
      SCENARIOS.map((s) => ({ texte: s.titre, detail: s.systeme.replace('.md', ''), faire: () => { window.location.search = `?scenario=${s.id}`; } })));
  }

  /** N : attendre jusqu'à… (comme le MVP) ; le monde continue pendant ce temps. */
  private ouvrirAttente(): void {
    this.fermerPanneaux();
    const h = Math.floor(lireHeure(this.monde.horloge).heure);
    const aller = (heure: number) => () => { this.fermerPanneaux(); this.dire(attendre(this.monde, heure)); };
    this.attente = new PanneauChoix(this, '⏳ Attendre', `Le monde continue pendant ce temps (← → ↑ ↓ : choisir · E : valider · Échap : fermer).${this.monde.graine !== undefined ? ` · Ta partie : graine ${this.monde.graine} (?graine=${this.monde.graine} pour la rejouer).` : ''}`, [
      { texte: 'une heure', faire: aller((h + 1) % 24) }, { texte: 'midi', faire: aller(12) }, { texte: 'le soir (19 h)', faire: aller(19) },
      { texte: 'demain matin (7 h)', faire: aller(7) },
      { texte: abriIci(this.monde) ? `Dormir ici, à l'abri (${abriIci(this.monde)!.nom} : gratuit, mieux que par terre)` : 'Dormir ici, par terre (on se repose mal)', faire: () => { this.fermerPanneaux(); this.dire(dormirParTerre(this.monde)); } },
      { texte: "Recommencer la journée (depuis la sauvegarde de l'aube)", faire: () => { if (window.location.search) window.location.search = ''; else window.location.reload(); } },
      { texte: 'Nouvelle partie (efface la sauvegarde)', faire: () => { void effacerSauvegarde().then(() => { window.location.search = '?nouvelle'; }); } },
      { texte: 'Fermer', faire: () => this.fermerPanneaux() },
    ]);
  }

  get panneauOuvert(): boolean { return !!(this.echange || this.contenant || this.ardoise || this.dialogue || this.carnet || this.attente || this.scenarios || this.pause); }
  /** Le jeu est-il en pause ? (le monde s'arrête) */
  get enPause(): boolean { return !!this.pause; }
  private pause?: PanneauChoix;
  private basculerPause(): void {
    if (this.pause) { this.pause.fermer(); this.pause = undefined; return; }
    this.fermerPanneaux();
    this.pause = new PanneauChoix(this, '⏸ Pause', `Le monde est arrêté. P ou Échap : reprendre.${this.monde.graine !== undefined ? ` · Ta partie : graine ${this.monde.graine}.` : ''}`, [
      { texte: 'Reprendre', faire: () => this.basculerPause() },
      { texte: "Recommencer la journée (depuis l'aube)", faire: () => { if (window.location.search) window.location.search = ''; else window.location.reload(); } },
      { texte: 'Nouvelle partie', faire: () => { void effacerSauvegarde().then(() => { window.location.search = '?nouvelle'; }); } },
    ]);
  }
  // ─── Le choix au clavier dans les panneaux (décidé : les flèches choisissent, E valide, Échap ferme) ───
  private focus = 0;
  private dernierPanneau: Phaser.GameObjects.Container | null = null;
  private cadreFocus!: Phaser.GameObjects.Graphics;
  /** Le panneau qui reçoit le clavier (le plus « au-dessus » : une question, la pause, puis les autres) ; pas le carnet. */
  private panneauActif(): Phaser.GameObjects.Container | null {
    if (this.carnet) return null;
    const p = (this.choix ?? this.pause ?? this.attente ?? this.scenarios ?? this.contenant ?? this.echange ?? this.dialogue ?? this.ardoise) as unknown as { c?: Phaser.GameObjects.Container } | undefined;
    return p?.c?.active ? p.c : null;
  }
  /** Ce qu'on peut choisir dans ce panneau (ce qui se clique), dans l'ordre de lecture. */
  private elementsDuPanneau(): Phaser.GameObjects.GameObject[] {
    const c = this.panneauActif();
    if (!c) return [];
    if (c !== this.dernierPanneau) { this.dernierPanneau = c; this.focus = 0; }
    const tous: (Phaser.GameObjects.GameObject & { getBounds: () => Phaser.Geom.Rectangle })[] = [];
    const parcourir = (o: Phaser.GameObjects.GameObject) => {
      if (o instanceof Phaser.GameObjects.Container) o.list.forEach(parcourir);
      else if (o.input?.enabled && 'getBounds' in o) tous.push(o as never);
    };
    parcourir(c);
    const b = (o: { getBounds: () => Phaser.Geom.Rectangle }) => o.getBounds();
    return tous.sort((a, z) => (Math.abs(b(a).y - b(z).y) > 6 ? b(a).y - b(z).y : b(a).x - b(z).x));
  }
  /** Les flèches : passer à l'élément voisin dans cette direction (le plus proche, dans l'axe d'abord). */
  private bougerFocus(d: [number, number]): void {
    const els = this.elementsDuPanneau() as (Phaser.GameObjects.GameObject & { getBounds: () => Phaser.Geom.Rectangle })[];
    if (!els.length) return;
    this.focus = Math.min(this.focus, els.length - 1);
    const de = els[this.focus].getBounds();
    let best = this.focus, score = Infinity;
    els.forEach((o, i) => {
      if (i === this.focus) return;
      const r = o.getBounds(), dx = r.centerX - de.centerX, dy = r.centerY - de.centerY, avant = dx * d[0] + dy * d[1], cote = Math.abs(dx * d[1] - dy * d[0]);
      if (avant <= 2) return;
      const sc = avant + 3 * cote;
      if (sc < score) { score = sc; best = i; }
    });
    this.focus = best;
  }
  /** E : valider l'élément choisi (Maj + E : comme Maj + clic, « tout »). */
  valider(maj = false): void {
    const els = this.elementsDuPanneau();
    const o = els[Math.min(this.focus, els.length - 1)];
    if (o) o.emit('pointerdown', { event: { shiftKey: maj } });
  }
  /** Le cadre autour de l'élément choisi. */
  private dessinerFocus(): void {
    this.cadreFocus.clear();
    const els = this.elementsDuPanneau() as (Phaser.GameObjects.GameObject & { getBounds: () => Phaser.Geom.Rectangle })[];
    if (!els.length) return;
    this.focus = Math.min(this.focus, els.length - 1);
    const r = els[this.focus].getBounds();
    this.cadreFocus.lineStyle(3, 0xf2c94c, 1).strokeRect(r.x - 3, r.y - 2, r.width + 6, r.height + 4);
  }

  /** Les choix du menu ouvert (ce qu'on peut cliquer), dans l'ordre de lecture ; numérotés à l'écran (1 à 9, puis 0). */
  private choixDuMenu(): Phaser.GameObjects.Text[] {
    const p = (this.pause ?? this.attente ?? this.choix ?? this.dialogue ?? this.ardoise) as unknown as { c?: Phaser.GameObjects.Container } | undefined;
    if (!p?.c?.active) return [];
    const tous: Phaser.GameObjects.Text[] = [];
    const parcourir = (o: Phaser.GameObjects.GameObject) => {
      if (o instanceof Phaser.GameObjects.Container) o.list.forEach(parcourir);
      else if (o instanceof Phaser.GameObjects.Text && o.input?.enabled) tous.push(o);
    };
    parcourir(p.c);
    return tous.sort((a, b) => (Math.abs(a.y - b.y) > 6 ? a.y - b.y : a.x - b.x)).slice(0, 10);
  }
  /** Le numéro devant chaque choix des listes (la discussion, l'ardoise) ; les petits menus se numérotent eux-mêmes. */
  private numeroter(): void {
    if (!this.dialogue && !this.ardoise) return;
    this.choixDuMenu().forEach((t, i) => {
      const n = `${(i + 1) % 10}`, deja = /^\[\d\] /.exec(t.text);
      if (deja && deja[0] === `[${n}] `) return;
      t.setText(`[${n}] ${deja ? t.text.slice(4) : t.text}`);
    });
  }

  /** Le bâtiment dans lequel on est, ou dont on est devant la porte. */


  /** La carte de l'île, dessinée une fois (pour le carnet et le mode triche). */
  private texteCarte(): void {
    const t = this.monde.terrain, taille = Math.floor(t.n / PAS_CARTE);
    if (!this.textures.exists('carte')) {
      const tex = this.textures.createCanvas('carte', taille, taille)!;
      dessinerCarte(tex.getContext(), t, PAS_CARTE); tex.refresh();
    }
  }

  private ouvrirCarte(): void {
    const t = this.monde.terrain, taille = Math.floor(t.n / PAS_CARTE);
    this.texteCarte();
    const H = this.scale.height, W = this.scale.width, s = (H * 0.86) / taille;
    const fond = this.add.rectangle(0, 0, W * 2, H * 2, 0x000000, 0.55).setOrigin(0.5);
    const img = this.add.image(0, 0, 'carte').setScale(s);
    const gens = this.add.graphics().setName('gens');
    const point = this.add.circle(0, 0, 5, 0xf2c94c).setStrokeStyle(2, 0x2b2116).setName('point');
    const poule = this.add.text(0, 0, '🐔', { fontFamily: POLICE, fontSize: '22px', backgroundColor: '#fff4c2', padding: { x: 2, y: 1 } }).setOrigin(0.5).setName('poule');
    const titre = this.add.text(0, -taille * s / 2 - 8, "L'île (mode triche) · clic : y aller · M : fermer", { fontFamily: POLICE, fontSize: '14px', color: '#fff' }).setOrigin(0.5, 1);
    this.carte = this.add.container(W / 2, H / 2 + 10, [fond, img, gens, point, poule, titre]);
    img.setInteractive().on('pointerdown', (ptr: Phaser.Input.Pointer) => {
      const lx = (ptr.x - (W / 2 - (taille * s) / 2)) / s, ly = (ptr.y - (H / 2 + 10 - (taille * s) / 2)) / s;
      this.ile.teleporter(t.x0 + lx * PAS_CARTE * t.tuile, t.y0 + ly * PAS_CARTE * t.tuile);
    });
  }

  private majCarte(): void {
    const t = this.monde.terrain, taille = Math.floor(t.n / PAS_CARTE), s = (this.scale.height * 0.86) / taille;
    const pt = this.carte!.getByName('point') as Phaser.GameObjects.Arc;
    const gens = this.carte!.getByName('gens') as Phaser.GameObjects.Graphics;
    const ech = PAS_CARTE * t.tuile;
    gens.clear().fillStyle(0xb5231a);
    for (const h of this.monde.habitants) gens.fillRect(((h.x - t.x0) / ech - taille / 2) * s - 1.5, ((h.y - t.y0) / ech - taille / 2) * s - 1.5, 3, 3);
    pt.setPosition(((this.monde.joueur.x - t.x0) / (PAS_CARTE * t.tuile) - taille / 2) * s, ((this.monde.joueur.y - t.y0) / (PAS_CARTE * t.tuile) - taille / 2) * s);
    // La poule (décidé : le mode triche la montre sur la carte).
    const ou = ouEstLaPoule(this.monde), po = this.carte!.getByName('poule') as Phaser.GameObjects.Text;
    po.setVisible(!!ou);
    if (ou) po.setPosition(((ou[0] - t.x0) / ech - taille / 2) * s, ((ou[1] - t.y0) / ech - taille / 2) * s - 12);
  }

  private fermerCarte(): void { this.carte?.destroy(); this.carte = undefined; }
}
