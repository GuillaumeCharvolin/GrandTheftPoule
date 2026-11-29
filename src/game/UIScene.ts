// Interface par-dessus le monde : voile de nuit, heure, état du joueur, messages, menus.

import Phaser from 'phaser';
import { CLASS_LABEL } from '../sim/character';
import { chargesOf } from '../sim/charges';
import { ITEM_INFO, itemLabel } from '../sim/items';
import { daylight, PHASE_LABEL } from '../sim/time';
import { rumorStatus } from '../sim/talk';
import type { WorldScene } from './WorldScene';

export interface MenuOption {
  label: string;
  action: () => void;
}

export interface Menu {
  title: string;
  options: MenuOption[];
  /** Peut-on fermer le menu avec Échap ? */
  closable?: boolean;
  /** Une fenêtre large (le panneau de discussion), en plus petit. */
  wide?: boolean;
}

export class UIScene extends Phaser.Scene {
  menu?: Menu;
  /** Moment où le dernier menu s'est fermé (pour ne pas déclencher une action avec la même touche). */
  closedAt = 0;
  private menuIndex = 0;
  private night!: Phaser.GameObjects.Rectangle;
  private hud!: Phaser.GameObjects.Text;
  private status!: Phaser.GameObjects.Text;
  private message!: Phaser.GameObjects.Text;
  private help!: Phaser.GameObjects.Text;
  private debugText!: Phaser.GameObjects.Text;
  private menuText!: Phaser.GameObjects.Text;
  private cutsceneText!: Phaser.GameObjects.Text;

  constructor() {
    super('ui');
  }

  create(): void {
    this.night = this.add.rectangle(0, 0, this.scale.width, this.scale.height, 0x0b1030, 1).setOrigin(0, 0);
    this.hud = this.add.text(12, 10, '', textStyle(16));
    this.status = this.add.text(12, 32, '', textStyle(14));
    this.message = this.add.text(0, 0, '', { ...textStyle(16), align: 'center' }).setOrigin(0.5, 1);
    this.help = this.add.text(0, 0, 'E prendre · R glisser dans une poche · Espace attaquer · F parler · C objet en main · U boire/manger · N dormir · T (maintenir) accélérer · B revenir en arrière · Tab debug',
      textStyle(12)).setOrigin(1, 1).setAlpha(0.8);
    this.debugText = this.add.text(12, 58, '', { ...textStyle(12), backgroundColor: '#000000aa', padding: { x: 6, y: 4 } });
    this.menuText = this.add.text(0, 0, '', {
      ...textStyle(16), backgroundColor: '#1d1a16ee', padding: { x: 16, y: 12 }, lineSpacing: 4,
      wordWrap: { width: 640, useAdvancedWrap: true },
    }).setOrigin(0.5, 0.5).setVisible(false);
    this.cutsceneText = this.add.text(0, 0, '', { ...textStyle(22), align: 'center' }).setOrigin(0.5, 0.5);
    this.layout();
    this.scale.on('resize', () => this.layout());

    const kb = this.input.keyboard!;
    kb.on('keydown', (ev: KeyboardEvent) => this.onKey(ev));
  }

  openMenu(menu: Menu): void {
    this.menu = menu;
    this.menuIndex = 0;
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
    else if (ev.key === 'Enter' || ev.key === ' ' || ev.key === 'e') this.choose(this.menuIndex);
    else if (/^[1-9]$/.test(ev.key) && Number(ev.key) <= n) this.choose(Number(ev.key) - 1);
  }

  private choose(i: number): void {
    const opt = this.menu?.options[i];
    if (!opt) return;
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

    const last = world.messages.at(-1);
    this.message.setText(last && clock.t - last.t < 5 ? last.text : '');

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
    this.menuText.setVisible(!!this.menu);
    if (this.menu) {
      const wide = !!this.menu.wide;
      this.menuText.setFontSize(wide ? 14 : 16).setWordWrapWidth(wide ? Math.min(1040, this.scale.width - 40) : 640, true);
      // Les longues listes défilent : on n'affiche que 12 lignes autour de la sélection.
      const all = this.menu.options;
      const start = Math.max(0, Math.min(this.menuIndex - 5, all.length - 12));
      const lines = all.slice(start, start + 12).map((o, k) => {
        const i = start + k;
        return `${i === this.menuIndex ? '>' : '\u00a0'} ${i < 9 ? `${i + 1}.` : '  '} ${o.label}`;
      });
      if (start > 0) lines.unshift('\u00a0   ▲');
      if (start + 12 < all.length) lines.push('\u00a0   ▼');
      const foot = this.menu.closable === false ? '' : '\n\nÉchap : fermer';
      this.menuText.setText(`${this.menu.title}\n\n${lines.join('\n')}${foot}`);
    }
  }

  private layout(): void {
    const { width, height } = this.scale;
    this.night.setSize(width, height);
    this.message.setPosition(width / 2, height - 40);
    this.help.setPosition(width - 10, height - 8);
    this.menuText.setPosition(width / 2, height / 2);
    this.cutsceneText.setPosition(width / 2, height / 2);
  }
}

function textStyle(size: number): Phaser.Types.GameObjects.Text.TextStyle {
  return { fontFamily: 'monospace', fontSize: `${size}px`, color: '#ffffff', stroke: '#000000', strokeThickness: 4 };
}
