# Impianto riscaldamento dashboard

Due schede Lovelace per Home Assistant, pensate per un impianto con **boiler solare**, **puffer** e
**caldaia a pellet Micronova (Nobis Polygon)** letta dall'integrazione
[`aguaiot_hubcasale`](https://github.com/hubcasale/home_assistant_micronova_agua_iot_hubcasale):

| Scheda | Cosa fa |
|---|---|
| `impianto-overview-card` | Il boiler solare con temperatura alta e bassa, acqua in uscita e docce stimate; il puffer; la caldaia con fiamma piccola (accensione) o grande (in lavoro), stato, temperature, pressioni, contatori del giorno e le richieste del sistema di suggerimento. |
| `caldaia-schedule-card` | La programmazione settimanale della caldaia: 4 programmi con orari, giorni e set di temperatura, **vista settimanale a barre**, **avviso di sovrapposizione** e **preset** (feriale, weekend, vacanza…) con un tocco. |

Funzionano sia su tema chiaro che scuro (usano i colori del tema di Home Assistant) e si adattano al telefono.

Nel repository c'è anche la **centralina del locale caldaia** (ESP32-S3 con ESPHome, vedi più sotto): legge il regolatore solare, le sonde dell'impianto e la caldaia in Bluetooth, comanda il consenso della pompa dei termosifoni e funziona anche senza rete e senza Home Assistant.

**Con l'accumulo CLESS** (dalla v0.5.14):

| Schermo largo | Telefono |
|---|---|
| ![Accumulo CLESS, tema chiaro](docs/screenshot-cless-chiaro.png) | ![Accumulo CLESS sul telefono, tema scuro](docs/screenshot-cless-telefono-scuro.png) |

**Con il boiler solare e il puffer** (impianto di prima):

![Tema scuro](docs/screenshot-scuro.png)
![Tema chiaro](docs/screenshot-chiaro.png)

> Gli screenshot vengono dal banco di prova (`dev/index.html`) con dati di esempio.
> Il lunedì P1 e P3 si sovrappongono apposta, per mostrare l'avviso.

## Puffer senza Internet

`sensor.puffer_temperatura_effettiva` (in `ha-packages/caldaia_integrazione_blocco.yaml`) usa la lettura della caldaia finché c'è; se manca da più di 5 minuti usa come riserva il **puffer alto del regolatore solare** (sonda S3 del RESOL CS Plus, `sensor.solare_termico_boiler_alto`), che arriva dalla centralina del locale caldaia e quindi c'è anche senza Internet. L'attributo `fonte` dice quale delle due si sta usando. (Fino al 29/11/2026 la riserva era una sonda ESP32 sul tubo con un modello di accoppiamento.)

## Pannello solare sulla scheda

Sotto il puffer da 50 litri la scheda disegna la sagoma del pannello solare, collegata alla serpentina solare del boiler. Il colore segue la temperatura (come il boiler, poi più scuro oltre i 65 °C).
- **Temperatura mostrata:** la sonda vera del collettore, S1 del regolatore solare letta in VBus dalla centralina (`sensor.solare_collettore`, impostabile come `collector_temp`). La vecchia stima del collettore è stata tolta il 29/11/2026. La temperatura in ingresso alla serpentina (`sensor.solare_termico_solare_serpentina_ingresso`) compare sul tubo, e diventa il valore del pannello solo se manca la sonda del collettore.
- **Sui tubi** compaiono le temperature in ingresso e in uscita della serpentina solare.
- **Massima prevista del giorno** e **massima già raggiunta oggi**: `ha-packages/solare_pannello.yaml`. Il modello usa la previsione oraria di `weather.casale` (nuvolosità, temperatura, umidità), la posizione del sole, l'inclinazione e l'orientamento dei collettori, il modello del collettore già in uso e, nelle prime ore, l'**irraggiamento misurato adesso** (rapporto fra irraggiamento sul piano e cielo sereno, con peso che scende in circa 2 ore). La massima prevista non scende mai sotto quella già raggiunta. È una stima del collettore a pompa ferma: con la pompa in marcia il fluido misurato resta più freddo.
- Entità nuove: `sensor.solare_pannello_temperatura`, `sensor.solare_pannello_massima_prevista`, `sensor.solare_pannello_massima_oggi`, `sensor.solare_previsione_oraria`. Il fattore `input_number.solare_pannello_fattore_sereno` (1,00) calibra l'irraggiamento a cielo sereno.
- **Telefono:** col boiler solare sotto il disegno compare una fascia con il puffer e il pannello, con le scritte più grandi. Col CLESS il pannello resta piccolo, in basso a destra dell'accumulo, anche sul telefono.

## Stima del consumo di pellet

`ha-packages/caldaia_pellet.yaml` stima i chili di pellet bruciati e la scheda li mostra sotto i contatori di oggi (oggi, settimana, mese). È una **stima** da calibrare: la caldaia non comunica i chili. Il modello usa lo stato e la potenza reale:
- **WORK:** consumo interpolato fra i due valori del costruttore (1,63 kg/h al 30 %, 5,6 kg/h al 100 %) in base alla potenza reale (30 % al minimo, 100 % al massimo);
- **STAND BY e STOP:** consumo di mantenimento (0,2 kg/h, ipotesi);
- **ogni accensione** (ingresso in START): 200 g (ipotesi);
- ECO STOP, OFF e WAIT: nessun consumo.

Per tarare: dividi i chili di pellet realmente consumati in un periodo (sacchi aperti e finiti) per la stima dello stesso periodo e inserisci il risultato come fattore di taratura nelle preferenze (sezione «Consumo di pellet», ripiegata). Entità: `sensor.caldaia_pellet_oggi`, `_settimana`, `_mese` (si azzerano da sole), `sensor.caldaia_pellet_stimato_totale`, `sensor.caldaia_pellet_consumo_istantaneo` (kg/h).

Sui dati dal 2 al 6 ottobre 2026 il modello dà circa 2-6 kg al giorno, con poche ore in lavoro e molte accensioni.

## Preferenze dalla scheda dell'impianto

Il pulsante a forma di ingranaggio in alto a destra sulla scheda dell'impianto apre le preferenze, divise in **blocchi per funzione**: *Caldaia a pellet* (temperatura dell'acqua e set boiler), *Accumulo CLESS* e *Gestione dall'accumulo*, *Spegnimento se nessuno è in casa*, *Termostato ambiente* (si apre la finestra dell'integrazione `termostato_riscaldamento`, se è installata) e, sotto «Avanzate», *Consumo di pellet (stima)* e *Misura delle pompe*. Toccando un blocco si aprono le sue impostazioni; la **«i»** accanto a un blocco o a una voce apre una spiegazione con cosa fa, quando serve e, dove c'è, il valore consigliato (niente suggerimenti al passaggio del mouse: pensato per il tablet). Ogni modifica è attiva subito e resta anche dopo un riavvio. Le impostazioni i cui helper non esistono (pacchetto non installato) non compaiono. Per nascondere il pulsante: `settings: false` nella configurazione della scheda.

## Installazione

### HACS (repository personalizzato)

1. HACS → menu a tre punti → **Repository personalizzati** → incolla
   `https://github.com/hubcasale/impianto-riscaldamento-dashboard`, categoria **Dashboard**.
2. Installa **Impianto riscaldamento dashboard**.
3. Aggiungi le schede a una dashboard (vedi `examples/dashboard.yaml`).

### A mano

1. Copia `dist/impianto-riscaldamento-dashboard.js` in `<config>/www/`.
2. Impostazioni → Dashboard → Risorse → aggiungi `/local/impianto-riscaldamento-dashboard.js` come **Modulo JavaScript**.
3. Ricarica la dashboard.

## `impianto-overview-card`

```yaml
type: custom:impianto-overview-card
title: Impianto acqua calda      # facoltativo
```

Senza altro usa questi nomi di entità (cambiali in `entities:` se i tuoi sono diversi):

| Chiave | Entità predefinita | Da dove viene |
|---|---|---|
| `boiler_top` | `sensor.boiler_solare_alto_stimato` | `ha-packages/boiler_solare.yaml` |
| `boiler_bottom` | `sensor.boiler_solare_basso_stimato` | idem |
| `outlet` | *(assente: si usa la sonda alta)* | temperatura dell'acqua in uscita, se la misuri |
| `cless_mode` | `input_boolean.impianto_modo_cless` | pacchetto `impianto_cless` (vedi «Modo CLESS») |
| `solar_power`, `collector_temp` | `sensor.solare_termico_potenza`, `sensor.solare_termico_t_collettore_stimata` | pacchetto solare termico |
| `puffer`, `stove_state`, `stove_water`, `smoke`, `flame`, `power`, `water_pressure`, `brazier_pressure`, `extractor`, `pump`, `alarm` | `sensor.casale_*` | integrazione `aguaiot_hubcasale` |
| `set_boiler`, `set_water` | `number.casale_setpoint_boiler`, `climate.casale_acqua` (attributo `temperature`) | integrazione |
| `pellet_reserve`, `pellet_empty`, `pellet_open` | `binary_sensor.casale_riserva_legna` (riserva: sta per finire), `binary_sensor.casale_pellet_empty` (vuoto), `binary_sensor.casale_pellet_hopper_open` (serbatoio aperto) | integrazione `aguaiot_hubcasale` v1.2.7-hubcasale.4 (gli ultimi due) |
| `integration_pump`, `collector_pump` | `binary_sensor.caldaia_pompa_integrazione_attiva`, `binary_sensor.caldaia_pompa_collettore_attiva` | `ha-packages/caldaia_pompe_centralina.yaml` (dalla potenza della centralina solare) |
| `integration_power`, `collector_power` | `sensor.garage_bs_pompa_integrazione_potenza` (Shelly 1PM), `sensor.garage_centralina_solare_pompe_potenza` (Shelly EM Mini sull'alimentazione dell'Elios) | i watt accanto alle pompe in marcia |
| `integration_call`, `integration_block_enabled`, `integration_block_wanted` | `binary_sensor.garage_bs_pompa_integrazione_ingresso_0`, `input_boolean.caldaia_integrazione_blocco_attivo`, `binary_sensor.caldaia_integrazione_inutile` | `ha-packages/caldaia_integrazione_blocco.yaml`: la scritta arancione «integrazione bloccata» compare quando il blocco è acceso, la regola lo chiede e l'Elios chiama la pompa |
| `starts_today`, `starts_yesterday`, `standby_today`, `work_hours_today` | `sensor.caldaia_*` | `ha-packages/caldaia_suggerimento.yaml` |
| `request_acs`, `request_heating`, `consent` | `binary_sensor.caldaia_richiesta_acs` … | idem |

Il numero di **docce** si calcola con un modello a due zone: la parte alta del serbatoio (quota `top_share`)
è alla temperatura della sonda alta, il resto a quella della sonda bassa; ogni zona sopra la temperatura
della doccia dà `litri × (T − T_rete) / (T_doccia − T_rete)`. Parametri (numero o id di entità):

```yaml
model:
  volume: 190          # litri utili (predefinito: input_number.boiler_solare_volume)
  top_share: 50        # % di volume della zona alta (predefinito: input_number.boiler_solare_peso_alto)
  mains_temp: 15       # °C acqua di rete (predefinito: input_number.boiler_solare_t_rete)
  shower_volume: 40    # litri per doccia
  shower_temp: 38      # °C della doccia
```

Sotto i 560 px di larghezza il disegno del boiler perde il puffer (resta nelle tessere) per restare leggibile.

**Termostato ambiente sotto la caldaia** (`thermostat: false | { entry_id, title }`): se è installata l'integrazione [termostato-riscaldamento](https://github.com/hubcasale/termostato-riscaldamento) la scheda mostra sotto la caldaia il quadrante con la temperatura, l'obiettivo con + e − e le modalità Programma, Manuale, Timer e Spento. Senza l'integrazione non compare niente. Per nasconderlo: `thermostat: false`. La colonna della caldaia mostra quattro valori (puffer, set boiler, set acqua, potenza), i contatori di oggi e le tre richieste (l'interruttore «Evita partenze inutili» sta nelle preferenze, blocco «Salvaguardia accensioni»); fumi, fiamma, pressioni, estrattore, circolatore, accensioni di ieri, allarme e stima del pellet stanno nella finestra **«Altri dati»**; un allarme in corso resta sempre visibile sulla scheda.

**Layout «split» e pellet nel serbatoio (prova)** (`layout: split`, predefinito `classic`): su schermo largo (oltre 1150 px) boiler, caldaia e stufa a pellet stanno in **tre schede alte uguali**, con lo stesso sfondo, bordo e angoli, e il **termostato** occupa la striscia in basso su tre colonne (quadrante | obiettivo e modalita' | stato, calendario e preferenze). Il boiler e' corto (un solo giro per serpentina). Con `stufa: true` e la scheda `stufa-pellet-card` caricata la stufa e' la scheda completa incorporata (senza la scheda resta la sintesi con il pulsante «Scheda completa»). Sotto i 1150 px le schede si impilano (boiler, caldaia, stufa, termostato). La figura della caldaia ha **a sinistra l'armadio del serbatoio** con il disegno del serbatoio (stessa forma di quello vero: parte alta, trapezio e punta) riempito fino ai chili rimasti, con i chili, i giorni di autonomia e lo stato del pellet nella parte libera a destra del serbatoio, e **a destra il corpo della caldaia** con la finestra della fiamma, in alto l'ultimo cambio di stato e in basso lo stato (OFF, WORK, ECO STOP...) e la temperatura dell'acqua. Toccando il serbatoio si apre la finestra **«Pellet nel serbatoio»**: con **«Ho versato dei sacchi»** si aggiungono i sacchi (passo di mezzo sacco) e con **«Ho misurato il livello»** si scrive la quota dalla sommita' in cm. Con **«Ho versato dei sacchi e misurato la quota»** si danno insieme i sacchi, la quota di prima (facoltativa) e quella dopo: imposta il livello dalla quota dopo e mostra l'aumento in chili accanto a sacchi x peso, con la densita' che la geometria richiederebbe (solo se la quota di prima e' misurata), per controllare le misure del serbatoio. Il conteggio e' un riferimento (chili e totale stimato di quel momento) meno il consumo stimato da allora: serve il pacchetto `ha-packages/caldaia_pellet_serbatoio.yaml` (helper `caldaia_pellet_kg_riferimento`, `caldaia_pellet_totale_riferimento`, `caldaia_pellet_sacco_kg`; la prima volta si parte dal livello misurato). Il serbatoio tiene 8 sacchi da 15 kg (120 kg), 2,0 kg per cm nella parte alta; la forma e la tabella sono in `src/hopper-logic.ts`.

**Grafici del pellet** (pulsante «Grafici» in alto a destra del serbatoio): finestra con il periodo a scelta (24 ore, 3, 7, 14, 30 o 90 giorni), le caselle riassuntive (rimasti adesso, consumo medio, consumati e caricati nel periodo, quando finisce), il grafico dei **chili rimasti** con i **caricamenti** (freccia verde, «+15 kg») e le **letture del livello** (punto blu, con lo **scarto** rispetto alla stima in arancione) che si possono accendere e spegnere, il **consumo stimato per giorno** (per ora nel periodo di 24 ore) con la media e, sotto, l'elenco di caricamenti e letture con la **taratura** suggerita per il fattore (consumo reale / stimato). Toccando il grafico si legge il valore in quel momento. I caricamenti e le letture non sono registrati a parte: si riconoscono dai salti del conteggio (il rimasto cala esattamente quanto cresce il totale stimato, quello che non quadra è un evento; un salto vicino a un multiplo di mezzo sacco, o che riempie il serbatoio, è un caricamento), quindi appaiono fin dove arriva lo storico di Home Assistant (di solito 10 giorni); prima si vedono un andamento approssimato e il consumo dalle statistiche a lungo termine. Servono i sensori `sensor.caldaia_pellet_serbatoio` e `sensor.caldaia_pellet_stimato_totale` (pacchetti `caldaia_pellet_serbatoio.yaml` e `caldaia_pellet.yaml`).

**Cosa mostrare (una sola scheda per tutto l'impianto)**: nelle preferenze, blocco **«Pagina → Cosa mostrare»**, quattro interruttori accendono o spengono le sezioni **Boiler solare**, **Caldaia a pellet**, **Stufa a pellet** e **Termostato ambiente**: puoi vederne una sola o tutte. La scelta è **per utente** e resta salvata in Home Assistant (`frontend/set_user_data`, chiave `impianto_riscaldamento_sezioni`), quindi la ritrovi su tutti i tuoi dispositivi; l'ultima sezione rimasta non si può spegnere. Le colonne si adattano alle schede visibili (nel layout classic il boiler lascia tutta la larghezza alle altre). Se la caldaia è nascosta, l'ingranaggio delle preferenze passa in una barra in alto a destra. Gli interruttori compaiono solo per le sezioni disponibili (la stufa serve `stufa: true`, il termostato non dev'essere `thermostat: false`). Per cambiare la scelta di partenza (chi non l'ha mai fatta) c'è `show: [boiler, caldaia, stufa, termostato]` nella configurazione YAML.

**Colore della scheda** (`color`, dall'editor: «Colore della scheda»): lo sfondo della scheda prende una tinta del colore scelto e il bordo lo segue, come un blocco colorato della plancia; i pannelli interni (boiler, caldaia, stufa, termostato, stanze) restano come li disegna il tema. Vale un nome della tavolozza di Home Assistant (`deep-orange`, `blue`, `amber`…) oppure, nello YAML, un colore CSS (`#ff5722`). Senza `color` la scheda resta com'è.

**Preferenze dell'impianto**: l'ingranaggio sta nel titolo della scheda della caldaia, accanto a «Programma» (`settings: false` lo toglie).

**Programmazione della caldaia** (`schedule: false | { prefix, master, status, presets }`, predefinito attivo): nel titolo della scheda della Polygon c'è il pulsante **«Programma»**, che apre in un popup la scheda della programmazione settimanale (`caldaia-schedule-card`) senza passare da altri pop-up o pulsanti della dashboard. Un oggetto passa le opzioni alla scheda della programmazione; `schedule: false` toglie il pulsante.

**Sintesi della stufa a pellet (prova)** (`stufa: true | { entry_id, title }`, predefinito spenta): se è installata l'integrazione [stufa-pellet-monitor](https://github.com/hubcasale/stufa-pellet-monitor), a destra della scheda della caldaia compare una sintesi della stufa: stato e da quanto dura, modo (programma, manuale, timer), potenza, il pulsante di **accensione manuale** dell'interruttore (apre una finestra di conferma) e **«Scheda completa»**, che apre in un popup la scheda `stufa-pellet-card`, aggiornata in tempo reale. Il termostato resta intero sotto. Quando la scheda è più stretta di 1150 px (portatili piccoli, tablet in verticale, telefoni) la sintesi va sotto la caldaia, a tutta larghezza. Senza l'integrazione, o senza `stufa`, non cambia niente.

## `caldaia-schedule-card`

```yaml
type: custom:caldaia-schedule-card
title: Programmazione caldaia     # facoltativo
prefix: casale                    # prefisso delle entità dell'integrazione
hide: [weekly]                    # facoltativo: nasconde "weekly" e/o "presets"
```

Usa le entità create dall'integrazione, per ogni programma N da 1 a 4:
`time.casale_crono_pN_accensione`, `time.casale_crono_pN_spegnimento`,
`number.casale_crono_pN_setpoint_boiler`, `number.casale_crono_pN_setpoint_acqua`,
`switch.casale_crono_pN_<giorno>` (lunedi … domenica) e l'interruttore generale
`switch.casale_cronotermostato_settimanale`.

- **Orari a passi di 10 minuti** (come la caldaia). Spegnimento `00:00` = fino a mezzanotte.
- **Sovrapposizioni**: se due programmi attivi si incrociano nello stesso giorno compare un avviso in alto e la
  fascia è tratteggiata in rosso nella vista settimanale. Fasce che si toccano soltanto non contano; un programma
  che scavalca la mezzanotte occupa anche il giorno dopo.
- **Vista settimanale**: una riga per giorno, con la linea dell'ora attuale.
- Le modifiche sono scritte subito. I campi si attenuano finché la caldaia non conferma (passa dal cloud, può
  servire qualche minuto).

### Preset

Quattro preset predefiniti: *Settimana tipo*, *Feriale*, *Weekend*, *Vacanza*. Toccando un preset la scheda
mostra **che cosa cambierebbe** e chiede conferma; applica solo le differenze. Si possono sostituire:

```yaml
presets:
  - name: Mattina e sera
    icon: mdi:weather-sunset
    description: Dalle 5:30 alle 8 e dalle 17 alle 22:30
    crono: true                 # true/false = attiva/disattiva il cronotermostato; assente = non toccarlo
    programs:
      "1": { on: "05:30", off: "08:00", days: [lun, mar, mer, gio, ven, sab, dom], set_boiler: 45, set_water: 65 }
      "2": { on: "17:00", off: "22:30", days: [lun, mar, mer, gio, ven, sab, dom] }
      "3": null                 # null (o days: []) = programma disattivato
      # "4" non elencato = resta com'è
```

I giorni si scrivono in italiano o inglese, corti o lunghi (`lun`, `mon`, `lunedì`…).

#### Salvare i propri preset

Il pulsante **Salva…** accanto ai preset salva la programmazione attuale (orari, giorni e set di temperatura dei quattro programmi, più lo stato del cronotermostato): scegli quale preset sostituire (anche quelli predefiniti) oppure dai un nome a un preset nuovo. Prima di salvare vedi le righe che verranno memorizzate. I preset salvati compaiono insieme agli altri; per quelli predefiniti sostituiti c'è «Ripristina», per quelli nuovi «Elimina». Si salvano nei dati utente di Home Assistant (`frontend/set_user_data`, chiave `impianto_riscaldamento_presets`), quindi restano dopo gli aggiornamenti e valgono su tutti i dispositivi dello stesso utente. Con `presets:` nella configurazione si sostituiscono i predefiniti, e quelli salvati vengono sopra.

## Pacchetti di Home Assistant e ESPHome

Le schede leggono sensori che qui sono forniti come esempio:

- `ha-packages/boiler_solare.yaml`: temperature stimate alta e bassa (con una correzione provvisoria di accoppiamento rispetto alla centralina
  solare, vedi `docs/MEMORIA.md`), media, stratificazione, energia accumulata e acqua calda equivalente.
- `ha-packages/caldaia_suggerimento.yaml`: suggerimento informativo di accendere o no la caldaia, contatori di
  accensioni e ore in lavoro. **Non comanda niente.**
- `ha-packages/caldaia_tempo_acqua.yaml`: misura quanti minuti servono, dopo un'accensione a freddo, per portare il boiler solare
  alla temperatura d'uso e ne fa la media (ultimi 10 campioni, correggibili a mano).
- `ha-packages/caldaia_pompe_centralina.yaml`: dalla potenza totale della centralina solare (`sensor.garage_centralina_solare_pompe_potenza`) ricava quale pompa gira (ferme sotto 15 W, solo collettore fino a 42 W, solo integrazione tra 42 e 65 W, entrambe da 65 W; soglie modificabili, tarate sulle misure del 5/10/2026) e le ore di funzionamento di oggi.
- `ha-packages/caldaia_accensione_rapida.yaml`: pulsante **Avvia caldaia** per quando serve acqua calda e la Polygon è spenta,
  con spegnimento automatico (vedi sotto) e la stima `sensor.caldaia_acqua_pronta_tra`.
- `esphome/solare-termico.yaml`: la vecchia scheda delle sonde (ESP32 con ADS1115), sostituita dalla centralina il 29/11/2026.
- `esphome/centralina-caldaia.yaml`, `esphome/display-centralina.yaml`, `esphome/components/nobis_ble/`: la centralina del locale caldaia e il suo display (vedi sopra).

## Stanze: temperatura e umidità

Accanto al termostato la scheda dell'impianto mostra la scheda **Stanze**: una colonna per ogni stanza (altezza e colore secondo la temperatura, umidità sotto), la linea tratteggiata dell'obiettivo del termostato e, in alto, tre chip: la stanza più calda, la più fredda e quelle con umidità da 70 % in su. Nel layout `split` (tablet, scheda larga almeno 1150 px) il termostato occupa metà riga e le stanze l'altra metà; sotto quella larghezza stanno una sotto l'altra. Un tocco su una colonna apre i **Grafici** sul gruppo *Stanze*, con temperatura (scala a sinistra) e umidità (a destra) di quella stanza; gli altri sensori si accendono dai pulsanti sopra il grafico.

- Colori della temperatura: da 22 °C in su arancione, sotto 19 °C azzurro, in mezzo verde. Umidità: da 60 % gialla, da 70 % rossa, sotto 40 % azzurra.
- Le stanze di partenza e i loro sensori MQTT: Soggiorno, Cucina, Camera matrimoniale, Camera Matilde, Camera Camilla, Bagno Blu (`sensor.sensore_<stanza>_temperature` e `..._humidity`) e Bagno Verde, che resta un segnaposto finché non esiste il suo sensore. La scheda compare se almeno uno di questi sensori esiste.
- Con la configurazione YAML si cambiano le stanze, il titolo o il termostato dell'obiettivo; `rooms: false` la nasconde:

```yaml
type: custom:impianto-overview-card
layout: split
rooms:
  title: Stanze
  target_entity: climate.termostato
  rooms:
    - { id: studio, name: Studio, short: Studio, temperature: sensor.studio_temperatura, humidity: sensor.studio_umidita }
```

La scheda si può usare anche da sola: `type: custom:impianto-rooms-card` (opzioni `title`, `rooms`, `target_entity`).

## Modo CLESS

Con l'accumulo REQ.A CLESS al posto del boiler solare da 200 L e del puffer da 50 L si accende `input_boolean.impianto_modo_cless` (pacchetto `ha-packages/impianto_cless.yaml`). Da acceso:

- la scheda disegna l'accumulo senza puffer, senza serpentina e pompa di integrazione e senza il pulsante di accensione rapida, e la finestra «Stato» parla della sonda S. BOILER invece del puffer. Il disegno (v0.5.14):
  - **a sinistra**, dall'alto: *Alto (S3)* e *Acqua calda (a)* (la sonda S. BOILER della caldaia, con le docce stimate), ciascuno con il richiamo al suo punto dell'accumulo; poi *b* e *c* del **lato riscaldamento** (`puffer_left_b`, `puffer_left_c`: le sonde della caldaia nei pozzetti di sinistra, vuote finché non vengono montate); sotto i termosifoni il riquadro **Minima (b)** con la soglia «parte sopra 40 °C» (arancione quando il riscaldamento aspetta il puffer); in basso *Basso (S2)*;
  - **a destra**, dall'alto: i pulsanti *Stato* e *Grafici*, le potenze **Solare** e **Riscaldamento** in kW (`solar_power`, `heating_power` = `sensor.termosifoni_potenza`), poi *b* e *c* del **lato caldaia** (`coil_integ_out`, `coil_integ_in`); i tubi della caldaia e, in basso, il pannello solare con la temperatura del collettore sotto il titolo;
  - i richiami di b e c hanno la riga spezzata e i puntini a un quarto della larghezza dell'accumulo, simmetrici rispetto all'asse; una sonda che non manda valori resta con il trattino (lato riscaldamento) o non compare (lato caldaia);
- il modello del serbatoio passa a 510 L (zona alta circa il 45 %), le correzioni delle sonde ESP32 vanno a 0 (da rifare confrontando la sonda alta con la S. BOILER) e le docce si contano sopra i 47 °C (la serpentina sanitaria non raffredda l'accumulo oltre quella soglia): con la cima a 65 °C sono circa 4, non 12 come col conto da boiler a serbatoio;
- la salvaguardia delle partenze inutili, il blocco della pompa di integrazione e la misura del tempo per l'acqua pronta si fermano (la caldaia resta sempre accesa per l'acqua calda);
- se la caldaia resta spenta più di 20 minuti (regolabile) senza programma settimanale e con qualcuno in casa arriva un avviso sul telefono; non viene riaccesa da sola.
- la **gestione dall'accumulo** (pacchetto `ha-packages/caldaia_accumulo.yaml`, interruttore `input_boolean.caldaia_accumulo_attivo`) decide le ripartenze dalla sonda S. BOILER invece che dall'acqua della caldaia: se la caldaia riparte da sola da ECO STOP o STAND BY con S. BOILER a 55 °C o più (`input_number.caldaia_accumulo_t_spegni`) e nessuno chiede calore, la partenza si annulla in fase di accensione (anche se il termostato chiede riscaldamento: i radiatori sono serviti dall'accumulo); spenta così, si riaccende quando S. BOILER scende sotto 53 °C (`..._t_accendi`) o quando la caldaia chiede riscaldamento con l'accumulo sotto la soglia di spegnimento. Non tocca le partenze da OFF (a mano, app, accensione rapida), l'accensione rapida in corso e gli allarmi; in questo caso l'avviso di caldaia spenta non scatta.

Nelle Preferenze, col modo CLESS acceso, il blocco **Gestione dall'accumulo** (interruttore e le due soglie) è accanto a quello dell'accumulo; il campo del setpoint della caldaia diventa «Set boiler (sonda S. BOILER)» con una nota sull'isteresi dell'acqua. I blocchi del vecchio impianto (salvaguardia delle accensioni, richiesta di acqua calda, pompa di integrazione) sono stati tolti dalle preferenze: le loro helper e i pacchetti restano in Home Assistant, ma non si comandano più da qui.

L'interruttore, le correzioni delle due sonde, la soglia delle docce e l'avviso di caldaia spenta stanno nelle **Preferenze impianto → Accumulo CLESS** (l'interruttore è nell'intestazione del blocco). Da spento torna tutto com'era (200 L, 50 %, correzioni +4 e +3 °C). Senza il pacchetto, o con il modo spento, la scheda non cambia.

## Centralina del locale caldaia (ESPHome)

`esphome/centralina-caldaia.yaml` è il firmware della scheda rev D (ESP32-S3, modulo Ethernet W5500, ADS1115, KiCad in `hardware/centralina-locale-caldaia/`). L'idea è una centralina che **funziona da sola** anche se cadono la rete o Home Assistant; Home Assistant ne legge i valori e la usa per i comandi.

- **Regolatore solare** RESOL DeltaSol CS Plus via VBus (componente `vbus` di ESPHome): collettore, puffer basso e alto, ritorno al collettore, velocità della pompa, ore e calore. In Home Assistant queste sonde hanno preso gli id delle vecchie (`sensor.solare_termico_boiler_alto`, `sensor.garage_solare_termico_boiler_basso`, `sensor.solare_termico_solare_serpentina_uscita`) e lo storico continua.
- **Sei sonde NTC 10k** (connettore D-sub 15, colori e posizioni in `docs/riepilogo-collegamenti-centralina.pdf`): ingresso della serpentina solare, pozzetto b (la sonda del consenso), mandata e ritorno dei termosifoni, acqua calda miscelata e fredda alla valvola miscelatrice.
- **Consenso della pompa dei termosifoni**: il relè 1 è collegato su **COM–NC**, quindi a centralina spenta la pompa segue il cronotermostato come prima; la centralina la **blocca** soltanto quando il pozzetto b è sotto 40 °C (libera sopra 42 °C), modo Automatico o Manuale. Il Finder sul filo del cronotermostato dice alla centralina quando c'è chiamata. Il relè 2 (consenso alla caldaia) è montato ma non ancora collegato.
- **Caldaia in Bluetooth diretto** (componente locale `esphome/components/nobis_ble/`, protocollo Micronova del modulo T009): la centralina legge i registri della caldaia ogni 30 s e, con le azioni `nobis_registri` e `nobis_comando`, fa da ponte per l'integrazione `aguaiot_hubcasale` nella modalità «Tramite la centralina» (al posto del proxy Bluetooth). Sensori diagnostici del segnale Bluetooth.
- **Acqua calda**: dalla velocità con cui scende la sonda dell'acqua fredda la centralina riconosce i **prelievi** (`binary_sensor` «Acqua calda: prelievo», con la fredda minima e il calo dell'ultimo prelievo). Riconosce l'inizio, non la fine: la durata non si misura.
- **Termosifoni**: «Termosifoni differenza» (mandata − ritorno) vale solo con la pompa in moto da almeno 3 minuti; la pompa (Ebara EGO W1 25/60-130) ha uno Shelly EM Mini Gen4 in serie (`sensor.pompa_riscaldamento_potenza`, schema `docs/schema-shelly-pompa.svg`) per stimarne la portata e quindi la potenza ceduta ai termosifoni.
- **Display** (`esphome/display-centralina.yaml`, ELEGOO 2,8" con LVGL): riceve una riga di dati in seriale ogni 2 secondi e mostra le pagine Schema, Solare, Caldaia, Impianto e Preferenze; dalla pagina Impianto si comanda il consenso della pompa.
- **Guardiano della rete**: se la rete c'era e manca da 3 minuti la scheda si riavvia (il modulo W5500 può bloccarsi per un disturbo).

## Pulsante «Stato»

Sotto il pulsante di accensione rapida, sul lato sinistro dello schema, c'è il pulsante **Stato** (con una «i»). Apre una finestra con poche righe che dicono che cosa sta succedendo: la caldaia (in lavoro, in ECO STOP con la temperatura del puffer a cui riparte, in accensione, spenta e perché: vacanza, fuori fascia, salvaguardia, assenza), la pompa di integrazione (accesa o ferma e il motivo), il solare, chi è in casa con il conto alla rovescia dello spegnimento per assenza, il tempo per l'acqua calda e gli avvisi di allarme o pellet. La finestra segue gli stati in tempo reale. Si nasconde con `summary: false`. La logica è in `src/summary-logic.ts`.

## Pulsante «Grafici»

Sotto «Stato» c'è il pulsante **Grafici**: apre una finestra con lo storico (letto dal recorder di Home Assistant, nessuna libreria esterna) di quattro gruppi di valori: *Temperature* (puffer, boiler alto e basso, acqua della caldaia, collettore), *Caldaia* (acqua, puffer, fumi e potenza), *Pompa di integrazione* (puffer, boiler, serpentina e potenza della pompa) *AllSky* (irraggiamento orizzontale della stazione, originale e corretto, stimato dalla foto, e copertura nuvolosa), *Irraggiamento* (sul piano dei collettori: stazione, previsione di Open-Meteo, osservato dal satellite, con la nuvolosità prevista a destra; il satellite è spostato indietro di 2 ore perché pubblica in ritardo) e *Solare* (collettore, serpentine, potenza), più un *Confronto libero* con tutte le serie.

Col modo CLESS acceso le legende usano per tutte le sonde dell'accumulo la stessa forma dei sensori in Home Assistant (*Puffer alto (S3)*, *Puffer basso (S2)*, *Puffer S. BOILER (caldaia)*, *Puffer generatore (c)*, *Puffer minima riscaldamento (b)*) e il gruppo *Pompa di integrazione* è sostituito dal gruppo *Puffer* con le cinque sonde.

- **Periodo:** 6 ore, 24 ore, 3 o 7 giorni.
- **Sovrapporre:** ogni serie si accende e si spegne dai tasti sopra il grafico; «Confronta con il periodo prima» disegna in tratteggio lo stesso intervallo precedente; «Confronta le forme (0–100 %)» riporta ogni serie al proprio minimo-massimo per sovrapporre grandezze diverse (nel confronto libero è sempre attivo).
- **Leggere i valori:** passando il mouse o il dito sul grafico compare la linea del cursore con i valori di tutte le serie (e quelli del periodo prima); sotto, la tabella con valore al cursore (o attuale), minimo, media e massimo.
- **Stato della caldaia:** una fascia colorata sotto il grafico (in lavoro, accensione, ECO STOP, spenta) per capire perché le temperature cambiano.

Si nasconde con `charts: false`. La logica (campionamento, scale, assi) è in `src/charts-logic.ts`, il disegno in `src/charts-dialog.ts`.

## AllSky: copertura nuvolosa e irraggiamento dalla foto

`ha-packages/solare_allsky.yaml` e la cartella `allsky/` (`allsky_clouds.py`, `allsky_config.json`, `obst_mask.png`, `solpos.py`, da copiare in `/config/allsky/`). Ogni 3 minuti di giorno lo script scarica l'ultima immagine dal web server dell'allsky (`image_url` in `allsky_config.json`), esclude con una maschera gli ostacoli fissi (edifici, alberi, antenne), classifica il cielo in **sereno / velato / coperto** dal colore e guarda il **disco del sole e l'alone** intorno, da cui stima la trasmissione dell'irraggiamento rispetto al cielo sereno. Gira come processo separato (`command_line`, con le coordinate di `zone.home`) e non da' nessun valore di notte, con il sole sotto gli 8 gradi o con la foto vecchia di piu' di 15 minuti.

Sensori: `sensor.allsky_analisi` (stato e attributi), `sensor.allsky_copertura_equivalente` (%), `binary_sensor.allsky_sole_libero`, `sensor.allsky_irraggiamento_stimato` (W/m², orizzontale) e `sensor.irraggiamento_stazione_corretto`.

**Taratura (12/10/2026):** geometria dell'obiettivo (centro 999, 750, raggio 665 px su 2000 px, rotazione 14°) verificata sul sole in foto serene; sulle 399 foto di 8 giorni il modello spiega il 62 % della variabilita' del rapporto irraggiamento reale / cielo sereno (convalida un-giorno-alla-volta, errore tipico 0,11). La stazione (BH1750 lux / 120) legge circa il 54 % dell'irraggiamento osservato dal satellite: `input_number.solare_fattore_stazione` (1,6) la porta a W/m² realistici nei sensori «corretto» e «stimato»; il sensore originale, che alimenta il modello del collettore e l'irrigazione, non e' stato toccato.

## Orizzonte reale: dove il terreno nasconde il sole

`ha-packages/solare_orizzonte.yaml` e `allsky/horizon_profile.json`. Dalla maschera degli ostacoli dell'allsky si ricava, ogni 3 gradi di azimut, l'elevazione minima con cielo libero (nord, est e ovest-nord-ovest quasi piatti; nel quadrante sud-ovest, 210-250 gradi, il terreno sale a 7-11 gradi). Con il percorso del sole risulta che in autunno e in inverno il sole sparisce 25-60 minuti prima del tramonto astronomico (14/10: 18:20 contro 17:55; 15/02: 17:30 contro 16:30), proprio quando il collettore a ovest rende di piu'.

Sensori: `sensor.sole_orizzonte_profilo` (attributo `profilo`), `sensor.sole_elevazione_orizzonte` (terreno nella direzione del sole) e `binary_sensor.sole_sopra_l_orizzonte`. Interruttore `input_boolean.solare_orizzonte_attivo`: acceso, la **massima prevista del pannello** (`solare_pannello.yaml`) toglie il contributo diretto nelle ore in cui il sole e' dietro il terreno (resta il diffuso) e compaiono `sensor.open_meteo_energia_prevista_oggi_con_orizzonte` e `..._domani_con_orizzonte` (kWh/m²), che sottraggono alla previsione di Open-Meteo la quota diretta (direct/shortwave) di quelle ore. A meta' ottobre l'effetto e' circa -4 % sull'energia del giorno; sulla temperatura massima non cambia perche' il massimo e' a mezzogiorno.

Nella finestra **Stato** la scheda spiega anche il sole: dietro le colline, libero con cielo molto nuvoloso (il collettore lavora a luce diretta anche se la temperatura esterna cala), libero con poche nuvole, coperto (solo luce diffusa) o coperto da una sola nuvola con cielo quasi sereno.

## Spegnimento con nessuno in casa

`ha-packages/caldaia_assenza.yaml`. La presenza viene dai quattro iPhone di iCloud3 (`device_tracker.iphone_camilla/corrado/matilde/roberta`) **e** dal Wi-Fi: nessun iPhone deve risultare connesso a `CASALE2G` (i `device_tracker` del router hanno l'attributo `ssid`). Se una delle due fonti non è disponibile non si considera nessuno fuori. Dopo 60 minuti di assenza (regolabili) la Polygon accesa viene fermata, tranne con termostato che chiede calore, modalità ospiti, accensione rapida, gelo (meno di 5 °C fuori) o caldaia già spenta o in allarme. Al rientro si riaccende solo se un programma è attivo in quel momento. Interruttore: `input_boolean.caldaia_assenza_attiva`; ospiti: `input_boolean.caldaia_assenza_ospiti`.

## Accensione rapida

Sulla scheda panoramica, sotto la sonda alta, ci sono i minuti stimati per avere l'acqua a temperatura d'uso
(0 se lo è già) e il pulsante. Il pulsante apre una **finestra di conferma** («Avviare la caldaia?», con il tempo stimato per l'acqua calda; il focus parte su «Annulla») e il comando parte solo se premi «Avvia»; funziona solo se:
la Polygon è spenta (OFF), non c'è allarme, la sonda alta stimata è sotto la temperatura d'uso (45 °C), il puffer non è
già sopra la soglia (50 °C) e non si è superato il limite di accensioni rapide del giorno (2).

Quando la caldaia ha lavorato e va in **ECO STOP**, viene spenta per non farla riaccendere, a meno che altro la debba
tenere accesa: il termostato dei radiatori che chiama calore o un programma della Polygon attivo in quel momento.
Si spegne quando il puffer scende sotto la soglia (e l'acqua è a temperatura) oppure dopo la durata massima (2 ore).
Lo spegnimento avviene solo in ECO STOP, mai durante START o WORK. Un tocco su **Annulla** interrompe la richiesta.

## Documentazione

- [`docs/MEMORIA.md`](docs/MEMORIA.md): come funziona il sistema, scelte fatte, entità, cose da verificare.
- [`docs/schema-cablaggio.png`](docs/schema-cablaggio.png): schema dei collegamenti dello Shelly 1PM sulla pompa di integrazione (Elios OUT2 come segnale).
- [`docs/funzionamento.png`](docs/funzionamento.png): diagramma di flusso (accensione rapida, spegnimento, salvaguardia, misura dei tempi).
- [`docs/riepilogo-collegamenti-centralina.pdf`](docs/riepilogo-collegamenti-centralina.pdf): collegamenti della centralina (alimentazione, VBus, sonde con i colori dei fili, relè, Finder, display).
- [`docs/schema-impianto-sonde.pdf`](docs/schema-impianto-sonde.pdf): dove stanno le sonde nell'impianto.
- [`docs/schema-shelly-pompa.svg`](docs/schema-shelly-pompa.svg): Shelly in serie sulla pompa dei termosifoni (a monte del cronotermostato).
- `hardware/`: scheda KiCad della centralina, supporti e custodie da stampare (display, relè DIN, scheda VBus).

## Sviluppo

```bash
npm install
npm test            # prove della logica (programmazione, sovrapposizioni, preset, docce, pulsante)
python3 test-ha/test_templates.py   # prove offline dei template Home Assistant dell'accensione rapida
npm run typecheck
npm run build       # dist/impianto-riscaldamento-dashboard.js (da pubblicare nel repository)
npm run build:dev   # dev/bundle.js, poi apri dev/index.html nel browser
```

`dev/index.html` è un banco di prova con una finta Home Assistant (stati e servizi simulati):
`?tema=chiaro|scuro`, `?stato=WORK|START|ECO STOP|STAND BY`, `?larghezza=380`.

## Cose da sapere / limiti

- La scrittura dei **giorni** e degli **orari** passa dal cloud Micronova: va provata sulla propria caldaia
  (conviene su un programma libero, con il cronotermostato spento).
- La stima delle **docce** e le temperature "stimate" dipendono dalla taratura delle sonde.
- La scheda dell'impianto ha l'editor visivo (sezioni, pulsanti, stanze, entità); la scheda della programmazione si configura in YAML.

## Licenza

MIT
