// Interface par-dessus le monde : voile de nuit, heure, état du joueur, messages, menus.

import Phaser from 'phaser';
import { CLASS_LABEL } from '../sim/character';
import { chargesOf } from '../sim/charges';
import { ITEM_INFO, itemLabel } from '../sim/items';
import { daylight, PHASE_LABEL } from '../sim/time';
import { rumorStatus } from '../sim/talk';
import { TUNING } from '../data/tuning';
import { polish } from '../sim/facts';
import type { WorldScene } from './WorldScene';

export interface MenuOption {
  label: string;
  action: () => void;
  /** Indisponible : l'option est grisée, avec cette raison (« il te faut 30 or »), et ne fait rien. */
  disabled?: string;
}

export interface Menu {
  title: string;
  options: MenuOption[];
  /** Peut-on fermer le menu avec Échap ? */
  closable?: boolean;
  /** Une fenêtre large (le panneau de discussion), en plus petit. */
  wide?: boolean;
  /** Un texte sous le titre, ligne par ligne (une ligne grisée = pas encore débloquée). */
  lines?: { text: string; gray?: boolean }[];
  /** Tab referme ce menu (le carnet). */
  tabCloses?: boolean;
  /** L'option où placer le curseur à l'ouverture. */
  start?: number;
}

/** Le gris des options indisponibles et des lignes à débloquer. */
const GRAY = '#8a8478';
/** Durée d'affichage d'un message (ms, temps réel). */
const MESSAGE_MS = 10000;

export class UIScene extends Phaser.Scene {
  menu?: Menu;
  /** Moment où le dernier menu s'est fermé (pour ne pas déclencher une action avec la même touche). */
  closedAt = 0;
  private menuIndex = 0;
  /** Quand chaque message est apparu à l'écran (temps réel). */
  private msgSeen = new Map<{ text: string; t: number }, number>();
  private night!: Phaser.GameObjects.Rectangle;
  private hud!: Phaser.GameObjects.Text;
  private status!: Phaser.GameObjects.Text;
  private message!: Phaser.GameObjects.Text;
  private help!: Phaser.GameObjects.Text;
  private debugText!: Phaser.GameObjects.Text;
  /** Le menu : un fond, et une ligne de texte par élément (pour pouvoir griser une option). */
  private menuBox!: Phaser.GameObjects.Rectangle;
  private menuLines: Phaser.GameObjects.Text[] = [];
  private cutsceneText!: Phaser.GameObjects.Text;

  constructor() {
    super('ui');
  }

  create(): void {
    this.night = this.add.rectangle(0, 0, this.scale.width, this.scale.height, 0x0b1030, 1).setOrigin(0, 0);
    this.hud = this.add.text(12, 10, '', textStyle(16));
    this.status = this.add.text(12, 32, '', textStyle(14));
    this.message = this.add.text(0, 0, '', { ...textStyle(16), align: 'center' }).setOrigin(0.5, 1);
    this.help = this.add.text(0, 0, 'E prendre · R glisser dans une poche · Espace attaquer · F parler · C objet en main · U boire/manger · N attendre · T accélérer · B retour 1 h · V vue · Tab carnet',
      textStyle(12)).setOrigin(1, 1).setAlpha(0.8);
    this.debugText = this.add.text(12, 58, '', { ...textStyle(12), backgroundColor: '#000000aa', padding: { x: 6, y: 4 } });
    this.menuBox = this.add.rectangle(0, 0, 10, 10, 0x1d1a16, 0.93).setOrigin(0, 0).setVisible(false);
    this.cutsceneText = this.add.text(0, 0, '', { ...textStyle(22), align: 'center' }).setOrigin(0.5, 0.5);
    this.layout();
    this.scale.on('resize', () => this.layout());

    const kb = this.input.keyboard!;
    kb.on('keydown', (ev: KeyboardEvent) => this.onKey(ev));
  }

  openMenu(menu: Menu): void {
    this.menu = menu;
    // Le curseur part de la première option disponible.
    this.menuIndex = menu.start ?? Math.max(0, menu.options.findIndex((o) => !o.disabled));
  }

  closeMenu(): void {
    this.menu = undefined;
    this.closedAt = this.time.now;
  }

  private onKey(ev: KeyboardEvent): void {
    const m = this.menu;
    if (!m) return;
    const n = m.options.length;
    if (ev.key === 'ArrowUp' || ev.key === 'z' || ev.key === 'w') this.menuIndex = (this.menuIndex + n - 1) % n;
    else if (ev.key === 'ArrowDown' || ev.key === 's') this.menuIndex = (this.menuIndex + 1) % n;
    else if (ev.key === 'Escape' && m.closable !== false) this.closeMenu();
    else if (ev.key === 'Tab' && m.tabCloses) { ev.preventDefault(); this.closeMenu(); }
    else if (ev.key === 'Enter' || ev.key === ' ' || ev.key === 'e') this.choose(this.menuIndex);
    else if (/^[1-9]$/.test(ev.key) && Number(ev.key) <= n) this.choose(Number(ev.key) - 1);
  }

  private choose(i: number): void {
    const opt = this.menu?.options[i];
    if (!opt || opt.disabled) return;
    this.closeMenu();
    opt.action();
  }

  update(): void {
    const ws = this.scene.get('world') as WorldScene;
    const world = ws.world;
    const clock = world.clock;
    const p = world.player;
    this.night.setAlpha((1 - daylight(clock.hour)) * 0.8);

    const speed = ws.speed;
    this.hud.setText(`${clock.label()} · ${PHASE_LABEL[clock.phase]}${speed > 1 ? `   >> x${speed}` : ''}`);

    const heldId = p.held >= 0 ? p.inventory[p.held] : undefined;
    const held = heldId ? itemLabel(world.items.get(heldId)!) : 'mains nues';
    const others = p.inventory.filter((id) => id !== heldId).map((id) => ITEM_INFO[world.items.get(id)!.kind].label);
    const hp = p.hp < p.maxHp ? `   PV ${Math.max(0, p.hp)}/${p.maxHp}` : '';
    const rumor = rumorStatus(world);
    const rumorLine = rumor ? `\nTa rumeur : « ${rumor.text} » (${rumor.believers} ${rumor.believers > 1 ? 'y croient' : 'y croit'})` : '';
    const wantedMe = world.wanted[p.id];
    const wantedLine = wantedMe ? `\nRECHERCHÉ${wantedMe.reason ? ` : ${wantedMe.reason.split(' : ')[0]}` : ''}` : '';
    this.status.setText(`Or : ${p.gold}   En main : ${held}${others.length ? `   Sac : ${others.join(', ')}` : ''}${hp}${wantedLine}${rumorLine}`);

    // Les messages : les 4 derniers restent affichés une dizaine de secondes (temps réel, même en accéléré).
    for (const m of world.messages) if (!this.msgSeen.has(m)) this.msgSeen.set(m, this.time.now);
    for (const m of [...this.msgSeen.keys()]) if (!world.messages.includes(m)) this.msgSeen.delete(m);
    const recent = world.messages.filter((m) => this.time.now - (this.msgSeen.get(m) ?? 0) < MESSAGE_MS).slice(-4);
    this.message.setText(recent.map((m) => polish(m.text)).join('\n'));

    this.debugText.setVisible(ws.debug && !this.menu);
    if (ws.debug) {
      const lines = world.npcs.map((c) => {
        const wanted = world.wanted[c.id] ? `RECHERCHÉ(${world.wanted[c.id].sentence}) ` : '';
        const state = wanted + (!c.alive ? '(mort)' : c.offmap ? '(ailleurs)' : c.brain.mode !== 'routine' ? `[${c.brain.mode}]` : '');
        const ch = chargesOf(world.charges, c.id);
        const poste = (ch.length ? ` [${ch.join(',')}]` : '') + (c.attrs.poste ? ` (${c.attrs.poste})` : '');
        const op = Math.round(c.opinions[world.player.id] ?? 0);
        return `${c.name.padEnd(11)} ${(CLASS_LABEL[c.cls] + poste).padEnd(34)} ${state} ${c.brain.activityLabel}  avis:${op} faits:${c.memory.length}`;
      });
      const charges = Object.entries(world.charges).map(([k, id]) => `${k}: ${id ? world.byId(id)?.name ?? '?' : '—'}`).join('  ');
      const wanted = world.wanted[p.id];
      const legal = `Toi : ${wanted ? `RECHERCHÉ (${wanted.sentence})` : 'libre'}`;
      this.debugText.setText(['[Tab] debug   [T] maintenir pour accélérer   [B] revenir 1 h en arrière', charges, legal, '', ...lines].join('\n'));
    }

    this.cutsceneText.setText(ws.cutsceneText);
    // Assommé : on le dit, avec le temps qui reste (sinon on croit à un bug).
    if (p.alive && p.koUntil !== undefined && !ws.cutsceneText) {
      const left = Math.max(1, Math.ceil((p.koUntil - clock.t) / TUNING.koAccel));
      this.cutsceneText.setText(`Assommé…\ntu reprends tes esprits dans ${left} s`);
    }

    this.drawMenu();
  }

  /** Le menu, ligne par ligne : le titre, les options (grisées si indisponibles, avec la raison), le pied. */
  private drawMenu(): void {
    const m = this.menu;
    this.menuBox.setVisible(!!m);
    if (!m) {
      for (const t of this.menuLines) t.setVisible(false);
      return;
    }
    const wide = !!m.wide;
    const size = wide ? 14 : 16;
    const wrap = wide ? Math.min(1040, this.scale.width - 40) : 640;
    // Les longues listes défilent : on n'affiche que 12 lignes autour de la sélection.
    const all = m.options;
    const start = Math.max(0, Math.min(this.menuIndex - 5, all.length - 12));
    const rows: { text: string; color: string }[] = [{ text: polish(m.title), color: '#ffffff' }, { text: ' ', color: '#ffffff' }];
    if (m.lines?.length) {
      // (les espaces en début de ligne restent : insécables)
      for (const l of m.lines) rows.push({ text: polish(l.text || ' ').replace(/^ +/, (sp) => '\u00a0'.repeat(sp.length)), color: l.gray ? GRAY : '#ffffff' });
      rows.push({ text: ' ', color: '#ffffff' });
    }
    if (start > 0) rows.push({ text: '\u00a0   ▲', color: '#ffffff' });
    all.slice(start, start + 12).forEach((o, k) => {
      const i = start + k;
      // (espaces insécables : les colonnes restent alignées)
      const head = `${i === this.menuIndex ? '>' : '\u00a0'}\u00a0${i < 9 ? `${i + 1}.` : '\u00a0\u00a0'}\u00a0`;
      rows.push(o.disabled
        ? { text: `${head}${o.label} (${o.disabled})`, color: GRAY }
        : { text: `${head}${o.label}`, color: '#ffffff' });
    });
    if (start + 12 < all.length) rows.push({ text: '\u00a0   ▼', color: '#ffffff' });
    if (m.closable !== false) rows.push({ text: ' ', color: '#ffffff' }, { text: 'Échap : fermer', color: '#ffffff' });
    while (this.menuLines.length < rows.length) {
      this.menuLines.push(this.add.text(0, 0, '', { ...textStyle(16), wordWrap: { width: 640, useAdvancedWrap: true } }).setDepth(1));
    }
    let w = 0, h = 0;
    rows.forEach((r, k) => {
      const t = this.menuLines[k];
      t.setVisible(true).setFontSize(size).setWordWrapWidth(wrap, true).setColor(r.color).setText(r.text);
      w = Math.max(w, t.width);
      h += t.height + 2;
    });
    for (let k = rows.length; k < this.menuLines.length; k++) this.menuLines[k].setVisible(false);
    const padX = 16, padY = 12;
    const x0 = Math.round(this.scale.width / 2 - w / 2 - padX), y0 = Math.round(this.scale.height / 2 - h / 2 - padY);
    this.menuBox.setPosition(x0, y0).setSize(w + 2 * padX, h + 2 * padY);
    let y = y0 + padY;
    rows.forEach((_, k) => {
      const t = this.menuLines[k];
      t.setPosition(x0 + padX, y);
      y += t.height + 2;
    });
  }

  private layout(): void {
    const { width, height } = this.scale;
    this.night.setSize(width, height);
    this.message.setPosition(width / 2, height - 40);
    this.help.setPosition(width - 10, height - 8);
    this.cutsceneText.setPosition(width / 2, height / 2);
  }
}

function textStyle(size: number): Phaser.Types.GameObjects.Text.TextStyle {
  return { fontFamily: 'monospace', fontSize: `${size}px`, color: '#ffffff', stroke: '#000000', strokeThickness: 4 };
}
