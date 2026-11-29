// Calcoli per la scheda dell'impianto. Nessuna dipendenza da Home Assistant né dal DOM.

export interface BoilerModel {
  /** litri del serbatoio */
  volume: number;
  /** quota di volume rappresentata dalla sonda alta (0..1) */
  topShare: number;
  /** temperatura dell'acqua di rete, °C */
  mainsTemp: number;
  /** litri per doccia */
  showerVolume: number;
  /** temperatura della doccia, °C */
  showerTemp: number;
  /**
   * Accumulo con serpentina sanitaria (CLESS): l'acqua esce dalla serpentina piu' fredda dell'accumulo, quindi una zona conta solo
   * da questa temperatura in su e l'energia si conta sopra di essa (non fino all'acqua di rete). Assente = boiler a serbatoio.
   */
  coilMin?: number | null;
}

export const DEFAULT_MODEL: BoilerModel = {
  volume: 190,
  topShare: 0.5,
  mainsTemp: 15,
  showerVolume: 40,
  showerTemp: 38,
};

/**
 * Stima delle docce disponibili.
 * Il serbatoio è diviso in due zone: la parte alta (quota `topShare`) alla temperatura della sonda alta,
 * il resto a quella della sonda bassa. Ogni zona sopra la temperatura della doccia fornisce
 * litri_a_temperatura_doccia = volume_zona * (T - T_rete) / (T_doccia - T_rete).
 * Le zone più fredde della doccia non contano.
 */
export function showersEstimate(top: number | null, bottom: number | null, m: BoilerModel): number | null {
  if (top === null) return null;
  const span = m.showerTemp - m.mainsTemp;
  if (span <= 0 || m.showerVolume <= 0) return null;
  const zones: [number, number | null][] = [
    [m.volume * m.topShare, top],
    [m.volume * (1 - m.topShare), bottom ?? top],
  ];
  const floor = m.coilMin ?? null;
  let liters = 0;
  for (const [v, t] of zones) {
    if (t === null) continue;
    if (floor !== null) {
      if (t >= Math.max(floor, m.showerTemp)) liters += (v * (t - floor)) / span;
    } else if (t >= m.showerTemp) liters += (v * (t - m.mainsTemp)) / span;
  }
  return Math.floor(liters / m.showerVolume);
}

/**
 * Docce con l'accumulo CLESS: quattro zone di volume uguale, una per sonda (S3 in alto, S. BOILER, b, c in basso).
 * Ogni zona fornisce energia sopra la temperatura minima `coilMin` (sotto, la serpentina sanitaria non riesce piu' a
 * prelevare calore): litri a temperatura doccia = volume zona x (T - T minima) / (T doccia - T rete).
 * Tarato il 19/11/2026 su una doccia (le sonde b e c scendono di 5-8 K, S3 e S2 quasi niente) e su una vasca da circa 55 L
 * (S3 -1,7, S. BOILER -5,5 K): il calore si preleva dalle zone piu' calde. Una sonda mancante prende la media delle altre.
 */
export const CLESS_ZONE_MIN = 43;

export function showersFromZones(temps: (number | null)[], m: BoilerModel): number | null {
  const known = temps.filter((t): t is number => t !== null && Number.isFinite(t));
  if (!known.length) return null;
  const span = m.showerTemp - m.mainsTemp;
  if (span <= 0 || m.showerVolume <= 0) return null;
  const mean = known.reduce((s, t) => s + t, 0) / known.length;
  const floor = m.coilMin ?? CLESS_ZONE_MIN;
  const vol = m.volume / temps.length;
  let liters = 0;
  for (const t of temps) {
    const v = t !== null && Number.isFinite(t) ? t : mean;
    if (v > floor) liters += (vol * (v - floor)) / span;
  }
  return Math.floor(liters / m.showerVolume);
}

/** Aspetto della stufa in base allo stato letto dalla Polygon. */
export type StoveLook = "off" | "wait" | "start" | "work" | "standby" | "stopping";

export function stoveLook(state: string | undefined): StoveLook {
  const s = (state ?? "").trim().toUpperCase();
  if (["WORK", "LAVORO", "WORKING"].includes(s)) return "work";
  if (["START", "AVVIO", "ACCENSIONE", "IGNITION"].includes(s)) return "start";
  if (["WAIT", "ATTESA", "PRE-START"].includes(s)) return "wait";
  if (["STAND BY", "STANDBY", "STAND-BY"].includes(s)) return "standby";
  if (["STOP", "SPEGNIMENTO", "CLEANING", "PULIZIA"].includes(s)) return "stopping";
  return "off";
}

const COLOR_STOPS: [number, [number, number, number]][] = [
  [15, [59, 130, 246]], // blu
  [30, [147, 197, 253]], // azzurro chiaro
  [42, [252, 211, 77]], // giallo
  [55, [249, 115, 22]], // arancione
  [65, [239, 68, 68]], // rosso
];

/** Colore da blu (freddo) a rosso (caldo) per una temperatura dell'acqua, senza passare dal verde. */
export function tempColor(t: number | null): string {
  if (t === null || Number.isNaN(t)) return "#94a3b8";
  const first = COLOR_STOPS[0];
  const last = COLOR_STOPS[COLOR_STOPS.length - 1];
  let rgb = t <= first[0] ? first[1] : last[1];
  if (t > first[0] && t < last[0]) {
    for (let i = 1; i < COLOR_STOPS.length; i++) {
      const [t1, c1] = COLOR_STOPS[i];
      if (t <= t1) {
        const [t0, c0] = COLOR_STOPS[i - 1];
        const k = (t - t0) / (t1 - t0);
        rgb = [0, 1, 2].map((j) => Math.round(c0[j] + (c1[j] - c0[j]) * k)) as [number, number, number];
        break;
      }
    }
  }
  return `rgb(${rgb[0]}, ${rgb[1]}, ${rgb[2]})`;
}

/** Numero con virgola decimale all'italiana. */
export function fmt(n: number | null | undefined, decimals = 0): string {
  if (n === null || n === undefined || Number.isNaN(n)) return "–";
  return n.toLocaleString("it-IT", { minimumFractionDigits: decimals, maximumFractionDigits: decimals });
}

/** Numero da uno stato testuale di entità; null se non numerico. */
export function toNumber(state: string | undefined | null): number | null {
  if (state === undefined || state === null || state === "" || state === "unknown" || state === "unavailable") return null;
  const n = Number(state);
  return Number.isFinite(n) ? n : null;
}

/** Stati del sensore "accensione rapida" (sensor.caldaia_accensione_rapida_stato). */
export type BoostState =
  | "pronta"
  | "attiva"
  | "non_serve"
  | "puffer_caldo"
  | "accesa"
  | "in_attesa"
  | "in_arresto"
  | "allarme"
  | "limite"
  | "non_disponibile";

export interface BoostButtonModel {
  label: string;
  sub: string;
  /** go = accende, cancel = annulla l'accensione in corso, none = non cliccabile */
  action: "go" | "cancel" | "none";
}

const BOOST_LABEL: Record<BoostState, [string, string]> = {
  pronta: ["Avvia caldaia", ""],
  attiva: ["Annulla", "accensione in corso"],
  non_serve: ["Non serve", "acqua già calda"],
  puffer_caldo: ["Puffer caldo", "il calore c'è già"],
  accesa: ["Già accesa", "in accensione o al lavoro"],
  in_attesa: ["In attesa", "ECO STOP: riparte da sola"],
  in_arresto: ["In spegnimento", "riprova tra poco"],
  allarme: ["Allarme", "caldaia bloccata"],
  limite: ["Limite di oggi", "accensioni rapide"],
  non_disponibile: ["Non disponibile", "mancano dati"],
};

/** Testo e comportamento del pulsante in base allo stato; `armed` = primo tocco fatto, serve la conferma. */
export function boostButton(state: string | undefined, armed: boolean): BoostButtonModel {
  const key = (state && state in BOOST_LABEL ? state : "non_disponibile") as BoostState;
  const [label, sub] = BOOST_LABEL[key];
  if (key === "pronta") return armed ? { label: "Conferma?", sub: "tocca ancora", action: "go" } : { label, sub, action: "go" };
  if (key === "attiva") return armed ? { label: "Conferma?", sub: "annulla e spegni", action: "cancel" } : { label, sub, action: "cancel" };
  return { label, sub, action: "none" };
}

/** Testo dei minuti stimati: 0 = non occorre scaldare. */
export function etaText(minutes: number | null): string {
  if (minutes === null) return "–";
  return `${Math.round(minutes)} min`;
}

/** Stato del pellet ricavato dai segnali della caldaia (null = segnale non disponibile). */
export type PelletKey = "ok" | "riserva" | "vuoto" | "aperto" | "nd";

export interface PelletStatus {
  key: PelletKey;
  label: string;
}

/**
 * Priorità: pellet vuoto, riserva (sta per finire), serbatoio aperto, altrimenti ok.
 * Se nessun segnale è disponibile lo stato è "nd".
 */
export function pelletStatus(reserve: boolean | null, empty: boolean | null, open: boolean | null): PelletStatus {
  if (empty) return { key: "vuoto", label: "Vuoto" };
  if (reserve) return { key: "riserva", label: "In riserva" };
  if (open) return { key: "aperto", label: "Aperto" };
  if (reserve === null && empty === null && open === null) return { key: "nd", label: "–" };
  return { key: "ok", label: "OK" };
}

/** Stato delle pompe sullo schema: in marcia (con i watt), bloccata dalla regola di Home Assistant, ferma. */
export type PumpKey = "running" | "blocked" | "idle";

export interface PumpPill {
  key: PumpKey;
  label: string;
}

/** Sotto questa potenza il valore non si mostra (a riposo l'Elios assorbe circa 1 W). */
const MIN_SHOWN_W = 5;

function pumpWatts(w: number | null): string {
  return w !== null && w >= MIN_SHOWN_W ? ` · ${Math.round(w)} W` : "";
}

/**
 * Pompa di integrazione. "Bloccata" solo quando il blocco automatico è acceso, la regola lo chiede
 * (puffer non abbastanza caldo) e l'Elios sta chiamando la pompa: in quel caso la pompa è ferma per scelta.
 */
export function integrationPumpPill(
  running: boolean | null,
  called: boolean | null,
  blockEnabled: boolean | null,
  blockWanted: boolean | null,
  watts: number | null,
): PumpPill {
  if (blockEnabled === true && blockWanted === true && called === true) return { key: "blocked", label: "integrazione bloccata" };
  if (running === true) return { key: "running", label: `integrazione${pumpWatts(watts)}` };
  return { key: "idle", label: "integrazione" };
}

/** Circolatore della caldaia (sensore con testo ON/OFF): in marcia se non e' OFF, null se il sensore manca o non risponde. */
export function stovePumpRunning(state: string | undefined | null): boolean | null {
  if (state === undefined || state === null) return null;
  const s = state.trim();
  if (s === "" || s === "unknown" || s === "unavailable") return null;
  return s.toUpperCase() !== "OFF";
}

/** Pompa del collettore solare (i watt sono quelli letti sull'alimentazione dell'Elios). */
export function collectorPumpPill(running: boolean | null, watts: number | null): PumpPill {
  if (running === true) return { key: "running", label: `collettore${pumpWatts(watts)}` };
  return { key: "idle", label: "collettore" };
}

/** Cosa mostra la sagoma del pannello solare. */
export interface PanelModel {
  /** temperatura da mostrare (la sonda del collettore; la misurata in ingresso solo se manca) */
  value: number | null;
  source: "misurata" | "collettore" | "nd";
  /** descrizione breve sotto il valore */
  caption: string;
  /** massima prevista di oggi, solo se ha senso mostrarla */
  maxPredicted: number | null;
  /** massima gia' raggiunta oggi */
  maxToday: number | null;
}

/**
 * Pannello: si mostra la stima del collettore (ritarata sulle letture reali del display del regolatore, vale sia a
 * pompa ferma sia in marcia). La temperatura misurata in ingresso alla serpentina e' il fluido dopo i tubi, circa 6-7 gradi
 * sotto il collettore: resta sui tubi e si usa come valore solo se la stima manca. La massima prevista non scende mai
 * sotto quella gia' raggiunta oggi.
 */
export function panelModel(
  pumpOn: boolean | null,
  measured: number | null,
  estimated: number | null,
  maxPredicted: number | null,
  maxToday: number | null,
): PanelModel {
  let value: number | null = null;
  let source: PanelModel["source"] = "nd";
  // dal 29/11/2026 il terzo valore e' la sonda vera del collettore (S1 del regolatore solare), non piu' una stima
  if (estimated !== null) {
    value = estimated;
    source = "collettore";
  } else if (pumpOn === true && measured !== null) {
    value = measured;
    source = "misurata";
  }
  const caption =
    source === "misurata" ? "misurata (ingresso)" : source === "collettore" ? (pumpOn === true ? "collettore · pompa in marcia" : "collettore") : "non disponibile";
  const pred = maxPredicted !== null && maxToday !== null ? Math.max(maxPredicted, maxToday) : maxPredicted;
  return { value, source, caption, maxPredicted: pred, maxToday };
}

/** Colore del pannello: scala dell'acqua fino a 65 °C, poi scurisce verso il rosso profondo fino a 100 °C. */
export function panelColor(t: number | null): string {
  if (t === null || Number.isNaN(t)) return "#94a3b8";
  if (t <= 65) return tempColor(t);
  const k = Math.min(1, (t - 65) / 35);
  const rgb = [239, 68, 68].map((c, i) => Math.round(c + ([127, 29, 29][i] - c) * k));
  return `rgb(${rgb[0]}, ${rgb[1]}, ${rgb[2]})`;
}

/** Stato della stufa a pellet come lo dà l'integrazione stufa_pellet. */
export type StufaKey = "spenta" | "accensione" | "accesa" | "spegnimento" | "non_disponibile";

export const STUFA_LABEL: Record<StufaKey, string> = {
  spenta: "Spenta",
  accensione: "Accensione",
  accesa: "In funzione",
  spegnimento: "Spegnimento",
  non_disponibile: "Non disponibile",
};

export const STUFA_MODE_LABEL: Record<string, string> = {
  programma: "Programma attivo",
  manuale: "Manuale",
  fuori_programma: "Fuori programma",
  timer: "Timer",
};

export function stufaKey(raw: string | undefined): StufaKey {
  return raw === "spenta" || raw === "accensione" || raw === "accesa" || raw === "spegnimento" ? raw : "non_disponibile";
}

export interface StufaButtonModel {
  label: string;
  sub: string;
  /** on/off: comando da dare all'interruttore; none: niente da fare */
  action: "on" | "off" | "none";
}

/**
 * Pulsante di accensione manuale: segue l'interruttore (Shelly) della stufa. Il primo tocco chiede conferma
 * (come l'accensione rapida della caldaia), il secondo esegue.
 */
export function stufaButton(switchOn: boolean | null, armed: boolean): StufaButtonModel {
  if (switchOn === null) return { label: "Interruttore non disponibile", sub: "", action: "none" };
  if (switchOn) return armed ? { label: "Conferma?", sub: "tocca ancora per spegnere", action: "off" } : { label: "Spegni la stufa", sub: "interruttore acceso", action: "off" };
  return armed ? { label: "Conferma?", sub: "tocca ancora per accendere", action: "on" } : { label: "Accendi la stufa", sub: "interruttore spento", action: "on" };
}

/** Da quanto tempo dura lo stato: "7 min", "1 h 35 min", "2 giorni". */
export function sinceText(ms: number | null): string {
  if (ms === null || !Number.isFinite(ms) || ms < 0) return "";
  const min = Math.floor(ms / 60000);
  if (min < 1) return "da meno di 1 min";
  if (min < 60) return `da ${min} min`;
  const h = Math.floor(min / 60);
  if (h < 24) return `da ${h} h ${String(min % 60).padStart(2, "0")} min`;
  const d = Math.floor(h / 24);
  return `da ${d} ${d === 1 ? "giorno" : "giorni"}`;
}

/** Stagione impostata sulla caldaia (registro Estate/Inverno della Polygon). */
export type SeasonKey = "summer" | "winter";

export const SEASON_LABEL: Record<SeasonKey, string> = { summer: "Estate", winter: "Inverno" };

/** Stagione da uno stato di Home Assistant: «summer»/«winter» (anche «Summer», «Estate»…); `null` se manca o non si capisce. */
export function seasonKey(state: string | null | undefined): SeasonKey | null {
  const s = (state ?? "").trim().toLowerCase();
  if (s === "summer" || s === "estate") return "summer";
  if (s === "winter" || s === "inverno") return "winter";
  return null;
}
