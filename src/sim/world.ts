// L'état complet du monde et la boucle de simulation.

import { Clock } from './time';
import { GridMap, type Vec } from './map';
import { distance, makeCharacter, type Character } from './character';
import { COURONNE, ITEM_INFO, itemLabel, type Item, type ItemKind } from './items';
import type { WorldEvent } from './actions';
import { canSee } from './perception';
import { onAttacked, reactToEvent, updateNpc } from './npc';
import { decayOpinions, initOpinions } from './social';
import { discoveryTick, learn, observeTick, rumorTick } from './memory';
import { onHourChange } from './calendar';
import { guardsShareOrders, judge, releasePrisoners, type Wanted } from './justice';
import { checkEndings } from './endings';
import { streetTalk } from './barks';
import { checkFeats, emptyNotebook, noteSeen, type Notebook } from './carnet';
import { vacate, type Vacancy } from './succession';
import { releaseFrom, resetBrain } from './intentions';
import { doorOpen, findBuildings, inBuilding, tileKey, type Building } from './buildings';
import { evidenceTick, noticeThefts, type Belonging } from './evidence';
import { runVote } from './throne';
import { TUNING } from '../data/tuning';
import { CHARGE_LABEL, chargesOf, type ChargeId, type Charges } from './charges';
import type { RequestKind } from './character';
import { VILLAGE_MAP } from '../data/villageMap';
import { PLACES } from '../data/places';
import { childrenOf, START_CHARGES, VILLAGERS } from '../data/villagers';
import { START_ITEMS } from '../data/items';

/** Pas de simulation fixe, en secondes. */
export const SIM_STEP = 1 / 20;

export interface PlayerIntent {
  /** Direction voulue, composantes entre -1 et 1. */
  move: Vec;
}

/** Champs de World qui ne se sauvegardent pas : recalculés, ou propres à l'affichage. */
const TRANSIENT = new Set(['clock', 'map', 'buildings', 'intent', 'messages', 'dawnSave', 'accumulator', 'spotOwners', 'playerPrompt', 'player', 'doorMsgAt', 'lastBark']);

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
  /** Qui tient chaque charge (roi, capitaine, collecteur). */
  charges: Charges = { ...START_CHARGES };
  /** Dernier dépôt d'impôt au trésor. */
  lastTaxDeposit?: { day: number; amount: number };
  /** Dernier message du roi : le jour où il est parti, et s'il est revenu. */
  /** Le trône est vacant : les nobles voteront à ce moment (horloge). */
  voteAt?: number;
  /** Début de la partie (horloge), pour mesurer le temps mis à devenir roi. */
  readonly startT: number;
  /** La mort du roi est suspecte (meurtre) : le vote sera méfiant envers les étrangers. */
  voteSuspicion = false;
  /** Le roi dont on attend le successeur (pour savoir si son meurtre a été jugé). */
  deadKing?: string;
  /** Le noble qui a présenté le joueur à la cour (parrainage) : sans lui, le joueur n'est pas candidat au trône. */
  sponsor?: string;
  /** Les places à pourvoir (chaise musicale, voir succession.ts). */
  vacancies: Vacancy[] = [];
  /** Combien de fois le vote a été reporté pour attendre un procès (deux au plus). */
  votePostponed = 0;
  /** Dernier message « C'est fermé » (pour ne pas le répéter à chaque pas). */
  doorMsgAt = -Infinity;
  /** Dernier dialogue de rue (pour ne pas en enchaîner deux). */
  lastBark = -Infinity;
  /** La dernière rumeur que le joueur a racontée (pour la répéter en un clic). */
  /** Le bilan de la tournée de l'impôt du jour (qui a payé, qui n'a pas pu). */
  taxRecord?: { day: number; paid: string[]; unpaid: string[] };
  /** Le carnet du joueur : ce qu'il sait (voir carnet.ts). */
  notebook: Notebook = emptyNotebook();
  lastRumor?: { culprit: string; crime: 'vol' | 'agression' | 'meurtre'; victim: string; eventId: number; item?: ItemKind };
  /** Le joueur est devenu roi. */
  victory?: { how: string; day: number; t: number };
  /** La partie est perdue : le royaume a sombré (voir endings.ts). */
  gameOver?: { id: import('../data/endings').EndingId; day: number; t: number };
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
    // Les rendez-vous du calendrier (src/data/calendar.ts).
    if (Math.floor(hour) !== Math.floor(hourBefore)) onHourChange(this, Math.floor(hour), this.clock.weekday);

    // Une fois par seconde : rumeurs et découverte des corps.
    if (this.voteAt !== undefined && this.clock.t >= this.voteAt) runVote(this);
    this.secondTimer += dt;
    if (this.secondTimer >= 1) {
      this.secondTimer = 0;
      observeTick(this);
      rumorTick(this);
      discoveryTick(this);
      noticeThefts(this);
      evidenceTick(this);
      releasePrisoners(this);
      guardsShareOrders(this);
      streetTalk(this);
      noteSeen(this);
      checkFeats(this);
      checkEndings(this);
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
    resetBrain(this, c);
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
  guardsMeeting(): void {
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
    // Tous les gardes présents apprennent qui est recherché.
    for (const w of Object.values(this.wanted)) {
      const e = this.eventById(w.eventId);
      if (e) for (const g of present) learn(this, g, e, 'entendu', cap.id);
    }
  }

  onAttacked(victim: Character, attacker: Character): void {
    if (!victim.isPlayer) onAttacked(this, victim, attacker);
  }

  /** `weapon` : la signature du crime (l'arme). */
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
    // Ses places (rôle, grade) se libèrent : on le remplacera quand celui qui doit nommer le saura.
    if (!victim.isPlayer) vacate(this, victim);
    // Ceux qui le combattaient ou le fuyaient retournent à leurs occupations.
    releaseFrom(this, victim.id);
    // (La mort du roi n'ouvre la succession que lorsque la cour l'apprend : voir courtLearns dans throne.ts.)
    // (« est exécuté par la garde » → « Tu es mort, exécuté par la garde. »)
    if (victim.isPlayer) this.say(how.startsWith('est ') ? `Tu es mort, ${how.slice(4)}.` : how.includes('noie') ? 'Tu es mort, noyé.' : 'Tu es mort.');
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

  /** Un garde est fait noble : il s'installe au château et passe ses journées dans la grande salle. */
  ennoble(x: Character): void {
    x.cls = 'courtisan';
    x.attrs = { maison: 'maison_chateau', travail: 'chateau_salle' };
    x.brain.activityKey = '';
  }

  /** Un paysan devient garde : il quitte son métier, s'installe à la caserne et reçoit une épée. */
  enlistAsGuard(x: Character, poste?: Character['attrs']['poste']): void {
    x.cls = 'garde';
    x.attrs = { maison: 'maison_caserne', poste: poste ?? x.attrs.poste ?? 'porte-jour' };
    x.maxHp = 12;
    x.hp = Math.max(x.hp, 12);
    x.armor = 1;
    this.giveItem(x, this.createItem('epee', x.id));
    x.brain.activityKey = '';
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
  /**
   * `c` reçoit l'objet. Le joueur le prend en main ; un PNJ le met dans sa POCHE (invisible) :
   * il ne tient en main que ses propres armes (l'épée d'un garde), et c'est tout ce qu'on voit de lui.
   */
  giveItem(c: Character, item: Item): void {
    if (item.carriedBy) this.takeFrom(this.byId(item.carriedBy)!, item);
    item.pos = undefined;
    item.carriedBy = c.id;
    item.givenBy = undefined;
    c.inventory.push(item.id);
    if (c.isPlayer) c.held = c.inventory.length - 1;
    else c.held = this.npcWeaponIndex(c);
  }

  /** L'arme qu'un PNJ tient en main : la sienne, s'il en a une (sinon, mains nues). */
  npcWeaponIndex(c: Character): number {
    return c.inventory.findIndex((id) => {
      const it = this.items.get(id);
      return !!it && it.owner === c.id && !!ITEM_INFO[it.kind].weapon;
    });
  }

  takeFrom(c: Character, item: Item): void {
    const idx = c.inventory.indexOf(item.id);
    if (idx < 0) return;
    c.inventory.splice(idx, 1);
    if (!c.isPlayer) c.held = this.npcWeaponIndex(c);
    else if (idx < c.held) c.held--;
    else if (c.held >= c.inventory.length) c.held = c.inventory.length - 1;
    item.carriedBy = undefined;
  }

  dropItem(c: Character, item: Item, at: Vec): void {
    this.takeFrom(c, item);
    // Ce qui tombe à l'eau est emporté par le courant.
    // (Règle valable pour tous : le joueur, les PNJ, les morts. On ne repêche rien.)
    if (this.map.tile(Math.floor(at.x), Math.floor(at.y)) === 'eau') {
      this.items.delete(item.id);
      this.say(`${c.isPlayer ? 'Ton objet' : `L'objet de ${c.name}`} (${itemLabel(item)}) coule au fond de la rivière.`, at);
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
    // Tout ce qui désignait l'ancien étranger reste attaché à lui (et pas au nouveau, qui n'a rien fait) :
    // qui a raconté quoi, à qui sont les objets, les indices, ce qu'on a vu de lui, ce qu'il a reçu.
    for (const c of this.npcs) {
      for (const m of c.memory) if (m.from === 'joueur') m.from = old.id;
      if (c.observed.joueur) { c.observed[old.id] = c.observed.joueur; delete c.observed.joueur; }
      for (const k of Object.keys(c.received)) {
        if (k.includes('joueur')) { c.received[k.replace('joueur', old.id)] = c.received[k]; delete c.received[k]; }
      }
    }
    for (const it of this.items.values()) {
      if (it.owner === 'joueur') it.owner = old.id;
      if (it.givenBy === 'joueur') it.givenBy = old.id;
    }
    for (const k of Object.keys(this.evidence)) {
      if (k.startsWith('joueur:')) { this.evidence[k.replace('joueur:', `${old.id}:`)] = this.evidence[k]; delete this.evidence[k]; }
    }
    // Ce qui ne concerne que l'ancien (mort) : sa recherche, son procès, son parrainage, sa rumeur.
    delete this.wanted.joueur;
    delete this.trials.joueur;
    delete this.resisting.joueur;
    this.sponsor = undefined;
    this.lastRumor = undefined;
    // Le carnet repart de zéro (le nouveau ne connaît personne) ; les secrets et les hauts faits restent :
    // ce sont ceux du joueur, pas du personnage.
    const kept = { secrets: this.notebook.secrets, feats: this.notebook.feats, featsScan: this.notebook.featsScan };
    this.notebook = { ...emptyNotebook(), ...kept };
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

  /**
   * Sauvegarde : tout l'état du monde, d'un bloc. Chaque nouveau champ de World est sauvegardé
   * automatiquement ; seuls les champs de TRANSIENT (calculés ou propres à l'affichage) sont ignorés.
   */
  snapshot(): string {
    const o: Record<string, unknown> = { t: this.clock.t };
    for (const k of Object.keys(this)) if (!TRANSIENT.has(k)) o[k] = (this as unknown as Record<string, unknown>)[k];
    return JSON.stringify(o, (_k, v) =>
      v instanceof Map ? { __map: [...v] } : v instanceof Set ? { __set: [...v] } : v);
  }

  restore(json: string, message = 'Retour au début de la journée.'): void {
    const o = JSON.parse(json, (_k, v) =>
      v && typeof v === 'object' && '__map' in v ? new Map(v.__map) : v && typeof v === 'object' && '__set' in v ? new Set(v.__set) : v);
    this.clock.t = o.t;
    for (const k of Object.keys(o)) if (k !== 't') (this as unknown as Record<string, unknown>)[k] = o[k];
    this.player = this.characters.find((c) => c.isPlayer)!;
    this.playerPrompt = undefined;
    this.spotOwners.clear();
    for (const c of this.npcs) c.brain.activityKey = '';
    this.say(message);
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
        // Déjà sur le seuil (même en partie) : on peut finir de passer, la porte ne se referme pas sur nous.
        const onDoor = Math.abs(who.pos.x - (tx + 0.5)) < 0.5 + r && Math.abs(who.pos.y - (ty + 0.5)) < 0.5 + r;
        if (b && !onDoor && !inBuilding(b, who.pos) && !doorOpen(b, this.characters, this.clock.hour, this.clock.t)) {
          // Une fois de temps en temps, on le dit (sinon le joueur croit à un mur).
          if (this.clock.t - this.doorMsgAt > 5) {
            this.doorMsgAt = this.clock.t;
            this.say(this.clock.hour >= 22 || this.clock.hour < 6
              ? 'C\'est fermé : la nuit, tout le monde a verrouillé sa porte.'
              : 'C\'est fermé. Personne d\'éveillé n\'est là pour t\'ouvrir.');
          }
          return false;
        }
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
  wakeSleepersNear(p: Vec): Character[] {
    const b = this.buildingAt(p);
    const woken: Character[] = [];
    for (const c of this.npcs) {
      if (!c.alive || c.brain.awake || !c.brain.activityLabel.startsWith('dort')) continue;
      if (distance(c.pos, p) > TUNING.reveilVol) continue;
      // Seulement dans la même pièce (un bruit dehors ne réveille pas ceux qui dorment dans une maison, et inversement).
      if (b !== this.buildingAt(c.pos)) continue;
      c.brain.awake = true;
      const dx = p.x - c.pos.x, dy = p.y - c.pos.y;
      c.facing = Math.abs(dx) > Math.abs(dy) ? { x: Math.sign(dx) || 1, y: 0 } : { x: 0, y: Math.sign(dy) || 1 };
      woken.push(c);
    }
    return woken;
  }
}
