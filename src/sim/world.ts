// L'état complet du monde et la boucle de simulation.

import { Clock } from './time';
import { GridMap, type Vec } from './map';
import { distance, makeCharacter, type Character } from './character';
import { COURONNE, type Item, type ItemKind } from './items';
import type { WorldEvent } from './actions';
import { canSee } from './perception';
import { onAttacked, reactToEvent, updateNpc } from './npc';
import { decayOpinions, initOpinions } from './social';
import { onHour } from './missions';
import { buryTheDead, checkExpectations, discoveryTick, learn, rumorTick } from './memory';
import { judge, releasePrisoners, type Wanted } from './justice';
import { doorOpen, findBuildings, inBuilding, tileKey, type Building } from './buildings';
import { emptyPockets, evidenceTick, noticeThefts, type Belonging } from './evidence';
import { checkPeace, checkPeopleRevolt, courtExpenses, onKingDeath, payGuards, runVote, warThreatTick } from './throne';
import { TUNING } from '../data/tuning';
import { CHARGE_LABEL, chargesOf, type ChargeId, type Charges } from './charges';
import type { RequestKind } from './character';
import { VILLAGE_MAP } from '../data/villageMap';
import { PLACES } from '../data/places';
import { childrenOf, START_CHARGES, VILLAGERS } from '../data/villagers';
import { START_ITEMS, TABLE_DU_ROI } from '../data/items';

/** Pas de simulation fixe, en secondes. */
export const SIM_STEP = 1 / 20;

export interface PlayerIntent {
  /** Direction voulue, composantes entre -1 et 1. */
  move: Vec;
}

/** Données du monde qui changent pendant la partie (ce qu'on sauvegarde). */
interface WorldState {
  t: number;
  characters: Character[];
  items: Item[];
  events: WorldEvent[];
  nextId: number;
  playerCount: number;
  charges: Charges;
  due: string[];
  wanted: Record<string, Wanted>;
  judged: number[];
  voteAt?: number;
  trials: Record<string, Wanted & { at: number }>;
  belongings: Belonging[];
  evidence: Record<string, number>;
  victory?: { how: string; day: number; t: number };
  warThreat: boolean;
  royalBlood: string[];
  playerLies: number;
  taxCollectedByPlayer: number;
}

/** Une demande faite au joueur par un PNJ : le jeu attend sa réponse (oui / non). */
export interface PlayerPrompt {
  fromId: string;
  what: RequestKind;
  detail?: string;
  answer?: boolean;
  until: number;
}

export class World {
  readonly clock: Clock;
  readonly map: GridMap;
  characters: Character[] = [];
  player!: Character;
  items = new Map<string, Item>();
  events: WorldEvent[] = [];
  intent: PlayerIntent = { move: { x: 0, y: 0 } };
  /** Messages pour le joueur (affichés en bas de l'écran). */
  messages: { text: string; t: number }[] = [];
  /** Sauvegarde automatique du début de la journée. */
  dawnSave?: string;
  /** Qui tient chaque charge (collecteur, capitaine, messager). */
  charges: Charges = { ...START_CHARGES };
  /** Dernier dépôt d'impôt au trésor. */
  lastTaxDeposit?: { day: number; amount: number };
  /** Dernier message du roi : le jour où il est parti, et s'il est revenu. */
  lastMessage?: { day: number; returned: boolean; delivered?: boolean };
  /** Le trône est vacant : les nobles voteront à ce moment (horloge). */
  voteAt?: number;
  /** Début de la partie (horloge), pour mesurer le temps mis à devenir roi. */
  readonly startT: number;
  /** Le joueur est devenu roi. */
  victory?: { how: string; day: number; t: number };
  /** Le royaume de l'Est menace de faire la guerre (la lettre de paix n'est pas arrivée). */
  warThreat = false;
  /** Les enfants du roi régnant au début : avantage dans le vote des nobles. */
  royalBlood: string[] = [];
  /** Délai avant qu'une même paire de PNJ rebavarde : « idA|idB » → horloge. */
  talkCooldowns = new Map<string, number>();
  /** Devoirs de charge réellement déclenchés (« collecte:1 », « message:2 ») : ce que le roi peut attendre. */
  due = new Set<string>();
  /** Personnes recherchées par la garde, et la sanction qui les attend. */
  wanted: Record<string, Wanted> = {};
  /** Nombre de mensonges du joueur (pour le défi « ne jamais mentir »). */
  playerLies = 0;
  /** Impôt collecté par le joueur s'il est collecteur, pas encore remis au roi. */
  taxCollectedByPlayer = 0;
  /** Les biens posés quelque part, que leurs propriétaires s'attendent à retrouver. */
  belongings: Belonging[] = [];
  /** Indices déjà établis : « personne:crime » → identifiant de l'indice. */
  evidence: Record<string, number> = {};
  /** Accusés qui attendent leur procès au cachot : la décision et l'heure du jugement. */
  trials: Record<string, Wanted & { at: number }> = {};
  /** Ceux qui viennent de refuser de se rendre : les gardes ne les somment plus, ils frappent. */
  resisting: Record<string, number> = {};
  /** Faits déjà jugés (on ne punit pas deux fois pour la même chose). */
  judged: number[] = [];
  private secondTimer = 0;
  /** Demande d'un PNJ au joueur, en attente de réponse. */
  playerPrompt?: PlayerPrompt;
  private decayTimer = 0;

  private nextId = 1;
  readonly buildings: ReturnType<typeof findBuildings>;
  private playerCount = 1;
  /** Réservation des emplacements : lieu → (index du spot → id du personnage). */
  private spotOwners = new Map<string, Map<number, string>>();
  private accumulator = 0;

  constructor(opts: { startDay?: number; startHour?: number } = {}) {
    this.clock = new Clock(opts.startDay ?? 1, opts.startHour ?? 6);
    this.startT = this.clock.t;
    this.map = new GridMap(VILLAGE_MAP);
    this.buildings = findBuildings(this.map);

    for (const v of VILLAGERS) {
      const home = PLACES[v.attrs.maison];
      this.characters.push(makeCharacter({ ...v, pos: home.spots[0] }));
    }
    this.player = this.spawnPlayer();
    initOpinions(this.characters, this.charges);
    this.royalBlood = this.charges.roi ? childrenOf(this.charges.roi) : [];

    for (const def of START_ITEMS) {
      const item = this.createItem(def.kind, def.owner, def.gold);
      if (def.carriedBy) {
        const c = this.byId(def.carriedBy)!;
        this.giveItem(c, item);
      } else if (def.at) {
        item.pos = { x: def.at.x + 0.5, y: def.at.y + 0.5 };
        if (item.kind === 'coffre') item.knownGold = item.gold;
        else if (def.owner && def.owner !== COURONNE) {
          this.belongings.push({ itemId: item.id, owner: def.owner, kind: item.kind, home: { ...item.pos }, noticed: false });
        }
      }
    }
    if (this.clock.hour >= 18) this.serveDinner();

    // Chaque PNJ démarre directement à l'endroit où sa routine le place.
    for (const c of this.npcs) updateNpc(this, c, 0, true);
    this.dawnSave = this.snapshot();
  }

  get npcs(): Character[] {
    return this.characters.filter((c) => !c.isPlayer);
  }

  byId(id: string): Character | undefined {
    return this.characters.find((c) => c.id === id);
  }

  // ─── Boucle ───────────────────────────────────────────────────────────────

  /** Avance la simulation de `dt` secondes réelles, par pas fixes. */
  update(dt: number): void {
    this.accumulator += dt;
    while (this.accumulator >= SIM_STEP) {
      this.step(SIM_STEP);
      this.accumulator -= SIM_STEP;
    }
  }

  step(dt: number): void {
    const hourBefore = this.clock.hour;
    this.clock.advance(dt);
    const hour = this.clock.hour;
    const crossed = (h: number) => hourBefore < h && hour >= h;

    if (crossed(18)) this.serveDinner();
    if (crossed(19)) this.kingEats();
    if (crossed(6) && this.player.alive) this.dawnSave = this.snapshot();
    if (Math.floor(hour) !== Math.floor(hourBefore)) {
      checkExpectations(this, Math.floor(hour), this.clock.weekday);
      const h = Math.floor(hour), wd = this.clock.weekday;
      if (wd === 4 && h === 19) this.guardsMeeting();
      if (wd === 5 && h === 18) courtExpenses(this);
      if (h === 22) emptyPockets(this);
      if (wd === 2 && h === 20) checkPeace(this);
      if (h === 6) {
        warThreatTick(this);
        buryTheDead(this);
      }
      checkPeopleRevolt(this);
      onHour(this, Math.floor(hour), this.clock.weekday);
    }

    // Une fois par seconde : rumeurs et découverte des corps.
    if (this.voteAt !== undefined && this.clock.t >= this.voteAt) runVote(this);
    this.secondTimer += dt;
    if (this.secondTimer >= 1) {
      this.secondTimer = 0;
      rumorTick(this);
      discoveryTick(this);
      noticeThefts(this);
      evidenceTick(this);
      releasePrisoners(this);
    }

    // L'oubli : les opinions reviennent lentement vers leur point de départ (calculé une fois par seconde).
    this.decayTimer += dt;
    if (this.decayTimer >= 1) {
      for (const c of this.characters) if (!c.isPlayer && c.alive) decayOpinions(c, this.decayTimer);
      this.decayTimer = 0;
    }
    if (this.playerPrompt && this.clock.t > this.playerPrompt.until && this.playerPrompt.answer === undefined) {
      this.playerPrompt.answer = false;
    }

    for (const c of this.characters) {
      if (c.attackCooldown > 0) c.attackCooldown = Math.max(0, c.attackCooldown - dt);
      if (!c.alive) continue;
      // Réveil après un assommement : 1 PV.
      if (c.koUntil !== undefined && this.clock.t >= c.koUntil) {
        c.koUntil = undefined;
        c.hp = Math.max(1, c.hp);
        c.brain.activityKey = '';
        if (c.isPlayer) this.say('Tu reprends tes esprits.');
      }
      if (c.koUntil !== undefined || c.jailedUntil !== undefined) continue;
      if (c.isPlayer) this.movePlayer(c, dt);
      else updateNpc(this, c, dt);
    }
  }

  // ─── Événements et témoins ─────────────────────────────────────────────────

  /** Enregistre une action : qui l'a vue, et comment chacun réagit. */
  /** @param unnoticedBy quelqu'un qui ne s'aperçoit de rien (la cible d'un geste fait dans son dos). */
  emit(e: Omit<WorldEvent, 'id' | 't' | 'witnesses'>, unnoticedBy?: string): WorldEvent {
    const actor = this.byId(e.actor);
    const witnesses = this.npcs.filter((n) => n.id !== e.actor && n.id !== unnoticedBy &&
      canSee(this.map, n, actor?.pos ?? e.pos, this.clock.hour));
    const event: WorldEvent = { ...e, id: this.nextId++, t: this.clock.t, witnesses: witnesses.map((w) => w.id) };
    this.events.push(event);
    for (const w of witnesses) {
      learn(this, w, event, 'vu');
      reactToEvent(this, w, event);
    }
    return event;
  }

  /** Crée un fait sans témoin ni réaction (ex. une disparition constatée). */
  addFact(e: Omit<WorldEvent, 'id' | 't' | 'witnesses'>): WorldEvent {
    const event: WorldEvent = { ...e, id: this.nextId++, t: this.clock.t, witnesses: [] };
    this.events.push(event);
    return event;
  }

  eventById(id: number): WorldEvent | undefined {
    // Les identifiants sont croissants : recherche dichotomique.
    let lo = 0, hi = this.events.length - 1;
    while (lo <= hi) {
      const mid = (lo + hi) >> 1;
      const e = this.events[mid];
      if (e.id === id) return e;
      if (e.id < id) lo = mid + 1; else hi = mid - 1;
    }
    return undefined;
  }

  /** 0 PV : le personnage tombe assommé (pas mort). */
  knockOut(c: Character): void {
    c.hp = 0;
    c.koUntil = this.clock.t + TUNING.koSeconds;
    c.brain.path = [];
    c.brain.say = undefined;
    c.brain.mode = 'routine';
    c.brain.request = undefined;
    this.releaseSpots(c.id);
    if (c.isPlayer) this.say('Tu t\'effondres, assommé…');
  }

  /**
   * Fait filer le temps (simulation complète, en accéléré) jusqu'à ce moment de l'horloge.
   * Sert à la nuit au cachot : l'affichage fait un fondu au noir pendant ce temps.
   */
  skipTo(t: number): void {
    while (this.clock.t < t) this.step(SIM_STEP);
    releasePrisoners(this);
  }

  /** Jour 4, 19 h : les gardes réunis mettent en commun ce qu'ils savent, le capitaine juge. */
  private guardsMeeting(): void {
    const capId = this.charges.capitaine;
    const cap = capId ? this.byId(capId) : undefined;
    if (!cap || !cap.alive) return;
    const present = this.characters.filter((g) => g.alive && g.cls === 'garde' && distance(g.pos, cap.pos) < 6);
    for (const g of present) {
      for (const m of g.memory) {
        const e = this.eventById(m.eventId);
        if (e && (e.crime || e.verb === 'meurt')) learn(this, cap, e, 'entendu', g.id);
      }
    }
    judge(this, cap, true);
    payGuards(this, present);
    // Tous les gardes présents apprennent qui est recherché.
    for (const w of Object.values(this.wanted)) {
      const e = this.eventById(w.eventId);
      if (e) for (const g of present) learn(this, g, e, 'entendu', cap.id);
    }
  }

  onAttacked(victim: Character, attacker: Character): void {
    if (!victim.isPlayer) onAttacked(this, victim, attacker);
  }

  /** `weapon` : la signature du crime (l'arme, ou le poison). */
  kill(victim: Character, killer: Character | undefined, how: string, legit = false, weapon?: ItemKind): void {
    if (!victim.alive) return;
    victim.alive = false;
    victim.hp = 0;
    victim.brain.path = [];
    victim.brain.say = undefined;
    this.releaseSpots(victim.id);
    // Ce qu'il portait tombe par terre.
    for (const id of [...victim.inventory]) {
      const item = this.items.get(id);
      if (item) this.dropItem(victim, item, { x: victim.pos.x, y: victim.pos.y });
    }
    victim.brain.mission = undefined;
    victim.brain.request = undefined;
    this.emit({ actor: victim.id, verb: 'meurt', target: killer?.id, crime: 'mort', pos: victim.pos, detail: how, legit, item: weapon });
    // Ceux qui le combattaient ou le fuyaient retournent à leurs occupations.
    for (const c of this.npcs) if (c.brain.targetId === victim.id) c.brain.modeUntil = 0;
    if (this.charges.roi === victim.id) onKingDeath(this, victim);
    if (victim.isPlayer) this.say(`Tu es mort : ${victim.name} ${how}.`);
  }

  /** Le roi est mort : son héritière lui succède. */
  /** Message pour le joueur. Avec une position, il n'apparaît que si le joueur est assez près pour le savoir. */
  say(text: string, near?: Vec): void {
    if (near && distance(near, this.player.pos) > 10) return;
    this.messages.push({ text, t: this.clock.t });
    if (this.messages.length > 20) this.messages.shift();
  }

  // ─── Charges ───────────────────────────────────────────────────────────────

  /** Confie une charge à quelqu'un. */
  appoint(charge: ChargeId, x: Character): void {
    // Une seule charge par personne.
    for (const ch of chargesOf(this.charges, x.id)) this.charges[ch] = null;
    this.charges[charge] = x.id;
    if (charge === 'capitaine' && x.cls !== 'garde') this.enlistAsGuard(x);
    if (charge === 'capitaine') x.attrs.poste = 'patrouille';
    x.brain.activityKey = '';
    const label = CHARGE_LABEL[charge];
    this.say(x.isPlayer ? `Te voilà ${label}.` : `${x.name} est nommé ${label}.`, x.pos);
  }

  /** Un paysan devient garde : il quitte son métier, s'installe à la caserne et reçoit une épée. */
  enlistAsGuard(x: Character): void {
    x.cls = 'garde';
    x.attrs = { maison: 'maison_caserne', poste: x.attrs.poste };
    x.maxHp = 12;
    x.hp = Math.max(x.hp, 12);
    x.armor = 1;
    this.giveItem(x, this.createItem('epee', x.id));
    x.brain.activityKey = '';
  }

  // ─── Le dîner du roi ───────────────────────────────────────────────────────

  private serveDinner(): void {
    for (const it of this.items.values()) if (it.kind === 'plat') this.removeItem(it.id);
    const plat = this.createItem('plat', COURONNE);
    plat.pos = { x: TABLE_DU_ROI.x + 0.5, y: TABLE_DU_ROI.y + 0.5 };
  }

  private kingEats(): void {
    const king = this.charges.roi ? this.byId(this.charges.roi) : undefined;
    const plat = [...this.items.values()].find((i) => i.kind === 'plat' && i.pos);
    if (!king || !king.alive || !plat || king.offmap || distance(king.pos, plat.pos!) > 6) return;
    this.removeItem(plat.id);
    if (plat.poisoned) this.kill(king, undefined, 'meurt empoisonné pendant le dîner', false, 'poison');
  }

  // ─── Objets ────────────────────────────────────────────────────────────────

  createItem(kind: ItemKind, owner: string | null, gold?: number): Item {
    const item: Item = { id: `obj${this.nextId++}`, kind, owner, gold };
    this.items.set(item.id, item);
    return item;
  }

  removeItem(id: string): void {
    const item = this.items.get(id);
    if (item?.carriedBy) this.takeFrom(this.byId(item.carriedBy)!, item);
    this.items.delete(id);
  }

  /** Met l'objet dans les mains du personnage. */
  giveItem(c: Character, item: Item): void {
    if (item.carriedBy) this.takeFrom(this.byId(item.carriedBy)!, item);
    item.pos = undefined;
    item.carriedBy = c.id;
    c.inventory.push(item.id);
    c.held = c.inventory.length - 1;
  }

  takeFrom(c: Character, item: Item): void {
    const idx = c.inventory.indexOf(item.id);
    if (idx < 0) return;
    c.inventory.splice(idx, 1);
    if (c.held >= c.inventory.length) c.held = c.inventory.length - 1;
    item.carriedBy = undefined;
  }

  dropItem(c: Character, item: Item, at: Vec): void {
    this.takeFrom(c, item);
    // Ce qui tombe à l'eau est emporté par le courant.
    if (this.map.tile(Math.floor(at.x), Math.floor(at.y)) === 'eau') {
      this.items.delete(item.id);
      return;
    }
    item.pos = { x: at.x, y: at.y };
  }

  // ─── Joueur ────────────────────────────────────────────────────────────────

  private spawnPlayer(): Character {
    const n = this.playerCount;
    const p = makeCharacter({
      id: 'joueur', name: n === 1 ? 'Toi' : `Toi (${n})`, cls: 'sans-metier', attrs: { maison: 'plage' },
      isPlayer: true, pos: PLACES.plage.spots[1], gold: 0,
    });
    p.facing = { x: 0, y: -1 };
    this.characters.push(p);
    return p;
  }

  /** Après la mort : un nouvel étranger débarque sur la plage, dans le même monde. */
  respawnAsNewcomer(): void {
    const old = this.player;
    old.id = `ancien-joueur-${this.playerCount}`;
    // Les faits qui parlaient de l'ancien étranger restent attachés à lui.
    for (const e of this.events) {
      if (e.actor === 'joueur') e.actor = old.id;
      if (e.target === 'joueur') e.target = old.id;
    }
    // Les souvenirs et opinions sur l'ancien étranger restent attachés à lui.
    for (const c of this.npcs) {
      if ('joueur' in c.opinions) c.opinions[old.id] = c.opinions.joueur;
      if ('joueur' in c.opinionBase) c.opinionBase[old.id] = c.opinionBase.joueur;
    }
    old.isPlayer = false;
    for (const id of old.inventory) this.items.get(id)!.carriedBy = old.id;
    this.playerCount++;
    this.player = this.spawnPlayer();
    // Personne ne connaît encore ce nouvel étranger.
    for (const c of this.npcs) {
      c.opinions[this.player.id] = c.cls === 'garde' ? -10 : 0;
      c.opinionBase[this.player.id] = c.opinions[this.player.id];
    }
    this.say('Un nouvel étranger débarque sur la plage…');
  }

  cycleHeld(): void {
    const p = this.player;
    if (p.inventory.length === 0) return;
    p.held = p.held + 1 >= p.inventory.length ? -1 : p.held + 1;
  }

  // ─── Sauvegarde ────────────────────────────────────────────────────────────

  snapshot(): string {
    const state: WorldState = {
      t: this.clock.t,
      characters: this.characters,
      items: [...this.items.values()],
      events: this.events,
      nextId: this.nextId,
      playerCount: this.playerCount,
      charges: this.charges,
      due: [...this.due],
      wanted: this.wanted,
      judged: this.judged,
      voteAt: this.voteAt,
      trials: this.trials,
      belongings: this.belongings,
      evidence: this.evidence,
      victory: this.victory,
      warThreat: this.warThreat,
      royalBlood: this.royalBlood,
      playerLies: this.playerLies,
      taxCollectedByPlayer: this.taxCollectedByPlayer,
    };
    return JSON.stringify(state);
  }

  restore(json: string): void {
    const s = JSON.parse(json) as WorldState;
    this.clock.t = s.t;
    this.characters = s.characters;
    this.player = this.characters.find((c) => c.isPlayer)!;
    this.items = new Map(s.items.map((i) => [i.id, i]));
    this.events = s.events;
    this.nextId = s.nextId;
    this.playerCount = s.playerCount;
    this.charges = s.charges;
    this.due = new Set(s.due ?? []);
    this.wanted = s.wanted ?? {};
    this.judged = s.judged ?? [];
    this.voteAt = s.voteAt;
    this.trials = s.trials ?? {};
    this.belongings = s.belongings ?? [];
    this.evidence = s.evidence ?? {};
    this.victory = s.victory;
    this.warThreat = s.warThreat ?? false;
    this.royalBlood = s.royalBlood ?? [];
    this.playerLies = s.playerLies ?? 0;
    this.taxCollectedByPlayer = s.taxCollectedByPlayer ?? 0;
    this.playerPrompt = undefined;
    this.spotOwners.clear();
    for (const c of this.npcs) c.brain.activityKey = '';
    this.say('Retour au début de la journée.');
  }

  // ─── Emplacements ──────────────────────────────────────────────────────────

  /** Réserve un emplacement libre dans un lieu pour ce personnage. */
  claimSpot(place: string, charId: string): Vec {
    const spots = PLACES[place].spots;
    let owners = this.spotOwners.get(place);
    if (!owners) {
      owners = new Map();
      this.spotOwners.set(place, owners);
    }
    for (const [i, id] of owners) if (id === charId) return spots[i];
    for (let i = 0; i < spots.length; i++) {
      if (!owners.has(i)) {
        owners.set(i, charId);
        return spots[i];
      }
    }
    // Lieu plein : on se met à côté d'un emplacement existant.
    const base = spots[owners.size % spots.length];
    return this.nearestWalkable(base, charId);
  }

  releaseSpots(charId: string): void {
    for (const owners of this.spotOwners.values()) {
      for (const [i, id] of owners) if (id === charId) owners.delete(i);
    }
  }

  private nearestWalkable(base: Vec, seed: string): Vec {
    const offsets = [[1, 0], [-1, 0], [0, 1], [0, -1], [1, 1], [-1, 1], [1, -1], [-1, -1], [2, 0], [-2, 0], [0, 2], [0, -2]];
    const start = seed.length % offsets.length;
    for (let k = 0; k < offsets.length; k++) {
      const [dx, dy] = offsets[(start + k) % offsets.length];
      if (this.map.walkable(base.x + dx, base.y + dy) && this.map.tile(base.x + dx, base.y + dy) !== 'porte') return { x: base.x + dx, y: base.y + dy };
    }
    return base;
  }

  // ─── Déplacement du joueur ─────────────────────────────────────────────────

  private movePlayer(c: Character, dt: number): void {
    let { x: dx, y: dy } = this.intent.move;
    const len = Math.hypot(dx, dy);
    if (len === 0) return;
    dx /= len;
    dy /= len;
    // Le regard suit la direction dominante (4 directions).
    c.facing = Math.abs(dx) > Math.abs(dy) ? { x: Math.sign(dx), y: 0 } : { x: 0, y: Math.sign(dy) };
    const step = c.speed * dt;
    const r = 0.3;
    const nx = c.pos.x + dx * step;
    if (this.free(nx, c.pos.y, r, c)) c.pos.x = nx;
    const ny = c.pos.y + dy * step;
    if (this.free(c.pos.x, ny, r, c)) c.pos.y = ny;
  }

  /** Un cercle de rayon r centré en (x, y) tient-il sans toucher d'obstacle ? */
  free(x: number, y: number, r: number, who?: Character): boolean {
    const corners = [[x - r, y - r], [x + r, y - r], [x - r, y + r], [x + r, y + r]];
    for (const [cx, cy] of corners) {
      const tx = Math.floor(cx), ty = Math.floor(cy);
      if (!this.map.walkable(tx, ty)) return false;
      // Le joueur ne franchit une porte fermée que pour sortir.
      if (who?.isPlayer && this.map.tile(tx, ty) === 'porte') {
        const b = this.buildings.byDoor.get(tileKey(tx, ty));
        const onDoor = b?.doors.some((d) => d.x === Math.floor(who.pos.x) && d.y === Math.floor(who.pos.y));
        if (b && !onDoor && !inBuilding(b, who.pos) && !doorOpen(b, this.characters, this.clock.hour, this.clock.t)) return false;
      }
    }
    return true;
  }

  /** Le bâtiment où se trouve ce point (s'il est à l'intérieur). */
  buildingAt(p: Vec): Building | undefined {
    return this.buildings.byTile.get(tileKey(Math.floor(p.x), Math.floor(p.y)));
  }

  /**
   * Un vol réveille ceux qui dorment à côté (même pièce, à quelques pas) : règle fixe, sans hasard.
   * Ils se tournent vers le bruit… et voient le voleur.
   */
  wakeSleepersNear(p: Vec): void {
    const b = this.buildingAt(p);
    for (const c of this.npcs) {
      if (!c.alive || c.brain.awake || !c.brain.activityLabel.startsWith('dort')) continue;
      if (distance(c.pos, p) > TUNING.reveilVol) continue;
      if (b && !inBuilding(b, c.pos)) continue;
      c.brain.awake = true;
      const dx = p.x - c.pos.x, dy = p.y - c.pos.y;
      c.facing = Math.abs(dx) > Math.abs(dy) ? { x: Math.sign(dx) || 1, y: 0 } : { x: 0, y: Math.sign(dy) || 1 };
    }
  }
}
