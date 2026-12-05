// Les panneaux du joueur (v0.5) : l'échange avec une boutique, et le sac (à la Minecraft, décidé).
import Phaser from 'phaser';
import type { Boutique } from '../sim/economie';
import { acheterJoueur, nomObjet, prixPourAcheter, prixPourVendre, vendreJoueur, type Monde } from '../sim/monde';
import { manger } from '../sim/economie';
import { capacite, OBJETS, type IdObjet } from '../sim/objets';

const POLICE = 'DejaVu Sans, sans-serif';
/** Un montant en œufs d'or (décidé : un œuf ne se coupe pas ; les grands nombres avec une espace : 12 500). */
export const oeufs = (n: number): string => `${Math.floor(n).toLocaleString('fr-FR').replace(/\u202f|\u00a0/g, ' ')} œuf${n >= 2 ? 's' : ''}`;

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
    this.c.add(s.add.text(x0 + W - 16, y0 + 14, `ta bourse : 🥚 ${oeufs(m.joueur.bourse)}`, { fontFamily: POLICE, fontSize: '14px', color: '#fff' }).setOrigin(1, 0));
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
      ligne(x0 + 16, y, `${o.icone} ${o.nom} · ${oeufs(p)} (${b.stock[id]})`, m.joueur.bourse >= p, (n) => {
        const k = acheterJoueur(m, b, id, n);
        this.dire(k ? `Tu achètes ${k} ${nomObjet(id).nom} (${oeufs(k * p)}).` : "Pas assez d'œufs, ou plus de place dans ton sac.");
      });
      y += 28;
    }
    // Ce qu'on peut lui vendre.
    y = y0 + 68;
    const aVendre = [...new Set(m.joueur.sac.cases.filter((c) => c && b.achete.includes(c.id)).map((c) => c!.id))];
    if (!aVendre.length) this.c.add(s.add.text(x0 + W / 2 + 8, y, "Tu n'as rien que cette boutique achète.", { fontFamily: POLICE, fontSize: '13px', color: '#9a8f7c', wordWrap: { width: W / 2 - 24 } }));
    for (const id of aVendre.slice(0, 11)) {
      const p = prixPourVendre(m, b, id), o = OBJETS[id], n = m.joueur.sac.cases.reduce((a, c) => a + (c && c.id === id ? c.n : 0), 0);
      ligne(x0 + W / 2 + 8, y, `${o.icone} ${o.nom} ×${n} · ${oeufs(p)}`, b.caisse >= p, (k) => {
        const v = vendreJoueur(m, b, id as IdObjet, k);
        this.dire(v ? `Tu vends ${v} ${nomObjet(id as IdObjet).nom} (${oeufs(v * p)}).` : "La boutique n'a plus de quoi payer, ou n'en veut plus.");
      });
      y += 28;
    }
    this.c.add(s.add.text(x0 + W / 2, y0 + H - 22, 'E ou Échap : fermer', { fontFamily: POLICE, fontSize: '12px', color: '#c9b98f' }).setOrigin(0.5));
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
    const { s, m } = this, sac = m.joueur.sac;
    this.c.removeAll(true);
    const cols = 6, cote = 58, gap = 6, rangs = Math.ceil(capacite(sac.taille) / cols);
    const W = cols * (cote + gap) + 40, H = rangs * (cote + gap) + 110;
    const x0 = (s.scale.width - W) / 2, y0 = (s.scale.height - H) / 2;
    const noms: Record<string, string> = { poches: 'tes poches', besace: 'ta besace', sac: 'ton sac', sac_marchand: 'ton sac de marchand' };
    this.c.add(s.add.rectangle(x0, y0, W, H, 0x2b2116, 0.94).setOrigin(0).setStrokeStyle(2, 0xc9b98f));
    this.c.add(s.add.text(x0 + 16, y0 + 12, `Le sac : ${noms[sac.taille]} (${capacite(sac.taille)} cases)`, { fontFamily: 'DejaVu Serif, serif', fontSize: '17px', color: '#f6d28a', fontStyle: 'bold' }));
    this.c.add(s.add.text(x0 + 16, y0 + 40, `🥚 ${oeufs(m.joueur.bourse)} (la bourse : les œufs ne prennent pas de place)`, { fontFamily: POLICE, fontSize: '13px', color: '#fff' }));
    sac.cases.forEach((c, i) => {
      const x = x0 + 20 + (i % cols) * (cote + gap), y = y0 + 68 + Math.floor(i / cols) * (cote + gap);
      const r = s.add.rectangle(x, y, cote, cote, 0x4a3d2c).setOrigin(0).setStrokeStyle(3, i < 6 ? 0xc9b98f : 0x6b5b3e);
      this.c.add(r);
      if (!c) return;
      const o = OBJETS[c.id];
      this.c.add(s.add.text(x + cote / 2, y + cote / 2 - 4, o.icone, { fontSize: '26px' }).setOrigin(0.5));
      this.c.add(s.add.text(x + cote - 4, y + cote - 2, String(c.n), { fontFamily: POLICE, fontSize: '13px', color: '#fff', stroke: '#000', strokeThickness: 3 }).setOrigin(1, 1));
      r.setInteractive({ useHandCursor: !!o.nourrit }).on('pointerdown', () => {
        if (!o.nourrit) { this.dire(`${o.icone} ${o.nom} (${c.n} sur ${o.pile} par case)`); return; }
        const avant = c.id;
        // On mange d'abord ce sur quoi on a cliqué.
        const autres = m.joueur.sac.cases.map((x) => x);
        m.joueur.sac.cases = m.joueur.sac.cases.map((x) => (x && x.id === avant ? x : null));
        const mange = manger(m.joueur);
        m.joueur.sac.cases = autres.map((x) => (x && x.n > 0 ? x : null));
        this.dire(mange ? `Tu manges : ${OBJETS[mange].nom}.` : '');
        this.dessiner();
      });
    });
    this.c.add(s.add.text(x0 + W / 2, y0 + H - 22, 'I ou Échap : fermer · clic sur un plat : le manger', { fontFamily: POLICE, fontSize: '12px', color: '#c9b98f' }).setOrigin(0.5));
  }
}
