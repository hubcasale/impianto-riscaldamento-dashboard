# Impianto riscaldamento dashboard

> [!IMPORTANT]
> **Repository archiviato.**
> - Le **schede** (`impianto-overview-card`, `caldaia-schedule-card`, `impianto-rooms-card`) ora fanno parte del modulo **Riscaldamento** di **[Home Hubcasale](https://github.com/hubcasale/home-hubcasale)**, con gli stessi nomi: le plance non cambiano. Per passare, installa Home Hubcasale, accendi il modulo Riscaldamento, rimuovi questa scheda da HACS e ricarica la pagina. [Guida delle schede](https://github.com/hubcasale/home-hubcasale/blob/main/docs/moduli/impianto-schede.md).
> - Firmware ESPHome, hardware, pacchetti di Home Assistant e documentazione sono stati spostati in un repository privato.
>
> *Archived: the cards are now part of Home Hubcasale (Riscaldamento module).*

Schede Lovelace per Home Assistant e firmware ESPHome per un impianto con **accumulo REQ.A CLESS 600 2S**,
**caldaia a pellet Micronova (Nobis Polygon)**, **solare termico** con regolatore RESOL DeltaSol CS Plus e termosifoni.
La caldaia è letta dall'integrazione [`aguaiot_hubcasale`](https://github.com/hubcasale/home_assistant_micronova_agua_iot_hubcasale).

| Componente | Cosa fa |
|---|---|
| `impianto-overview-card` | L'accumulo in sezione con tutte le sonde, le potenze del solare e del riscaldamento, il pannello solare, la caldaia (fiamma, stato, temperature, contatori, pellet nel serbatoio), il termostato e le stanze. Preferenze, finestre «Stato» e «Grafici». |
| `caldaia-schedule-card` | La programmazione settimanale della caldaia: 4 programmi, **vista settimanale a barre**, **avviso di sovrapposizione** e **preset**. |
| `impianto-rooms-card` | Temperatura e umidità delle stanze (anche dentro la scheda dell'impianto). |
| Centralina del locale caldaia | ESP32-S3 con ESPHome: regolatore solare, sonde, consenso della pompa dei termosifoni, caldaia in Bluetooth, display. Funziona anche senza rete e senza Home Assistant. |

Le schede usano i colori del tema di Home Assistant (chiaro e scuro) e si adattano al telefono e al tablet.

| Schermo largo | Telefono |
|---|---|
| ![Accumulo CLESS, tema chiaro](docs/screenshot-cless-chiaro.png) | ![Accumulo CLESS sul telefono, tema scuro](docs/screenshot-cless-telefono-scuro.png) |

> Le immagini vengono dal banco di prova (`dev/index.html?cless=1`) con dati di esempio.

## Il disegno dell'accumulo

Il modello dell'accumulo (510 L, zona alta circa il 45 %) e l'avviso di caldaia spenta stanno in `ha-packages/impianto_cless.yaml`.

- **A sinistra**, dall'alto: *Alto (S3)* e *Acqua calda (a)* (la sonda S. BOILER della caldaia, con le docce stimate), ciascuno con il richiamo al suo punto dell'accumulo; *b* e *c* del **lato riscaldamento** (`puffer_left_b`, `puffer_left_c`: le sonde della caldaia nei pozzetti di sinistra, con il trattino finché non ci sono); i termosifoni con la pompa; il riquadro **Minima (b)** con la soglia «parte sopra 40 °C» (arancione quando il riscaldamento aspetta che l'accumulo si scaldi); *Basso (S2)*.
- **A destra**, dall'alto: i pulsanti **Stato** e **Grafici**; le potenze **Solare**, **Riscaldamento** e **Acqua calda** in kW (`solar_power`, `heating_power`, `dhw_power`); *b* e *c* del **lato caldaia**; i tubi della caldaia con il flusso quando la sua pompa gira; il pannello solare con la temperatura del collettore, la massima prevista e quella raggiunta oggi.
- I richiami di b e c hanno la riga spezzata e i puntini a un quarto della larghezza dell'accumulo, simmetrici rispetto all'asse.
- Il colore dell'acqua segue le temperature delle sonde; le serpentine si animano quando gira la pompa del solare.
- Le **docce** si contano su quattro zone dell'accumulo, una per sonda: di ogni zona conta il calore sopra la temperatura minima (`input_number.boiler_solare_t_minima_zona`), perché sotto la serpentina sanitaria non riesce più a prelevarlo.

## La caldaia

La colonna della caldaia mostra quattro valori (accumulo, set boiler, set acqua, potenza) e i contatori di oggi (`ha-packages/caldaia_contatori.yaml`); fumi, fiamma, pressioni, estrattore, circolatore, accensioni di ieri, allarme e stima del pellet stanno nella finestra **«Altri dati»**. Un allarme in corso resta sempre visibile; dopo un allarme compare il pulsante **«Ripristina»**, che azzera l'allarme e rimette lo stato di prima con uno script.

La figura della caldaia ha **a sinistra il serbatoio del pellet**, riempito fino ai chili rimasti, con i giorni di autonomia, e **a destra il corpo della caldaia** con la fiamma (piccola in accensione, grande in lavoro), l'ultimo cambio di stato, lo stato e la temperatura dell'acqua. Toccando il serbatoio si apre la finestra **«Pellet nel serbatoio»** («Ho versato dei sacchi», «Ho misurato il livello»); serve `ha-packages/caldaia_pellet_serbatoio.yaml`. Il pulsante **«Grafici»** del serbatoio apre lo storico dei chili rimasti, dei caricamenti, delle letture del livello e del consumo per giorno.

Il pulsante **«Programma»** nel titolo apre la programmazione settimanale (`caldaia-schedule-card`) in un popup; `schedule: false` lo toglie.

**Gestione dall'accumulo** (`ha-packages/caldaia_accumulo.yaml`, interruttore `input_boolean.caldaia_accumulo_attivo`): le ripartenze le decide l'accumulo, letto dalla sonda S. BOILER, invece dell'acqua della caldaia. Se la caldaia riparte da sola da ECO STOP o STAND BY con S. BOILER a 55 °C o più e nessuno chiede calore, la partenza si annulla in fase di accensione; si riaccende quando S. BOILER scende sotto 53 °C o quando il riscaldamento chiede calore con l'accumulo sotto la soglia. Non tocca le partenze da spenta (a mano, app) e gli allarmi.

**Avviso di caldaia spenta**: se resta spenta più di 20 minuti (regolabile) senza programma settimanale e con qualcuno in casa arriva un avviso sul telefono; non viene riaccesa da sola.

**Spegnimento con nessuno in casa** (`ha-packages/caldaia_assenza.yaml`): la presenza viene dai telefoni seguiti da iCloud3 **e** dal Wi-Fi di casa; se una delle due fonti non è disponibile non si considera nessuno fuori. Dopo 60 minuti di assenza (regolabili) la caldaia accesa viene fermata, tranne con il termostato che chiede calore, modalità ospiti, gelo (meno di 5 °C fuori) o caldaia già spenta o in allarme. Al rientro si riaccende solo se un programma è attivo in quel momento.

## Stima del consumo di pellet

`ha-packages/caldaia_pellet.yaml` stima i chili di pellet bruciati e la scheda li mostra sotto i contatori di oggi (oggi, settimana, mese). È una **stima** da calibrare: la caldaia non comunica i chili. Il modello usa lo stato e la potenza reale:
- **WORK:** consumo interpolato fra i due valori del costruttore (1,63 kg/h al 30 %, 5,6 kg/h al 100 %) in base alla potenza reale (30 % al minimo, 100 % al massimo);
- **STAND BY e STOP:** consumo di mantenimento (0,2 kg/h, ipotesi);
- **ogni accensione** (ingresso in START): 200 g (ipotesi);
- ECO STOP, OFF e WAIT: nessun consumo.

Per tarare: dividi i chili di pellet realmente consumati in un periodo (sacchi aperti e finiti) per la stima dello stesso periodo e inserisci il risultato come fattore di taratura nelle preferenze (blocco «Consumo di pellet», sotto «Taratura»). Entità: `sensor.caldaia_pellet_oggi`, `_settimana`, `_mese` (si azzerano da sole), `sensor.caldaia_pellet_stimato_totale`, `sensor.caldaia_pellet_consumo_istantaneo` (kg/h).

Sui dati dal 2 al 6 ottobre 2026 il modello dà circa 2-6 kg al giorno, con poche ore in lavoro e molte accensioni.

## Termostato, stanze, stufa

**Termostato ambiente** (`thermostat: false | { entry_id, title }`): con l'integrazione [impianto-riscaldamento](https://github.com/hubcasale/impianto-riscaldamento) la scheda mostra il quadrante con la temperatura, l'obiettivo con + e − e le modalità Programma, Manuale, Timer e Spento.

### Stanze: temperatura e umidità

Accanto al termostato la scheda dell'impianto mostra la scheda **Stanze**: una colonna per ogni stanza (altezza e colore secondo la temperatura, umidità sotto), la linea tratteggiata dell'obiettivo del termostato e, in alto, tre chip: la stanza più calda, la più fredda e quelle con umidità da 70 % in su. Nel layout `split` (tablet, scheda larga almeno 1150 px) il termostato occupa metà riga e le stanze l'altra metà; sotto quella larghezza stanno una sotto l'altra. Un tocco su una colonna apre i **Grafici** sul gruppo *Stanze*, con temperatura (scala a sinistra) e umidità (a destra) di quella stanza; gli altri sensori si accendono dai pulsanti sopra il grafico.

- Colori della temperatura: da 22 °C in su arancione, sotto 19 °C azzurro, in mezzo verde. Umidità: da 60 % gialla, da 70 % rossa, sotto 40 % azzurra.
- Le stanze di partenza sono quelle di casa nostra (sensori `sensor.sensore_<stanza>_temperature` e `..._humidity`); si cambiano dall'editor o con `rooms:`. La scheda compare se almeno uno dei sensori esiste.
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

**Stufa a pellet** (`stufa: true | { entry_id, title }`): con la stufa dell'integrazione impianto-riscaldamento, accanto alla caldaia compare la sintesi della stufa (stato, modo, potenza, accensione manuale con conferma) e «Scheda completa» la apre in un popup.

**Layout** (`layout: classic | split`): con `split`, su schermo largo (oltre 1150 px) accumulo, caldaia e stufa stanno in tre schede alte uguali e il termostato occupa la striscia in basso; sotto quella larghezza le schede si impilano.

**Editor visivo**: dall'editor della dashboard si scelgono titolo, disposizione, cosa mostrare (`show`: accumulo, caldaia, stufa, termostato, stanze), pulsanti, stanze, colore della scheda (`color`) ed entità dell'impianto (`entities`).

## Preferenze

L'ingranaggio nel titolo della caldaia apre le preferenze, divise in blocchi: *Caldaia a pellet* (temperatura dell'acqua, set boiler, stagione), *Accumulo CLESS* (modo CLESS, docce, avviso di caldaia spenta), *Gestione dall'accumulo*, *Spegnimento se nessuno è in casa*, *Termostato ambiente* e, sotto «Taratura», *Consumo di pellet (stima)* e *Modello del collettore solare*. La **«i»** accanto a un blocco o a una voce spiega cosa fa, quando serve e il valore consigliato (niente suggerimenti al passaggio del mouse: pensato per il tablet). Ogni modifica è attiva subito. Le voci il cui helper non esiste non compaiono. `settings: false` toglie l'ingranaggio.

## Pulsante «Stato»

Apre una finestra con poche righe su cosa sta succedendo: la caldaia (in lavoro, in ECO STOP, in accensione, spenta e perché), il solare, chi è in casa con il conto alla rovescia dello spegnimento per assenza, gli avvisi di allarme o pellet. Segue gli stati in tempo reale. `summary: false` lo toglie. Logica in `src/summary-logic.ts`.

## Pulsante «Grafici»

Lo storico (dal recorder di Home Assistant, nessuna libreria esterna) a gruppi: *Temperature*, *Caldaia*, *Puffer* (le sonde dell'accumulo con i nomi di Home Assistant: *Puffer alto (S3)*, *Puffer basso (S2)*, *Puffer S. BOILER (caldaia)*…), *Acqua calda*, *AllSky*, *Irraggiamento* e *Solare*, più un *Confronto libero*.

- **Periodo:** 6 ore, 24 ore, 3 o 7 giorni.
- **Sovrapporre:** ogni serie si accende e si spegne; «Confronta con il periodo prima» disegna in tratteggio lo stesso intervallo precedente; «Confronta le forme (0–100 %)» riporta ogni serie al proprio minimo-massimo.
- **Leggere i valori:** il cursore mostra i valori di tutte le serie; sotto, valore, minimo, media e massimo.
- **Stato della caldaia:** una fascia colorata sotto il grafico (in lavoro, accensione, ECO STOP, spenta).
- **Acqua calda:** la calda verso le utenze, la fredda dalla rete e la sonda S. BOILER; la fascia sotto il grafico segna i **prelievi** (`dhw_draw`). Sotto, il riepilogo del periodo: numero di prelievi, minuti in tutto, il più lungo, una colonna per giorno e gli ultimi prelievi con durata e calo della fredda (`dhw_drop`). La durata è indicativa. Con `ha-packages/acqua_calda_consumi.yaml` (portata dal flussimetro della casa, contata solo durante il prelievo, e potenza = L/min × 0,06978 × (miscelata − fredda)) compaiono anche la potenza (`dhw_power`) e, per prelievo, per giorno e per periodo, i **litri** e i **kWh** stimati (`dhw_flow`).

`charts: false` lo toglie. Logica in `src/charts-logic.ts`, disegno in `src/charts-dialog.ts`.

## Pannello solare e previsioni

- **Temperatura del collettore:** la sonda S1 del regolatore solare, letta in VBus dalla centralina (`sensor.solare_collettore`).
- **Massima prevista del giorno** e **massima raggiunta oggi** (`ha-packages/solare_pannello.yaml`): previsione oraria di `weather.casale`, posizione del sole, inclinazione e orientamento dei collettori, modello del collettore (`input_number.solare_termico_k` e `_tau`, nelle preferenze) e, nelle prime ore, l'irraggiamento misurato. La massima prevista non scende mai sotto quella già raggiunta.
- **Potenza solare:** per ora stimata dal meteo (`ha-packages/solare_termico.yaml`); passerà al conteggio del calore del regolatore.

## AllSky: copertura nuvolosa e irraggiamento dalla foto

`ha-packages/solare_allsky.yaml` e la cartella `allsky/` (`allsky_clouds.py`, `allsky_config.json`, `obst_mask.png`, `solpos.py`, da copiare in `/config/allsky/`). Ogni 3 minuti di giorno lo script scarica l'ultima immagine dal web server dell'allsky (`image_url` in `allsky_config.json`), esclude con una maschera gli ostacoli fissi (edifici, alberi, antenne), classifica il cielo in **sereno / velato / coperto** dal colore e guarda il **disco del sole e l'alone** intorno, da cui stima la trasmissione dell'irraggiamento rispetto al cielo sereno. Gira come processo separato (`command_line`, con le coordinate di `zone.home`) e non da' nessun valore di notte, con il sole sotto gli 8 gradi o con la foto vecchia di piu' di 15 minuti.

Sensori: `sensor.allsky_analisi` (stato e attributi), `sensor.allsky_copertura_equivalente` (%), `binary_sensor.allsky_sole_libero`, `sensor.allsky_irraggiamento_stimato` (W/m², orizzontale) e `sensor.irraggiamento_stazione_corretto`.

**Taratura (12/10/2026):** geometria dell'obiettivo (centro 999, 750, raggio 665 px su 2000 px, rotazione 14°) verificata sul sole in foto serene; sulle 399 foto di 8 giorni il modello spiega il 62 % della variabilita' del rapporto irraggiamento reale / cielo sereno (convalida un-giorno-alla-volta, errore tipico 0,11). La stazione (BH1750 lux / 120) legge circa il 54 % dell'irraggiamento osservato dal satellite: `input_number.solare_fattore_stazione` (1,6) la porta a W/m² realistici nei sensori «corretto» e «stimato»; il sensore originale, che alimenta il modello del collettore e l'irrigazione, non e' stato toccato.

## Orizzonte reale: dove il terreno nasconde il sole

`ha-packages/solare_orizzonte.yaml` e `allsky/horizon_profile.json`. Dalla maschera degli ostacoli dell'allsky si ricava, ogni 3 gradi di azimut, l'elevazione minima con cielo libero (nord, est e ovest-nord-ovest quasi piatti; nel quadrante sud-ovest, 210-250 gradi, il terreno sale a 7-11 gradi). Con il percorso del sole risulta che in autunno e in inverno il sole sparisce 25-60 minuti prima del tramonto astronomico (14/10: 18:20 contro 17:55; 15/02: 17:30 contro 16:30), proprio quando il collettore a ovest rende di piu'.

Sensori: `sensor.sole_orizzonte_profilo` (attributo `profilo`), `sensor.sole_elevazione_orizzonte` (terreno nella direzione del sole) e `binary_sensor.sole_sopra_l_orizzonte`. Interruttore `input_boolean.solare_orizzonte_attivo`: acceso, la **massima prevista del pannello** (`solare_pannello.yaml`) toglie il contributo diretto nelle ore in cui il sole e' dietro il terreno (resta il diffuso) e compaiono `sensor.open_meteo_energia_prevista_oggi_con_orizzonte` e `..._domani_con_orizzonte` (kWh/m²), che sottraggono alla previsione di Open-Meteo la quota diretta (direct/shortwave) di quelle ore. A meta' ottobre l'effetto e' circa -4 % sull'energia del giorno; sulla temperatura massima non cambia perche' il massimo e' a mezzogiorno.

Nella finestra **Stato** la scheda spiega anche il sole: dietro le colline, libero con cielo molto nuvoloso (il collettore lavora a luce diretta anche se la temperatura esterna cala), libero con poche nuvole, coperto (solo luce diffusa) o coperto da una sola nuvola con cielo quasi sereno.

## Centralina del locale caldaia (ESPHome)

`esphome/centralina-caldaia.yaml` è il firmware della scheda rev D (ESP32-S3, modulo Ethernet W5500, ADS1115; KiCad in `hardware/centralina-locale-caldaia/`). Funziona **da sola** anche se cadono la rete o Home Assistant; Home Assistant ne legge i valori e la usa per i comandi.

- **Regolatore solare** RESOL DeltaSol CS Plus via VBus (componente `vbus` di ESPHome): collettore (S1), puffer basso (S2) e alto (S3), ritorno al collettore (S4), velocità della pompa, ore e calore.
- **Sei sonde NTC 10k** (connettore D-sub 15, colori e posizioni in `docs/riepilogo-collegamenti-centralina.pdf`): ingresso della serpentina solare, pozzetto b (la sonda del consenso), mandata e ritorno dei termosifoni, acqua calda miscelata e fredda alla valvola miscelatrice.
- **Consenso della pompa dei termosifoni**: il relè 1 è collegato su **COM–NC**, quindi a centralina spenta la pompa segue il cronotermostato; la centralina la **blocca** soltanto quando il pozzetto b è sotto 40 °C (libera sopra 42 °C), in modo Automatico o Manuale. Un relè Finder sul filo del cronotermostato le dice quando c'è chiamata. Il relè 2 (consenso alla caldaia) è montato ma non ancora collegato.
- **Caldaia in Bluetooth diretto** (componente `esphome/components/nobis_ble/`, protocollo Micronova del modulo T009): legge i registri della caldaia ogni 30 s e, con le azioni `nobis_registri` e `nobis_comando`, fa da ponte per l'integrazione `aguaiot_hubcasale` nella modalità «Tramite la centralina».
- **Acqua calda**: dalla velocità con cui scende la sonda dell'acqua fredda riconosce i **prelievi** («Acqua calda: prelievo», con la fredda minima e il calo dell'ultimo prelievo). Il prelievo si chiude dopo 90 secondi senza altri cali, quindi la durata è indicativa.
- **Termosifoni**: «Termosifoni differenza» (mandata − ritorno) vale solo con la pompa in moto da almeno 3 minuti. La pompa (Ebara EGO W1 25/60-130) ha uno Shelly EM Mini Gen4 in serie (`sensor.pompa_riscaldamento_potenza`, schema `docs/schema-shelly-pompa.svg`) per stimarne la portata e quindi la potenza ceduta ai termosifoni.
- **Display** (`esphome/display-centralina.yaml`, ELEGOO 2,8" con LVGL): riceve una riga di dati in seriale ogni 2 secondi e mostra le pagine Schema, Solare, Caldaia, Impianto, Pellet e Preferenze; dalla pagina Impianto si comanda il consenso della pompa, dalla pagina Pellet si registrano i sacchi versati e la quota misurata nel serbatoio (la centralina li passa a Home Assistant con l'evento `esphome.centralina_pellet`, gestito da `caldaia_pellet_serbatoio.yaml`).
- **Guardiano della rete**: se la rete c'era e manca da 3 minuti la scheda si riavvia (il modulo W5500 può bloccarsi per un disturbo).

## Pacchetti di Home Assistant

In `ha-packages/`, da copiare in `/config/packages/`:

| Pacchetto | Cosa fa |
|---|---|
| `impianto_cless.yaml` | modo CLESS, modello dell'accumulo (510 L), avviso di caldaia spenta |
| `boiler_solare.yaml` | temperature alta e bassa dell'accumulo, energia, docce disponibili |
| `puffer_effettiva.yaml` | `sensor.puffer_temperatura_effettiva`: S. BOILER della caldaia, con riserva dal regolatore solare senza Internet |
| `caldaia_accumulo.yaml` | gestione delle ripartenze dall'accumulo |
| `caldaia_contatori.yaml` | accensioni, STAND BY e ore in lavoro di oggi; richiesta di riscaldamento; programma settimanale attivo adesso |
| `caldaia_assenza.yaml` | spegnimento con nessuno in casa |
| `caldaia_pellet.yaml`, `caldaia_pellet_serbatoio.yaml` | consumo di pellet stimato e pellet nel serbatoio |
| `acqua_calda_consumi.yaml` | portata e potenza dell'acqua calda (litri e kWh con due helper «Integrale» e due contatori giornalieri creati dall'interfaccia) |
| `pompa_solare.yaml` | pompa del collettore accesa o ferma e ore di oggi, dal regolatore solare |
| `solare_termico.yaml`, `solare_pannello.yaml`, `solare_open_meteo.yaml`, `solare_orizzonte.yaml`, `solare_allsky.yaml`, `solare_allsky_allarme.yaml` | potenza solare, pannello, previsioni, orizzonte e cielo |

## Installazione

### HACS (repository personalizzato)

1. HACS → menu a tre punti → **Repository personalizzati** → incolla
   `https://github.com/hubcasale/impianto-riscaldamento-dashboard`, categoria **Dashboard**.
2. Installa **Impianto riscaldamento dashboard**.
3. Aggiungi le schede a una dashboard (vedi `examples/dashboard.yaml`).

Dopo un aggiornamento svuota la cache del browser (sul tablet anche quella di Fully Kiosk).

### A mano

1. Copia `dist/impianto-riscaldamento-dashboard.js` in `<config>/www/`.
2. Impostazioni → Dashboard → Risorse → aggiungi `/local/impianto-riscaldamento-dashboard.js` come **Modulo JavaScript**.

## `impianto-overview-card`

```yaml
type: custom:impianto-overview-card
title: Impianto            # facoltativo
layout: split              # facoltativo: classic | split
```

Le entità di partenza si cambiano dall'editor («Entità dell'impianto») o con `entities:` nello YAML. Le principali:

| Chiave | Entità di partenza | Da dove viene |
|---|---|---|
| `cless_mode` | `input_boolean.impianto_modo_cless` | `impianto_cless.yaml` |
| `boiler_top`, `boiler_bottom` | `sensor.boiler_solare_alto_stimato`, `sensor.boiler_solare_basso_stimato` | `boiler_solare.yaml` (dalle sonde S3 e S2 del regolatore solare) |
| `puffer`, `puffer_effective` | `sensor.casale_temperatura_boiler`, `sensor.puffer_temperatura_effettiva` | integrazione, `puffer_effettiva.yaml` |
| `coil_integ_out`, `coil_integ_in` | pozzetti b e c del lato caldaia | centralina del locale caldaia |
| `puffer_left_b`, `puffer_left_c` | *(vuote)* | sonde della caldaia nei pozzetti del lato riscaldamento |
| `solar_power`, `heating_power` | `sensor.solare_termico_potenza`, `sensor.termosifoni_potenza` | `solare_termico.yaml`; potenza dei termosifoni |
| `collector_temp`, `collector_pump` | `sensor.solare_collettore`, `binary_sensor.caldaia_pompa_collettore_attiva` | centralina, `pompa_solare.yaml` |
| `stove_state`, `stove_water`, `smoke`, `flame`, `power`, `water_pressure`, `brazier_pressure`, `extractor`, `pump`, `alarm` | `sensor.casale_*` | integrazione `aguaiot_hubcasale` |
| `set_boiler`, `set_water` | `number.casale_setpoint_boiler`, `climate.casale_acqua` | integrazione |
| `starts_today`, `starts_yesterday`, `standby_today`, `work_hours_today`, `request_heating` | `sensor.caldaia_*`, `binary_sensor.caldaia_richiesta_riscaldamento` | `caldaia_contatori.yaml` |

Opzioni: `settings`, `summary`, `charts`, `schedule`, `thermostat`, `stufa`, `rooms`, `show`, `color` (vedi sopra).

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

## Documentazione

- [`docs/riepilogo-collegamenti-centralina.pdf`](docs/riepilogo-collegamenti-centralina.pdf): collegamenti della centralina (alimentazione, VBus, sonde con i colori dei fili, relè, Finder, display).
- [`docs/schema-impianto-sonde.pdf`](docs/schema-impianto-sonde.pdf): dove stanno le sonde nell'impianto.
- [`docs/schema-shelly-pompa.svg`](docs/schema-shelly-pompa.svg): Shelly in serie sulla pompa dei termosifoni (a monte del cronotermostato).
- `hardware/`: scheda KiCad della centralina, supporti e custodie da stampare (display, relè DIN, scheda VBus).

## Sviluppo

```bash
npm install
npm test            # prove della logica
python3 test-ha/test_templates.py   # prove offline dei template di Home Assistant
npm run typecheck
npm run build       # dist/impianto-riscaldamento-dashboard.js (da pubblicare nel repository)
npm run build:dev   # dev/bundle.js, poi apri dev/index.html?cless=1 nel browser
```

`dev/index.html` è un banco di prova con una finta Home Assistant: `?cless=1`, `?tema=chiaro|scuro`, `?stato=WORK|START|ECO STOP|STAND BY`, `?larghezza=380`.

## Cose da sapere / limiti

- La scrittura dei **giorni** e degli **orari** della programmazione passa dalla caldaia: va provata sulla propria (conviene su un programma libero, con il cronotermostato spento).
- Le **docce** sono una stima: dipendono dalla temperatura minima delle zone e dal volume dell'accumulo.

## Licenza

MIT
