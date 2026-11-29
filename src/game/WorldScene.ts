// Scène principale : dessine le monde et transmet les actions du joueur à la simulation.

import Phaser from 'phaser';
import { World } from '../sim/world';
import { CLASS_LABEL, isKO, type Character } from '../sim/character';
import { canSee, isAsleep, isBehind, visionRadius } from '../sim/perception';
import { attack, buy, consume, BUYERS, characterInFront, itemInReach, isWorking, put, sell, shopOf, take, TALK_REACH, theft, wouldSee, type ActionResult } from '../sim/actions';
import { COURONNE, ITEM_INFO, itemLabel, type ItemKind } from '../sim/items';
import { CHARGE_INSIGNE, CHARGE_LABEL, chargesOf, realRank, type ChargeId } from '../sim/charges';
import { REQUEST_TEXT } from '../sim/social';
import { infoPriceBlocked, payForInfo, payRound, roundBlocked, type InfoPrice, accuse, askFate, askJustice, explainJustice, explainRole, explainTrial, hoursLeft, askOpinion, isWorker, giftBlocked, repeatBlocked, speakBlocked, workBlocked, canTalk, collectTax, handTaxToKing, offerGold, offerItem, rumorStatus, speakOf, tellFact, work, type Reply } from '../sim/talk';
import { denounce, taxpayers } from '../sim/missions';
import { askCoup, askSponsor, askUprising } from '../sim/throne';
import { panelFor } from '../sim/panel';
import { TUNING } from '../data/tuning';
import { DAY_SECONDS } from '../sim/time';
import { shortBubble } from './bubble';
import { opinion } from '../sim/social';
import { ambitionLines, featLines, FEATS, PALIERS, knownCrimes, carnetPeople, heardLines, noteMet, notePanel, noteText, nowLines, palierOf, personSheet, secretLines, secretsLearned, SECRETS, type CarnetLine } from '../sim/carnet';
import { ENDING_TEXT } from '../data/endings';
import { appearanceOf, isFem } from '../data/villagers';
import { SENTENCE_LABEL } from '../sim/justice';
import { characterTexture, type View, drawMapCanvas, makeBubbleIcons, makeCharacterTextures, makeDoorTextures, makeItemTextures, TILE } from './textures';
import { doorOpen } from '../sim/buildings';
import type { MenuOption, UIScene } from './UIScene';

interface CharView {
  sprite: Phaser.GameObjects.Image;
  facing: Phaser.GameObjects.Image;
  label: Phaser.GameObjects.Text;
  bubble: Phaser.GameObjects.Text;
  iconBg: Phaser.GameObjects.Image;
  icon: Phaser.GameObjects.Image;
  /** L'objet tenu en main, visible (une épée pour un garde…). */
  held: Phaser.GameObjects.Image;
  /** Une flaque de sang sous un mort (pour ne pas le confondre avec un dormeur). */
  blood: Phaser.GameObjects.Ellipse;
  cls: string;
}

/** Vitesse maximale du temps quand on maintient T. */
const MAX_SPEED = 60;
/** Ce qui se passe chaque jour de la semaine (pour le menu « Attendre »). */
const CALENDAR_NOTE: Record<number, string> = { 1: 'impôt', 3: 'marché', 5: 'fête le soir' };
/** On garde une photo du monde par heure de jeu, sur les dernières 24 heures (touche B : revenir en arrière). */
const HISTORY_HOURS = 24;
/** Distances (en cases) : on lit les phrases jusqu'à… ; on voit les icônes jusqu'à… (≈ tout l'écran). */
const BUBBLE_TEXT_RANGE = 8;
const BUBBLE_ICON_RANGE = 22;

interface Bubble {
  v: CharView;
  x: number;
  top: number;
  mode: 'text' | 'icon';
  say: { text: string; icon?: string };
}

export class WorldScene extends Phaser.Scene {
  world!: World;
  /** Vitesse du temps : 1 normalement ; elle monte tant qu'on maintient T, et retombe dès qu'on relâche. */
  speed = 1;
  private holdT = 0;
  /** Photos du monde, une par heure de jeu (la plus récente à la fin). */
  private history: { t: number; json: string }[] = [];
  private historyHour = -1;
  debug = false;
  /** Triche V : afficher les portées (vue, proximité, parole, reconnaissance des gardes). */
  showRanges = false;
  /** Pendant un fondu au noir : les effets (cœurs, or…) attendent la fin pour s'afficher. */
  private fading = false;
  /** Les yeux des témoins (voir showEyes). */
  private eyes = new Map<string, Phaser.GameObjects.Image>();
  private redEyes = new Map<string, number>();
  private lastEventSeen = -1;
  private lastGold?: number;
  /** Le palier de chacun avec toi, à l'image précédente. */
  private lastPalier = new Map<string, string>();
  private lastHp?: number;
  private rangesGfx?: Phaser.GameObjects.Graphics;
  private views = new Map<string, CharView>();
  private itemViews = new Map<string, Phaser.GameObjects.Image>();
  private keys!: Record<string, Phaser.Input.Keyboard.Key>;
  /** Une scène de transition est en cours (fondu au noir) : le monde est figé. */
  cutscene = false;
  /** Texte affiché au centre de l'écran pendant une transition. */
  cutsceneText = '';
  private jailShown = false;
  private doors: { img: Phaser.GameObjects.Image; building: import('../sim/buildings').Building; x: number; y: number }[] = [];
  /** Surbrillance de ce avec quoi on peut interagir, et rappel des touches. */
  private highlight!: Phaser.GameObjects.Ellipse;
  private hint!: Phaser.GameObjects.Text;
  private victoryShown = false;
  private gameOverShown = false;
  /** L'introduction n'apparaît que pour une vraie partie (pas avec les paramètres de test). */
  private introShown = new URLSearchParams(window.location.search).toString() !== '';

  constructor() {
    super('world');
  }

  private get ui(): UIScene {
    return this.scene.get('ui') as UIScene;
  }

  create(): void {
    const params = new URLSearchParams(window.location.search);
    this.world = new World({
      startDay: Number(params.get('jour') ?? 1),
      startHour: Number(params.get('heure') ?? 6),
    });
    this.debug = params.has('debug');
    // Position de départ du joueur (pour tester) : ?x=31&y=21
    if (params.has('x') && params.has('y')) {
      this.world.player.pos = { x: Number(params.get('x')) + 0.5, y: Number(params.get('y')) + 0.5 };
    }
    if (params.has('or')) this.world.player.gold = Number(params.get('or'));
    // Objets de départ (pour tester) : ?objet=epee,dague
    for (const kind of (params.get('objet') ?? '').split(',').filter(Boolean)) {
      if (kind in ITEM_INFO) this.world.giveItem(this.world.player, this.world.createItem(kind as ItemKind, 'joueur'));
    }
    // Accès depuis la console du navigateur et les tests automatiques.
    (window as unknown as { __world: World }).__world = this.world;

    this.textures.addCanvas('carte', drawMapCanvas(this.world.map));
    this.add.image(0, 0, 'carte').setOrigin(0, 0).setDepth(0);
    makeCharacterTextures(this);
    makeItemTextures(this);
    makeBubbleIcons(this);
    makeDoorTextures(this);
    // Les portes des maisons : ouvertes si quelqu'un d'éveillé est à l'intérieur (de jour), fermées sinon.
    for (const b of this.world.buildings.buildings) {
      for (const d of b.doors) {
        const img = this.add.image(d.x * TILE, d.y * TILE, 'porte_fermee').setOrigin(0, 0).setDepth(1);
        this.doors.push({ img, building: b, x: d.x, y: d.y });
      }
    }
    // Les portails qui ne ferment aucune maison (la porte du château) sont toujours ouverts.
    const m = this.world.map;
    for (let y = 0; y < m.height; y++) {
      for (let x = 0; x < m.width; x++) {
        if (m.tile(x, y) === 'porte' && !this.world.buildings.byDoor.has(`${x},${y}`)) {
          this.add.image(x * TILE, y * TILE, 'porte_ouverte').setOrigin(0, 0).setDepth(1);
        }
      }
    }

    const cam = this.cameras.main;
    cam.setBounds(0, 0, this.world.map.width * TILE, this.world.map.height * TILE);
    // Un agrandissement ENTIER (×2, ×3…) : chaque pixel du dessin fait la même taille à l'écran
    // (avec ×1,5, ils faisaient tantôt 1, tantôt 2 pixels : un œil plus gros que l'autre, des rayures inégales).
    const fitZoom = () => cam.setZoom(Math.max(1, Math.round(this.scale.height / 480)));
    fitZoom();
    this.scale.on('resize', fitZoom);
    cam.roundPixels = true;
    this.syncViews();
    this.followPlayer();

    this.highlight = this.add.ellipse(0, 0, 26, 10).setStrokeStyle(2, 0xffe066, 0.95).setVisible(false);
    this.hint = this.add.text(0, 0, '', {
      fontFamily: 'monospace', fontSize: '16px', color: '#ffe066', stroke: '#000000', strokeThickness: 3,
    }).setOrigin(0.5, 0).setScale(0.5).setResolution(2).setVisible(false);

    // L'interface (nuit, heure, menus) est dans une scène à part, non zoomée.
    this.scene.launch('ui');

    const kb = this.input.keyboard!;
    this.keys = kb.addKeys('UP,DOWN,LEFT,RIGHT,W,A,S,D,Z,Q,T,B,V,TAB,F2,E,R,F,C,N,U,SPACE') as Record<string, Phaser.Input.Keyboard.Key>;
    kb.addCapture('TAB,SPACE');
  }

  private followPlayer(): void {
    this.cameras.main.startFollow(this.views.get(this.world.player.id)!.sprite, true, 0.15, 0.15);
  }

  update(_time: number, deltaMs: number): void {
    const ui = this.ui;
    const k = this.keys;
    const p = this.world.player;

    if (!this.introShown && !ui.menu) this.showIntro();
    if (this.world.victory && !this.victoryShown && !ui.menu && !this.cutscene) this.showVictory();
    if (this.world.gameOver && !this.gameOverShown && !ui.menu && !this.cutscene) this.showGameOver();
    if (p.jailedUntil !== undefined && !this.jailShown) this.playJail();
    if (p.jailedUntil === undefined) this.jailShown = false;
    if (!p.alive && !ui.menu) this.openDeathMenu();
    else if (this.world.playerPrompt && this.world.playerPrompt.answer === undefined && !ui.menu) this.openPromptMenu();
    const paused = !!ui.menu || this.cutscene;
    const canAct = !paused && p.alive && !isKO(p, this.world.clock.t) && p.jailedUntil === undefined && this.time.now - ui.closedAt > 150;

    if (canAct) {
      const just = Phaser.Input.Keyboard.JustDown;
      if (just(k.B)) this.rewind();
      if (just(k.TAB)) this.openCarnet('gens');
      if (just(k.F2)) this.debug = !this.debug; // (triche : tout voir)
      if (just(k.V)) {
        this.showRanges = !this.showRanges;
        if (this.showRanges) this.world.say('Vue (V) : les cases que voit chacun (rouge pour les gardes) ; rien dans le dos, les murs bloquent. Cercle bleu : ta portée pour parler.');
      }
      if (just(k.E)) this.report(take(this.world, p));
      if (just(k.R)) this.report(put(this.world, p));
      if (just(k.SPACE)) this.report(attack(this.world, p));
      if (just(k.C)) this.world.cycleHeld();
      if (just(k.U)) this.report(consume(this.world, p));
      if (just(k.F)) this.talk();
      if (just(k.N)) this.waitMenu();
    }

    const left = k.LEFT.isDown || k.A.isDown || k.Q.isDown;
    const right = k.RIGHT.isDown || k.D.isDown;
    const up = k.UP.isDown || k.W.isDown || k.Z.isDown;
    const down = k.DOWN.isDown || k.S.isDown;
    this.world.intent.move = canAct
      ? { x: (right ? 1 : 0) - (left ? 1 : 0), y: (down ? 1 : 0) - (up ? 1 : 0) }
      : { x: 0, y: 0 };

    if (!paused) {
      const dt = Math.min(deltaMs / 1000, 0.1);
      // Maintenir T : le temps accélère de plus en plus (×2, ×4… jusqu'à ×60) ; relâcher : retour à la normale.
      if (k.T.isDown && canAct) {
        this.holdT += dt;
        this.speed = Math.min(MAX_SPEED, Math.max(1, Math.round(Math.pow(2, this.holdT * 2.5))));
      } else {
        this.holdT = 0;
        // Assommé : le temps file (×4), pour qu'on ne reste pas devant un écran figé.
        this.speed = isKO(p, this.world.clock.t) ? TUNING.koAccel : 1;
      }
      this.world.update(dt * this.speed);
      this.recordHistory();
    }
    this.syncViews();
    // Les effets (cœurs, paliers, or, PV) attendent la fin d'un fondu au noir : sinon on ne les voit pas.
    if (!this.fading) {
      this.showHearts();
      this.showPalierChanges();
      this.floatChanges();
    }
    this.drawRanges();
    this.updateHighlight(canAct);
    for (const d of this.doors) {
      // Ouverte si on peut entrer, ou tant que quelqu'un la franchit (les habitants ont la clé).
      const passing = this.world.characters.some((c) => c.alive && !c.offmap &&
        Math.floor(c.pos.x) === d.x && Math.floor(c.pos.y) === d.y);
      const open = passing || doorOpen(d.building, this.world.characters, this.world.clock.hour, this.world.clock.t);
      const key = open ? 'porte_ouverte' : 'porte_fermee';
      if (d.img.texture.key !== key) d.img.setTexture(key);
    }
  }

  /**
   * Les cœurs : quand l'avis de quelqu'un sur toi change, des cœurs montent au-dessus de sa tête
   * (1, 2 ou 3 selon l'ampleur), ou un cœur brisé s'il baisse. Aussi chez les témoins d'une bonne ou d'une mauvaise action.
   */
  private showHearts(): void {
    const p = this.world.player;
    for (const c of this.world.npcs) {
      const d = c.heartDelta ?? 0;
      if (Math.abs(d) < 1) continue;
      c.heartDelta = 0;
      if (!c.alive || c.offmap || Math.hypot(c.pos.x - p.pos.x, c.pos.y - p.pos.y) > BUBBLE_ICON_RANGE) continue;
      const n = Math.abs(d) < 6 ? 1 : Math.abs(d) < 15 ? 2 : 3;
      const key = d > 0 ? 'ic_coeur' : 'ic_coeur_brise';
      for (let i = 0; i < n; i++) {
        const x = c.pos.x * TILE + (i - (n - 1) / 2) * 11, y = c.pos.y * TILE - 26;
        const img = this.add.image(x, y, key).setDepth(9800).setScale(1.3);
        // Les cœurs montent ; le cœur brisé tombe.
        this.tweens.add({ targets: img, y: d > 0 ? y - 26 : y + 14, alpha: 0, duration: 1400, delay: i * 120, ease: d > 0 ? 'Sine.easeOut' : 'Quad.easeIn', onComplete: () => img.destroy() });
      }
    }
  }

  /** Triche V : ce que voit chaque PNJ proche (les cases de son rectangle de vue, coupé par les murs). */
  private drawRanges(): void {
    if (!this.rangesGfx) this.rangesGfx = this.add.graphics().setDepth(9500);
    const g = this.rangesGfx.clear();
    if (!this.showRanges) return;
    const w = this.world;
    const p = w.player;
    const L = Math.ceil(visionRadius(w.clock.hour)) + 1;
    for (const c of w.npcs) {
      if (!c.alive || c.offmap || Math.hypot(c.pos.x - p.pos.x, c.pos.y - p.pos.y) > 16) continue;
      if (isAsleep(c) || isKO(c, w.clock.t)) {
        g.lineStyle(1, 0x8888aa, 0.6).strokeCircle(c.pos.x * TILE, c.pos.y * TILE, 8);
        continue;
      }
      const cx = Math.floor(c.pos.x), cy = Math.floor(c.pos.y);
      g.fillStyle(c.cls === 'garde' ? 0xff5030 : 0xffe060, 0.18);
      for (let dy = -L; dy <= L; dy++) {
        for (let dx = -L; dx <= L; dx++) {
          const cell = { x: cx + dx + 0.5, y: cy + dy + 0.5 };
          if ((dx || dy) && canSee(w.map, c, cell, w.clock.hour)) g.fillRect((cx + dx) * TILE + 1, (cy + dy) * TILE + 1, TILE - 2, TILE - 2);
        }
      }
    }
    g.lineStyle(2, 0x40a0ff, 0.9).strokeCircle(p.pos.x * TILE, p.pos.y * TILE, TALK_REACH * TILE);
  }

  /** Une photo du monde à chaque nouvelle heure de jeu (pour pouvoir revenir en arrière avec B). */
  private recordHistory(): void {
    const hour = Math.floor(this.world.clock.t / (DAY_SECONDS / 24));
    if (hour === this.historyHour) return;
    this.historyHour = hour;
    this.history.push({ t: this.world.clock.t, json: this.world.snapshot() });
    if (this.history.length > HISTORY_HOURS) this.history.shift();
  }

  /** B : revenir une heure en arrière (chaque appui remonte d'une heure de plus). */
  private rewind(): void {
    // La photo la plus récente est celle du début de l'heure en cours : on revient à celle d'avant.
    if (this.history.length < 2) return this.world.say('Impossible de remonter plus loin dans le temps.');
    this.history.pop();
    const back = this.history[this.history.length - 1];
    this.world.restore(back.json, 'Retour une heure en arrière.');
    this.historyHour = Math.floor(this.world.clock.t / (DAY_SECONDS / 24));
    this.followPlayer();
  }

  /** Surbrillance de la cible (objet ou personne) et rappel des touches possibles. */
  private updateHighlight(canAct: boolean): void {
    const w = this.world, p = w.player;
    let target: { x: number; y: number } | undefined;
    const keys: string[] = [];
    // Une action risquée ? Qui te verrait (et la victime prise par derrière ne voit rien).
    let risky = false;
    let unnoticed: string | undefined;
    const item = canAct ? itemInReach(w, p) : undefined;
    const who = canAct ? characterInFront(w, p, TALK_REACH) : undefined;
    const heldId = p.held >= 0 ? p.inventory[p.held] : undefined;
    const weapon = heldId ? ITEM_INFO[w.items.get(heldId)!.kind].weapon : undefined;
    if (item) {
      target = item.pos;
      const steal = theft(p, item.owner);
      risky = steal;
      const tag = steal ? (item.owner === COURONNE ? ' (vol grave)' : ' (vol)') : '';
      keys.push(item.kind === 'coffre' ? (item.owner === COURONNE ? `E fouiller le trésor du roi${tag}` : `E fouiller le coffre${tag}`) : `E prendre : ${itemLabel(item)}${tag}`);
    } else if (who && !who.offmap) {
      target = who.pos;
      const close = characterInFront(w, p) === who;
      const ko = isKO(who, w.clock.t);
      const helpless = !who.alive || ko || isAsleep(who);
      const behind = isBehind(who, p);
      if (who.alive && !ko) keys.push('F parler');
      if (close && (helpless || behind)) {
        keys.push(who.alive ? 'E voler sa bourse (vol)' : 'E fouiller le corps (vol)');
        risky = true;
      }
      if (close && who.alive) {
        risky = true;
        if (ko) keys.push(`Espace achever${weapon ? '' : ''} (meurtre)`);
        else if (weapon?.backstab && behind) keys.push('Espace poignarder (meurtre)');
        else keys.push(weapon ? 'Espace frapper (crime)' : 'Espace bousculer');
      }
      if (close && who.alive && heldId && (behind || helpless)) keys.push('R glisser dans sa poche');
      if (behind || helpless) unnoticed = who.id;
    }
    const night = w.clock.hour >= 20 || w.clock.hour < 5;
    if (canAct && night && !target) keys.push('N dormir ou attendre');
    // Les témoins : avant d'agir, on voit qui regarde.
    const seers = risky ? wouldSee(w, p, unnoticed) : [];
    if (risky) {
      const names = seers.slice(0, 3).map((c) => c.name).join(', ') + (seers.length > 3 ? '…' : '');
      keys.push(seers.length ? `${seers.length} témoin${seers.length > 1 ? 's' : ''} : ${names}` : 'personne ne te voit');
    }
    this.showEyes(seers);
    this.highlight.setVisible(!!target && canAct);
    if (target) this.highlight.setPosition(target.x * TILE, target.y * TILE + 12).setDepth(5);
    this.hint.setVisible(canAct && keys.length > 0);
    if (keys.length) {
      const text = keys.join('  ·  ');
      if (this.hint.text !== text) this.hint.setText(text);
      this.hint.setColor(risky && seers.length ? '#ffb0a0' : '#ffffff');
      const at = target ?? p.pos;
      this.hint.setPosition(at.x * TILE, at.y * TILE + 18).setDepth(9800);
    }
  }

  /**
   * Les yeux au-dessus des têtes : jaune pour ceux qui te verraient faire, rouge (quelques secondes) pour ceux
   * qui viennent de te voir commettre un crime.
   */
  private showEyes(seers: Character[]): void {
    const w = this.world;
    // Les crimes du joueur depuis la dernière image : leurs témoins voient rouge.
    for (let i = w.events.length - 1; i >= 0; i--) {
      const e = w.events[i];
      if (e.id <= this.lastEventSeen) break;
      if (e.actor === w.player.id && e.crime) for (const id of e.witnesses) this.redEyes.set(id, this.time.now + 4000);
    }
    this.lastEventSeen = w.events.at(-1)?.id ?? this.lastEventSeen;
    const yellow = new Set(seers.map((c) => c.id));
    const shown = new Set<string>();
    for (const c of w.npcs) {
      const red = (this.redEyes.get(c.id) ?? 0) > this.time.now;
      if (!c.alive || c.offmap || (!red && !yellow.has(c.id))) continue;
      shown.add(c.id);
      let img = this.eyes.get(c.id);
      if (!img) {
        img = this.add.image(0, 0, 'ic_oeil').setOrigin(0.5, 1).setScale(1.3);
        this.eyes.set(c.id, img);
      }
      const key = red ? 'ic_oeil_rouge' : 'ic_oeil';
      if (img.texture.key !== key) img.setTexture(key);
      img.setVisible(true).setPosition(c.pos.x * TILE, c.pos.y * TILE - 46).setDepth(9700);
    }
    for (const [id, img] of this.eyes) if (!shown.has(id)) img.setVisible(false);
  }

  /** La nuit, dormir à la belle étoile jusqu'à 6 h. */
  /**
   * N : attendre jusqu'à un moment précis (dormir la nuit, ou laisser passer le temps). Le monde continue de
   * tourner pendant ce temps : tout ce qui devait arriver arrive.
   */
  private waitMenu(): void {
    const w = this.world;
    const h = w.clock.hour;
    const at = (day: number, hour: number) => (day - 1) * DAY_SECONDS + (hour / 24) * DAY_SECONDS;
    const chased = w.npcs.some((c) => c.alive && c.brain.targetId === w.player.id && (c.brain.mode === 'combat' || c.brain.mode === 'arrestation'));
    const blocked = chased ? 'on te poursuit !' : undefined;
    const go = (t: number, text: string) => () => this.fade(text, () => w.skipTo(t), () => w.say(`${w.clock.label()}.`));
    const night = h >= 20 || h < 5;
    const nextDay = h < 5 ? w.clock.day : w.clock.day + 1;
    const options: MenuOption[] = [];
    if (night) options.push({ label: 'Dormir jusqu\'à l\'aube', action: go(at(nextDay, 6), 'Tu dors à la belle étoile…'), disabled: blocked });
    options.push({ label: 'Attendre une heure', action: go(w.clock.t + DAY_SECONDS / 24, 'Le temps passe…'), disabled: blocked });
    if (h < 12) options.push({ label: 'Attendre midi', action: go(at(w.clock.day, 12), 'Le temps passe…'), disabled: blocked });
    if (h < 18) options.push({ label: 'Attendre le soir (18 h)', action: go(at(w.clock.day, 18), 'Le temps passe…'), disabled: blocked });
    const nwd = ((nextDay - 1) % 5) + 1;
    options.push({ label: `Attendre demain matin (7 h)${CALENDAR_NOTE[nwd] ? ` (${CALENDAR_NOTE[nwd]})` : ''}`, action: go(at(nextDay, 7), 'Le temps passe…'), disabled: blocked });
    // Aller directement à un jour précis (le matin, 7 h).
    for (let d = nextDay + 1; d <= nextDay + 4; d++) {
      const wd = ((d - 1) % 5) + 1;
      options.push({ label: `Attendre le jour ${d}, 7 h${CALENDAR_NOTE[wd] ? ` (${CALENDAR_NOTE[wd]})` : ''}`, action: go(at(d, 7), 'Les jours passent…'), disabled: blocked });
    }
    options.push({ label: '← Retour', action: () => {} });
    this.ui.openMenu({ title: `Attendre… (${w.clock.label()})`, options });
  }

  /**
   * Le carnet (Tab) : ce que le joueur sait, et rien de plus. Quatre onglets ; ce qui n'est pas encore
   * débloqué est grisé, avec la façon de le débloquer.
   */
  private openCarnet(page: 'gens' | 'dit' | 'secrets' | 'ambitions' | 'faits' | 'maintenant' | { fiche: string }): void {
    const w = this.world;
    const tab = (id: typeof page, label: string): MenuOption => ({
      label: page === id ? `▸ ${label}` : `  ${label}`,
      action: () => this.openCarnet(id),
    });
    const tabs: MenuOption[] = [
      tab('gens', 'Les gens'),
      tab('dit', 'Ce qu\'on t\'a dit'),
      tab('secrets', `Les secrets du village (${secretsLearned(w)}/${SECRETS.length})`),
      tab('ambitions', 'Ambitions'),
      tab('faits', `Hauts faits (${Object.keys(w.notebook.feats ?? {}).length}/${FEATS.length})`),
      tab('maintenant', 'En ce moment'),
    ];
    const title = `CARNET — ${w.clock.label()}`;
    const gray = (l: CarnetLine) => ({ text: l.text, gray: l.locked });
    if (typeof page === 'object') {
      return this.ui.openMenu({ title, wide: true, tabCloses: true, lines: personSheet(w, page.fiche).map(gray),
        options: [{ label: '← Les gens', action: () => this.openCarnet('gens') }, ...tabs.slice(1)] });
    }
    if (page === 'gens') {
      // (espaces insécables : le texte ne fusionne pas les colonnes)
      const pad = (s: string, n: number) => (s.length > n ? s.slice(0, n - 1) + '…' : s.padEnd(n, '\u00a0'));
      const people = carnetPeople(w).map((x): MenuOption => ({
        label: `${pad(x.name + (x.dead ? ' †' : ''), 12)}${pad(x.role, 15)}${pad(x.palier ?? '?', 14)}${x.seen ?? 'jamais vu'}`,
        action: () => this.openCarnet({ fiche: x.id }),
        disabled: x.met ? undefined : 'à rencontrer',
      }));
      return this.ui.openMenu({ title, wide: true, tabCloses: true,
        lines: [{ text: `\u00a0\u00a0\u00a0\u00a0\u00a0${pad('Nom', 12)}${pad('Rôle', 15)}${pad('Avec toi', 14)}Vu pour la dernière fois` }],
        options: [...tabs, ...people], start: 0 });
    }
    const lines = page === 'dit' ? heardLines(w) : page === 'secrets' ? secretLines(w)
      : page === 'ambitions' ? ambitionLines(w) : page === 'faits' ? featLines(w) : nowLines(w);
    const order = ['gens', 'dit', 'secrets', 'ambitions', 'faits', 'maintenant'];
    this.ui.openMenu({ title, wide: true, tabCloses: true, lines: lines.map(gray), options: tabs, start: order.indexOf(page) });
  }

  /** Quand quelqu'un change de palier avec toi, on le voit : « Josse : Connaissance → Ami ». */
  private showPalierChanges(): void {
    const w = this.world, p = w.player;
    for (const c of w.npcs) {
      if (!c.alive) continue;
      const now = palierOf(opinion(c, p.id)).name;
      const before = this.lastPalier.get(c.id);
      this.lastPalier.set(c.id, now);
      if (!before || before === now || c.offmap || Math.hypot(c.pos.x - p.pos.x, c.pos.y - p.pos.y) > 12) continue;
      const up = PALIERS.findIndex((x) => x.name === now) < PALIERS.findIndex((x) => x.name === before);
      const x = c.pos.x * TILE, y = c.pos.y * TILE - 50;
      const t = this.add.text(x, y, `${c.name} : ${before} → ${now}`, {
        fontFamily: 'monospace', fontSize: '15px', color: up ? '#7dff8a' : '#ff7a6a', stroke: '#000000', strokeThickness: 4,
      }).setOrigin(0.5, 1).setDepth(9900);
      this.tweens.add({ targets: t, y: y - 24, alpha: 0, duration: 2600, delay: 600, ease: 'Sine.easeOut', onComplete: () => t.destroy() });
    }
  }

  /** Les floats : ce que le joueur a gagné ou perdu, au-dessus de sa tête. */
  private floatChanges(): void {
    const p = this.world.player;
    if (this.lastGold === undefined) { this.lastGold = p.gold; this.lastHp = p.hp; return; }
    const dg = p.gold - this.lastGold, dh = p.hp - (this.lastHp ?? p.hp);
    this.lastGold = p.gold; this.lastHp = p.hp;
    const lines: { text: string; color: string }[] = [];
    if (dg) lines.push({ text: `${dg > 0 ? '+' : '−'}${Math.abs(dg)} or`, color: dg > 0 ? '#ffd84a' : '#ff9a4a' });
    if (dh) lines.push({ text: `${dh > 0 ? '+' : '−'}${Math.abs(dh)} PV`, color: dh > 0 ? '#7dff8a' : '#ff5a5a' });
    lines.forEach((l, i) => {
      const x = p.pos.x * TILE, y = p.pos.y * TILE - 34 - i * 16;
      const t = this.add.text(x, y, l.text, { fontFamily: 'monospace', fontSize: '15px', color: l.color, stroke: '#000000', strokeThickness: 4 })
        .setOrigin(0.5, 1).setDepth(9900);
      this.tweens.add({ targets: t, y: y - 30, alpha: 0, duration: 1800, delay: 200, ease: 'Sine.easeOut', onComplete: () => t.destroy() });
    });
  }

  /** Introduction d'une nouvelle partie. */
  private showIntro(): void {
    this.introShown = true;
    this.ui.openMenu({
      title: [
        'Grand Theft Poule — les Plaines',
        '',
        'Tu débarques sur la plage, sans un sou et sans nom.',
        'Au nord, un château de bois, un vieux roi, sa fille, des nobles. Autour, des paysans, des artisans, une garde.',
        '',
        'Fais-toi une place : riche, aimé, craint… ou roi. Personne ne te dira quoi faire.',
        '',
        'Parle aux gens (F) et demande-leur « Qu\'est-ce qui se passe en ce moment ? ».',
        'Les gens se méfient d\'un inconnu : aide-les, fais-leur des cadeaux. Plus ils t\'apprécient, plus ils t\'en disent.',
        '',
        'Ton carnet (Tab) retient ce que tu sais : les gens, ce qu\'on t\'a dit, et les secrets du village',
        'que tu n\'as pas encore découverts (grisés, avec qui interroger).',
        '',
        'Flèches ou ZQSD marcher · E prendre · R glisser dans une poche · Espace frapper · F parler',
        'C changer d\'objet · U boire/manger · N attendre ou dormir · T (maintenir) accélérer · B revenir 1 h en arrière · Tab carnet',
      ].join('\n'),
      closable: false,
      wide: true,
      options: [{ label: 'Commencer', action: () => {} }],
    });
  }

  /** Écran de victoire : le joueur est roi. */
  private showVictory(): void {
    this.victoryShown = true;
    const w = this.world;
    const v = w.victory!;
    const minutes = Math.round((v.t - w.startT) / 60);
    const days = Math.max(1, Math.round((v.t - w.startT) / 600 * 10) / 10);
    this.ui.openMenu({
      title: [
        '*** Tu es roi des Plaines ! ***',
        '',
        `Comment : ${v.how}.`,
        `En ${days} jour${days > 1 ? 's' : ''} de jeu (environ ${minutes} minute${minutes > 1 ? 's' : ''} au rythme normal).`,
        `Mensonges racontés : ${w.playerLies}.`,
      ].join('\n'),
      closable: false,
      options: [
        { label: 'Continuer à régner (le monde continue)', action: () => {} },
        { label: 'Recommencer une partie', action: () => window.location.assign(window.location.pathname) },
      ],
    });
  }

  /** Le royaume a sombré : fin de partie (on peut continuer pour tester, mais la partie est perdue). */
  private showGameOver(): void {
    this.gameOverShown = true;
    const g = this.world.gameOver!;
    const e = ENDING_TEXT[g.id];
    this.ui.openMenu({
      title: [`*** Fin de partie : ${e.title} ***`, '', e.text, '', 'Le royaume a sombré : la partie est perdue.'].join('\n'),
      closable: false,
      wide: true,
      options: [
        { label: 'Recommencer une partie', action: () => window.location.assign(window.location.pathname) },
        { label: 'Continuer quand même (pour tester)', action: () => {} },
      ],
    });
  }

  /** Le joueur est conduit au cachot : fondu au noir, la nuit passe, réveil dans la cellule, puis libération. */
  private playJail(): void {
    this.jailShown = true;
    this.cutscene = true;
    const cam = this.cameras.main;
    cam.fadeOut(1000, 0, 0, 0);
    cam.once('camerafadeoutcomplete', () => {
      this.cutsceneText = 'Une longue nuit au cachot…';
      this.time.delayedCall(1800, () => {
        const release = this.world.player.jailedUntil;
        // On se réveille quelques instants avant l'ouverture de la porte.
        if (release !== undefined) this.world.skipTo(release - 5);
        this.syncViews();
        this.cutsceneText = '';
        this.world.say('Tu te réveilles sur la paille du cachot.');
        cam.fadeIn(1200, 0, 0, 0);
        cam.once('camerafadeincomplete', () => { this.cutscene = false; });
      });
    });
  }

  private report(r: ActionResult): void {
    if (r.message) this.world.say(r.message);
  }

  // ─── Parler : menu en arborescence ─────────────────────────────────────────

  private talk(): void {
    const p = this.world.player;
    const npc = characterInFront(this.world, p, TALK_REACH);
    if (!npc || !npc.alive) return this.world.say('Il n\'y a personne à qui parler.');
    const can = canTalk(this.world, npc);
    if (!can.ok) return this.world.say(`${npc.name} : « ${can.text} »`);
    noteMet(this.world, npc);
    this.talkRoot(npc);
  }

  private who(c: Character): string {
    const ch = chargesOf(this.world.charges, c.id)[0];
    return `${c.name} (${ch ? CHARGE_LABEL[ch] : CLASS_LABEL[c.cls].toLowerCase()})`;
  }

  private talkRoot(npc: Character): void {
    this.ui.openMenu({
      title: `${this.who(npc)} — ${palierOf(opinion(npc, this.world.player.id)).name}`,
      options: [
        ...(shopOf(this.world, npc) || BUYERS.has(npc.id)
          ? [{ label: 'Boutique…', action: () => this.shop(npc), disabled: isWorking(npc) ? undefined : 'ne tient pas boutique en ce moment' }] : []),
        { label: 'Demander…', action: () => this.talkAsk(npc) },
        { label: 'Dire…', action: () => this.talkSay(npc) },
        { label: 'Proposer…', action: () => this.talkOffer(npc) },
        { label: 'Au revoir', action: () => {} },
      ],
    });
  }

  /** Affiche la réponse du PNJ, puis revient au menu principal de la conversation. */
  private answer(npc: Character, r: Reply | ActionResult): void {
    const text = 'text' in r ? `« ${r.text} »` : r.message;
    if ('text' in r) noteText(this.world, npc, r.text); // (le carnet retient les secrets entendus)
    this.ui.openMenu({
      title: `${npc.name} : ${text}`,
      options: [
        { label: 'Continuer', action: () => (canTalk(this.world, npc).ok ? this.talkRoot(npc) : undefined) },
        { label: 'Au revoir', action: () => {} },
      ],
    });
  }

  /** Le panneau : « Qu'est-ce qui se passe en ce moment ? » (ce qu'on dit, ce qu'il pense des gens, ce qui lui trotte). */
  private showPanel(npc: Character, paid = false): void {
    const pn = panelFor(this.world, npc, paid);
    notePanel(this.world, npc, pn); // (le carnet retient ce qu'on t'a dit)
    const lines: string[] = [`${this.who(npc)} — « Qu'est-ce qui se passe en ce moment ? »`, ''];
    if (pn.facts.length) {
      lines.push('Ce qu\'on dit');
      for (const f of pn.facts) lines.push(`  · ${f.text}${f.note ? `  (${f.note})` : ''}`);
      lines.push('');
    }
    if (pn.people.length) {
      lines.push('Ce que je pense des gens');
      for (const f of pn.people) lines.push(`  · ${f.text}${f.note ? ` — ${f.note}` : ''}`);
      lines.push('');
    }
    if (pn.thought) lines.push('Ce qui me trotte dans la tête', `  « ${pn.thought} »`, '');
    if (pn.reserved) lines.push(`« ${pn.reserved} »`);
    const w = this.world;
    // Il garde des choses pour lui ? On peut le payer pour qu'il dise tout (de l'or, du pain, une bière, une poule).
    const pay: MenuOption[] = pn.reserved ? [{
      label: 'Le payer pour qu\'il en dise plus…',
      action: () => this.ui.openMenu({
        title: `Payer ${npc.name} pour qu'${isFem(npc.id) ? 'elle' : 'il'} te dise tout :`,
        options: [
          ...(['or', 'pain', 'biere', 'poule'] as InfoPrice[]).map((k): MenuOption => ({
            label: k === 'or' ? `${TUNING.prixInfo} pièces d'or` : k === 'pain' ? 'du pain' : k === 'biere' ? 'une chope de bière' : 'une poule',
            disabled: infoPriceBlocked(w, k),
            action: () => {
              const r = payForInfo(w, npc, k);
              if (r.ok) this.showPanel(npc, true);
              else this.answer(npc, r);
            },
          })),
          { label: '← Retour', action: () => this.showPanel(npc) },
        ],
      }),
    }] : [];
    this.ui.openMenu({
      title: lines.join('\n').trimEnd(),
      wide: true,
      options: [
        ...pay,
        { label: 'Continuer', action: () => (canTalk(this.world, npc).ok ? this.talkRoot(npc) : undefined) },
        { label: 'Au revoir', action: () => {} },
      ],
    });
  }

  /** Choisir une personne : d'abord une catégorie (autour de toi, château, garde, village), puis la personne. */
  private choosePerson(title: string, npc: Character, cb: (id: string) => void,
    opts: { includeMe?: boolean; includeDead?: boolean; blocked?: (id: string) => string | undefined; only?: string[] } = {}): void {
    const w = this.world;
    const p = w.player;
    const people = w.npcs.filter((c) => (c.alive || opts.includeDead) && c !== npc && !c.id.startsWith('ancien-') && !c.buried &&
      (!opts.only || opts.only.includes(c.id)))
      .sort((a, b) => a.name.localeCompare(b.name));
    const near = people.filter((c) => !c.offmap && Math.hypot(c.pos.x - p.pos.x, c.pos.y - p.pos.y) < 10);
    const castle = people.filter((c) => c.cls === 'courtisan' || w.charges.roi === c.id);
    const guard = people.filter((c) => c.cls === 'garde');
    const village = people.filter((c) => !castle.includes(c) && !guard.includes(c));
    const pick = (label: string, list: Character[]) => ({
      label: `${label} (${list.length})`,
      action: () => this.ui.openMenu({
        title,
        options: [
          ...list.map((c) => ({ label: this.who(c) + (c.alive ? '' : ' — mort'), action: () => cb(c.id), disabled: opts.blocked?.(c.id) })),
          { label: '← Retour', action: () => this.choosePerson(title, npc, cb, opts) },
        ],
      }),
    });
    const options: MenuOption[] = [];
    if (opts.includeMe) options.push({ label: 'Toi-même (l\'étranger)', action: () => cb(p.id) });
    // Une courte liste (les gens mis en cause) : directement, sans catégories.
    if (opts.only) {
      for (const c of people) options.push({ label: this.who(c) + (c.alive ? '' : ' — mort'), action: () => cb(c.id), disabled: opts.blocked?.(c.id) });
      if (!people.length) options.push({ label: 'Personne d\'autre', action: () => {}, disabled: 'tu n\'as accusé personne, et la garde ne recherche personne' });
      options.push({ label: '← Retour', action: () => this.talkRoot(npc) });
      return this.ui.openMenu({ title, options });
    }
    if (near.length) options.push(pick('Les gens autour de toi', near));
    if (castle.length) options.push(pick('Le château (le roi, les nobles)', castle));
    if (guard.length) options.push(pick('La garde', guard));
    if (village.length) options.push(pick('Le village (artisans, paysans, marchand)', village));
    options.push({ label: '← Retour', action: () => this.talkRoot(npc) });
    this.ui.openMenu({ title, options });
  }

  private talkAsk(npc: Character): void {
    const w = this.world;
    const options: MenuOption[] = [
      { label: '« Qu\'est-ce qui se passe en ce moment ? »', action: () => this.showPanel(npc) },
      { label: '« Que penses-tu de… ? »', action: () => this.choosePerson('Que penses-tu de… ?', npc, (id) => this.answer(npc, askOpinion(w, npc, id)), { includeMe: true }) },
      { label: '« Quel est ton rôle ? »', action: () => this.answer(npc, explainRole(w, npc)) },
    ];
    options.push({ label: '« Quelle est la justice ici ? »', action: () => this.answer(npc, explainJustice(w, npc)) });
    if (w.charges.capitaine === npc.id || w.charges.roi === npc.id) {
      options.push({ label: '« Comment fonctionne un procès ? »', action: () => this.answer(npc, explainTrial(w, npc)) });
    }
    if (npc.cls === 'garde' || w.charges.roi === npc.id) {
      options.push({ label: '« Qui la garde recherche-t-elle ? »', action: () => this.answer(npc, askJustice(w, npc)) });
      // Seulement les gens mis en cause : ceux que tu as accusés (une rumeur fausse), ceux que la garde recherche
      // ou qui attendent leur procès… et toi.
      const implicated = [...new Set([
        ...w.events.filter((e) => e.lie).map((e) => e.actor),
        ...Object.keys(w.wanted), ...Object.keys(w.trials),
      ])].filter((id) => id !== w.player.id);
      options.push({ label: '« Que va-t-il arriver à… ? »', action: () => this.choosePerson('Que va-t-il arriver à… ?', npc, (id) => this.answer(npc, askFate(w, npc, id)), { includeMe: true, only: implicated }) });
    }
    // (Où en es-tu vers le trône ? C'est dans le panneau : « Qu'est-ce qui se passe en ce moment ? ».)
    if (w.charges.capitaine === npc.id && w.charges.roi !== w.player.id) {
      options.push({ label: '« Mène une insurrection pour me mettre sur le trône. »', action: () => this.answer(npc, askCoup(w, npc)) });
    }
    if (realRank(npc, w.charges) === 'paysan') {
      if (w.charges.roi !== w.player.id) options.push({ label: '« Soulève-toi avec moi contre le roi ! »', action: () => this.answer(npc, askUprising(w, npc)) });
    }
    // Actions dédiées à ta charge.
    if (w.charges.collecteur === w.player.id && taxpayers(w).includes(npc)) {
      options.push({ label: '« L\'impôt du roi, s\'il te plaît. »', action: () => this.answer(npc, collectTax(w, npc)) });
    }
    options.push({ label: '← Retour', action: () => this.talkRoot(npc) });
    this.ui.openMenu({ title: `Demander à ${npc.name}…`, options });
  }

  private talkSay(npc: Character): void {
    const w = this.world;
    this.ui.openMenu({
      title: `Dire à ${npc.name}…`,
      options: [
        // Répéter sa dernière rumeur, en un clic.
        ...(w.lastRumor ? [{
          label: `Répéter : « ${rumorStatus(w)?.text ?? ''} »`,
          disabled: repeatBlocked(w, npc),
          action: () => this.answer(npc, tellFact(w, npc, w.lastRumor!.culprit, w.lastRumor!.crime, w.lastRumor!.victim, w.lastRumor!.item)),
        }] : []),
        { label: 'Du bien de…', action: () => this.choosePerson('Dire du bien de…', npc, (id) => this.answer(npc, speakOf(w, npc, id, true)), { blocked: (id) => speakBlocked(w, npc, id, true) }) },
        { label: 'Du mal de…', action: () => this.choosePerson('Dire du mal de…', npc, (id) => this.answer(npc, speakOf(w, npc, id, false)), { blocked: (id) => speakBlocked(w, npc, id, false) }) },
        { label: npc.cls === 'garde' || w.charges.roi === npc.id ? 'Accuser quelqu\'un d\'un crime… (vrai ou faux)' : 'Raconter qui a commis un crime… (vrai ou faux)', action: () => this.composeFact(npc),
          disabled: knownCrimes(w).length ? undefined : 'tu n\'as entendu parler d\'aucun crime' },
        ...(npc.cls === 'garde' || w.charges.roi === npc.id
          ? [{ label: 'Dénoncer quelqu\'un (« Fouillez-le ! »)…', action: () => this.choosePerson('Qui faut-il fouiller ?', npc, (id) => this.answer(npc, denounce(w, npc, w.byId(id)!, w.player))) }]
          : []),
        { label: '← Retour', action: () => this.talkRoot(npc) },
      ],
    });
  }

  /** Composer un fait en trois choix : [qui] → [a fait quoi] → [à qui]. */
  /**
   * Accuser quelqu'un d'un crime : on choisit d'abord un crime dont on a entendu parler (ou qu'on a commis),
   * puis le coupable (le vrai… ou un autre). On n'invente plus de crime.
   */
  private composeFact(npc: Character): void {
    const w = this.world;
    const crimes = knownCrimes(w);
    this.ui.openMenu({
      title: 'Quel crime ?',
      options: [
        ...crimes.map((c): MenuOption => ({
          label: c.label,
          action: () => this.choosePerson(`${c.label} : qui l'a fait ?`, npc, (culprit) =>
            this.answer(npc, npc.cls === 'garde' || w.charges.roi === npc.id
              ? accuse(w, npc, culprit, c.crime, c.victim, c.item) // aux autorités : on accuse, et on voit le dossier
              : tellFact(w, npc, culprit, c.crime, c.victim, c.item)), { includeMe: true }),
        })),
        { label: '← Retour', action: () => this.talkRoot(npc) },
      ],
    });
  }


  /** La boutique d'un marchand : acheter (et vendre, chez le receleur). */
  private shop(npc: Character): void {
    const w = this.world;
    const p = w.player;
    if (!isWorking(npc)) return this.answer(npc, { ok: false, text: 'Je ne vends rien pour l\'instant. Reviens quand je tiens boutique.' });
    const options: MenuOption[] = [];
    for (const kind of shopOf(w, npc) ?? []) {
      options.push({ label: `Acheter : ${ITEM_INFO[kind].label} (${ITEM_INFO[kind].value} or)`, action: () => this.answer(npc, buy(w, p, npc, kind)),
        disabled: p.gold < ITEM_INFO[kind].value ? `il te faut ${ITEM_INFO[kind].value} or` : undefined });
    }
    if (BUYERS.has(npc.id)) {
      for (const id of p.inventory) {
        const item = w.items.get(id)!;
        options.push({
          label: `Vendre : ${itemLabel(item)} (${Math.max(1, Math.floor(ITEM_INFO[item.kind].value / 2))} or)`,
          action: () => this.answer(npc, sell(w, p, npc, id)),
        });
      }
    }
    options.push({ label: '← Retour', action: () => this.talkRoot(npc) });
    this.ui.openMenu({ title: `Boutique de ${npc.name} (tu as ${p.gold} or)`, options });
  }

  private talkOffer(npc: Character): void {
    const w = this.world;
    const p = w.player;
    const options: MenuOption[] = [];
    const gift = giftBlocked(w, npc);
    for (const amount of [5, 20]) {
      options.push({ label: `De l'or (${amount} pièces)`, action: () => this.answer(npc, offerGold(w, npc, amount)),
        disabled: gift ?? (p.gold < amount ? 'pas assez d\'or' : undefined) });
    }
    {
      options.push({
        disabled: gift ?? (p.inventory.length === 0 ? 'tu n\'as rien sur toi' : undefined),
        label: 'Un objet…',
        action: () => this.ui.openMenu({
          title: `Offrir à ${npc.name}…`,
          options: [
            ...p.inventory.map((id) => ({ label: itemLabel(w.items.get(id)!), action: () => this.answer(npc, offerItem(w, npc, id)) })),
            { label: '← Retour', action: () => this.talkRoot(npc) },
          ],
        }),
      });
    }
    if (isWorker(npc)) {
      options.push({
        label: 'Ton aide (travailler avec lui)…',
        disabled: workBlocked(w, npc),
        action: () => this.ui.openMenu({
          title: `Travailler avec ${npc.name} combien de temps ?`,
          options: [
            // Le plus d'heures possible en premier.
            ...Array.from({ length: hoursLeft(w, npc) }, (_, i) => hoursLeft(w, npc) - i).map((h) => ({
              label: `${h} heure${h > 1 ? 's' : ''}`,
              action: () => this.helpWork(npc, h),
            })),
            { label: '← Retour', action: () => this.talkRoot(npc) },
          ],
        }),
      });
    }
    // La tournée : tous ceux qui sont à la taverne t'apprécient un peu plus (une fois par jour).
    if (w.charges.tavernier === npc.id && isWorking(npc)) {
      options.push({ label: `Payer une tournée à tous ceux qui sont là (${TUNING.tournee} or)`, action: () => this.answer(npc, payRound(w, npc)),
        disabled: roundBlocked(w, npc) });
    }
    // Le parrainage : un noble te présente à la cour pour la succession du roi.
    if (npc.cls === 'courtisan' && w.charges.roi !== npc.id && !w.sponsor) {
      options.push({ label: `Être présenté à la cour pour la succession du roi (${TUNING.parrainage} or)`, action: () => this.answer(npc, askSponsor(w, npc)),
        disabled: p.gold < TUNING.parrainage ? `il te faut ${TUNING.parrainage} or` : undefined });
    }
    if (w.charges.collecteur === p.id && w.charges.roi === npc.id && w.taxCollectedByPlayer > 0) {
      options.push({ label: 'Remettre l\'impôt collecté', action: () => this.answer(npc, handTaxToKing(w)) });
    }
    options.push({ label: '← Retour', action: () => this.talkRoot(npc) });
    this.ui.openMenu({ title: `Proposer à ${npc.name}…`, options });
  }

  /** Quelques heures de travail : fondu, le temps passe, puis la réponse. */
  private helpWork(npc: Character, hours: number): void {
    const r = work(this.world, npc, hours);
    if (!r.ok) return this.answer(npc, r);
    const txt = hours > 1 ? `${hours} heures` : 'une heure';
    // Après le fondu : on laisse voir les cœurs et l'or gagné, puis la réponse.
    this.fade(`Tu travailles ${txt} aux côtés de ${npc.name}…`, () => this.world.skipTo(this.world.clock.t + 25 * hours),
      () => { this.cutscene = true; this.time.delayedCall(1500, () => { this.cutscene = false; this.answer(npc, r); }); });
  }

  /** Fondu au noir avec un texte, pendant lequel on exécute `during`, puis retour à l'image. */
  private fade(text: string, during: () => void, after?: () => void): void {
    this.cutscene = true;
    this.fading = true;
    const cam = this.cameras.main;
    cam.fadeOut(600, 0, 0, 0);
    cam.once('camerafadeoutcomplete', () => {
      this.cutsceneText = text;
      this.time.delayedCall(1200, () => {
        during();
        this.syncViews();
        this.cutsceneText = '';
        cam.fadeIn(600, 0, 0, 0);
        cam.once('camerafadeincomplete', () => {
          this.cutscene = false;
          this.fading = false;
          after?.();
        });
      });
    });
  }

  /** Un PNJ te demande quelque chose : oui ou non. */
  private openPromptMenu(): void {
    const prompt = this.world.playerPrompt!;
    const from = this.world.byId(prompt.fromId);
    const wanted = this.world.wanted[this.world.player.id];
    const text = prompt.what === 'charge' && prompt.detail
      ? `Le roi te propose la charge de ${CHARGE_LABEL[prompt.detail as ChargeId]}.`
      : REQUEST_TEXT[prompt.what].ask;
    const extra = prompt.what === 'rendre' && wanted
      ? wanted.trial
        ? `\n\nPersonne ne t'a vu : tu seras jugé demain matin.\nSi le juge te condamne : ${SENTENCE_LABEL[wanted.sentence]}.\nTes proches pourront témoigner pour toi.\nRefuser, c'est le combat.`
        : `\n\nTu risques ${SENTENCE_LABEL[wanted.sentence]}.\nRefuser, c'est le combat.`
      : '';
    this.ui.openMenu({
      title: `${from?.name ?? '?'} : « ${text} »${extra}`,
      closable: false,
      options: [
        { label: 'Oui', action: () => { prompt.answer = true; } },
        { label: 'Non', action: () => { prompt.answer = false; } },
      ],
    });
  }

  private openDeathMenu(): void {
    const w = this.world;
    this.ui.openMenu({
      title: 'Tu es mort.',
      closable: false,
      options: [
        { label: 'Recommencer cette journée (depuis l\'aube)', action: () => { w.restore(w.dawnSave!); this.followPlayer(); } },
        { label: 'Revenir comme un nouvel étranger, dans ce monde', action: () => { w.respawnAsNewcomer(); this.syncViews(); this.followPlayer(); } },
      ],
    });
  }

  // ─── Affichage ──────────────────────────────────────────────────────────────

  private textureFor(c: Character): string {
    const insignes = chargesOf(this.world.charges, c.id).map((ch) => CHARGE_INSIGNE[ch]);
    const ap = c.isPlayer || c.id.startsWith('ancien-joueur')
      ? { skin: 0xf1c9a0, hair: 0x4a2f18, long: false, beard: false }
      : appearanceOf(c.id, c.attrs.maison);
    // La vue selon le regard : de face, de profil, ou de dos (le visage ne se voit que de face ou de profil).
    const f = c.facing;
    const view: View = Math.abs(f.x) > Math.abs(f.y) ? 'profil' : f.y < 0 ? 'dos' : 'face';
    return characterTexture(this, c.cls, insignes, ap, view);
  }

  private makeView(c: Character): CharView {
    const sprite = this.add.image(0, 0, this.textureFor(c)).setOrigin(0.5, 0.92);
    const facing = this.add.image(0, 0, 'regard').setOrigin(0.5, 0.5).setAlpha(0.8);
    const label = this.add.text(0, 0, c.name, {
      fontFamily: 'monospace', fontSize: '16px', color: '#ffffff', stroke: '#000000', strokeThickness: 3,
    }).setOrigin(0.5, 1).setScale(0.5).setResolution(2);
    const bubble = this.add.text(0, 0, '', {
      fontFamily: 'monospace', fontSize: '18px', color: '#1a1a1a', backgroundColor: '#fffbe8', padding: { x: 6, y: 3 },
    }).setOrigin(0.5, 1).setScale(0.5).setResolution(2).setVisible(false);
    const iconBg = this.add.image(0, 0, 'ic_bg').setOrigin(0.5, 1).setVisible(false);
    const icon = this.add.image(0, 0, 'ic_alerte').setOrigin(0.5, 0.5).setVisible(false);
    const held = this.add.image(0, 0, 'obj_epee').setOrigin(0.5, 0.8).setScale(0.7).setVisible(false);
    const blood = this.add.ellipse(0, 0, 30, 12, 0x8a1010, 0.75).setVisible(false);
    return { sprite, facing, label, bubble, iconBg, icon, held, blood, cls: this.textureFor(c) };
  }

  private syncViews(): void {
    const w = this.world;
    const p = w.player;
    const bubbles: Bubble[] = [];
    for (const c of w.characters) {
      let v = this.views.get(c.id);
      if (!v) {
        v = this.makeView(c);
        this.views.set(c.id, v);
      }
      // Le sprite change quand le métier ou les charges changent (nouveau roi, nouveau capitaine…).
      const tex = this.textureFor(c);
      if (v.cls !== tex) {
        v.sprite.setTexture(tex);
        v.cls = tex;
      }
      const visible = !c.offmap;
      v.sprite.setVisible(visible);
      v.facing.setVisible(visible && c.alive);
      if (!visible) {
        v.label.setVisible(false);
        v.bubble.setVisible(false);
        v.iconBg.setVisible(false);
        v.icon.setVisible(false);
        v.held.setVisible(false);
        v.blood.setVisible(false);
        continue;
      }
      const x = c.pos.x * TILE, y = c.pos.y * TILE;
      const depth = 10 + y;
      v.sprite.setPosition(Math.round(x), Math.round(y + 12)).setDepth(depth).setFlipX(c.facing.x < 0 && Math.abs(c.facing.x) > Math.abs(c.facing.y));
      const ko = isKO(c, w.clock.t);
      // L'objet en main, tenu à droite.
      const heldId = c.held >= 0 ? c.inventory[c.held] : undefined;
      const heldItem = heldId ? w.items.get(heldId) : undefined;
      v.held.setVisible(!!heldItem && c.alive && !ko);
      if (heldItem) {
        if (v.held.texture.key !== `obj_${heldItem.kind}`) v.held.setTexture(`obj_${heldItem.kind}`);
        const side = c.facing.x < 0 ? -1 : 1;
        v.held.setPosition(x + side * 10, y + 10).setFlipX(side < 0).setDepth(depth + (c.facing.y < 0 ? -0.2 : 0.2));
      }
      if (ko) {
        v.sprite.setAngle(90).clearTint().setDepth(6 + y / 1000);
        v.facing.setVisible(false);
      } else if (c.alive && isAsleep(c)) {
        // Endormi : couché, sans flèche de regard.
        v.sprite.setAngle(90).clearTint().setDepth(6 + y / 1000);
        v.facing.setVisible(false);
      } else if (c.alive) {
        v.sprite.setAngle(0).clearTint();
        v.facing.setPosition(x + c.facing.x * 13, y + 12 + c.facing.y * 7).setRotation(Math.atan2(c.facing.y, c.facing.x)).setDepth(depth - 0.5);
      } else if (w.map.tile(Math.floor(c.pos.x), Math.floor(c.pos.y)) === 'eau') {
        // Un corps dans la rivière : à peine visible sous l'eau (personne ne le découvrira).
        v.sprite.setAngle(90).setTint(0x5070a0).setAlpha(0.3).setDepth(5 + y / 1000);
      } else {
        v.sprite.setAngle(90).setTint(0x6a6a6a).setAlpha(1).setDepth(5 + y / 1000);
      }
      const inWater = w.map.tile(Math.floor(c.pos.x), Math.floor(c.pos.y)) === 'eau';
      v.blood.setVisible(!c.alive && !inWater).setPosition(x, y + 10).setDepth(4.9 + y / 1000);

      // On ne voit le nom que des gens proches (ou tout le monde en mode debug).
      const dist = Math.hypot(c.pos.x - p.pos.x, c.pos.y - p.pos.y);
      const near = dist < 4;
      const asleep = c.alive && !ko && isAsleep(c);
      // Les marchands qui tiennent boutique s'affichent de loin (« · boutique »).
      const shopLabel = c.alive && (shopOf(w, c) || BUYERS.has(c.id)) && isWorking(c) ? ' · boutique' : '';
      // Les prénoms sont toujours affichés (à l'écran).
      const showLabel = c.isPlayer || dist < 16 || this.debug;
      v.label.setVisible(showLabel);
      if (showLabel) {
        const drowned = !c.alive && w.map.tile(Math.floor(c.pos.x), Math.floor(c.pos.y)) === 'eau';
        const text = drowned ? `${c.name} (sous l'eau)` : !c.alive ? `${c.name} (mort)` : ko ? `${c.name} (assommé)` : asleep ? (near || this.debug ? `${c.name} (dort) z z` : 'z z') : this.debug && !c.isPlayer ? `${c.name} · ${c.brain.activityLabel}` : c.name + shopLabel;
        if (v.label.text !== text) v.label.setText(text);
        // Un assommé en jaune (il se relèvera), un mort en rouge : on ne les confond pas.
        v.label.setColor(!c.alive ? '#ff7a6a' : ko ? '#ffe066' : '#ffffff');
        v.label.setPosition(x, y - 22).setDepth(9000 + y);
      }

      // Bulles : on n'entend que ce qui est proche. Phrase de près, icône à moyenne distance, rien de loin.
      const say = c.alive ? c.brain.say : undefined;
      // (une longue phrase reste affichée assez longtemps pour être lue)
      const speaking = !!say && w.clock.t >= say.from && w.clock.t <= Math.max(say.until, say.from + 1.5 + say.text.length / 14);
      const d = Math.hypot(c.pos.x - p.pos.x, c.pos.y - p.pos.y);
      const mode = !speaking || c.isPlayer ? 'none' : d <= BUBBLE_TEXT_RANGE ? 'text' : d <= BUBBLE_ICON_RANGE ? 'icon' : 'none';
      v.bubble.setVisible(mode === 'text');
      v.iconBg.setVisible(mode === 'icon');
      v.icon.setVisible(mode === 'icon');
      if (mode !== 'none') bubbles.push({ v, x, top: y - (showLabel ? 31 : 22), mode, say: say! });
    }
    this.layoutBubbles(bubbles);

    // Objets au sol.
    const seen = new Set<string>();
    for (const item of w.items.values()) {
      if (!item.pos) continue;
      seen.add(item.id);
      let img = this.itemViews.get(item.id);
      if (!img) {
        // Le trésor de la couronne a son propre aspect.
        const key = item.kind === 'coffre' && item.owner === COURONNE ? 'obj_tresor' : `obj_${item.kind}`;
        img = this.add.image(0, 0, key).setOrigin(0.5, 0.5).setScale(key === 'obj_tresor' ? 1.3 : 1);
        this.itemViews.set(item.id, img);
      }
      img.setPosition(item.pos.x * TILE, item.pos.y * TILE).setDepth(4 + item.pos.y / 100);
    }
    for (const [id, img] of this.itemViews) {
      if (!seen.has(id)) {
        img.destroy();
        this.itemViews.delete(id);
      }
    }
  }

  /** Place les bulles en évitant qu'elles se chevauchent : celle qui gêne remonte. */
  private layoutBubbles(bubbles: Bubble[]): void {
    const placed: { x0: number; x1: number; y0: number; y1: number }[] = [];
    bubbles.sort((a, b) => b.top - a.top);
    for (const b of bubbles) {
      let w: number, h: number;
      if (b.mode === 'text') {
        const short = shortBubble(b.say.text);
        if (b.v.bubble.text !== short) b.v.bubble.setText(short);
        w = b.v.bubble.displayWidth;
        h = b.v.bubble.displayHeight;
      } else {
        b.v.icon.setTexture(`ic_${b.say.icon ?? 'alerte'}`);
        w = 16;
        h = 16;
      }
      let top = b.top;
      for (let guard = 0; guard < 8; guard++) {
        const r = { x0: b.x - w / 2, x1: b.x + w / 2, y0: top - h, y1: top };
        const hit = placed.find((o) => r.x0 < o.x1 && r.x1 > o.x0 && r.y0 < o.y1 && r.y1 > o.y0);
        if (!hit) break;
        top = hit.y0 - 1;
      }
      placed.push({ x0: b.x - w / 2, x1: b.x + w / 2, y0: top - h, y1: top });
      const depth = 9500 + b.top;
      if (b.mode === 'text') b.v.bubble.setPosition(b.x, top).setDepth(depth);
      else {
        b.v.iconBg.setPosition(b.x, top).setDepth(depth);
        b.v.icon.setPosition(b.x, top - 8).setDepth(depth + 0.1);
      }
    }
  }
}

/** Une bulle reste courte : au-delà de quelques mots, on coupe proprement (le détail est dans le panneau). */

