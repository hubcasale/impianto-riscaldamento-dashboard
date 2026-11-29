# Espansione su millefori: 2 sonde Pt1000 + interfaccia VBus (bozza, 21/11/2026)

Scheda a parte (millefori 5 x 7 cm del kit, passo 2,54 mm, fori metallizzati doppia faccia) che si collega alla centralina principale (rev D)
con **5 fili**: I2C (J22) piu' un filo del segnale VBus (J23). Dentro la scatola 150 x 110 x 70 mm la scheda principale occupa quasi tutto
lo spazio (interno circa 130 x 90 mm, scheda 120 x 80): l'espansione va in una **scatolina a parte**, vicino al regolatore solare o alla centralina.

## Versione 1 (adesso): solo interfaccia VBus

Le due Pt1000 restano di riserva: la millefori contiene solo l'interfaccia VBus (J4, R1, D1, PC817, R2) e un connettore a 3 poli verso la scheda principale
(3V3, DATA, GND: bastano 3 fili da 20 cm, per esempio 3V3 e GND dalla J22 e DATA al GPIO41 della J23). Il blocco ADS1115 descritto sotto si aggiunge quando serve.

Componenti in mano: PC817C in DIP-4 a foro passante (due file di piedini a 3 fori, 7,62 mm) e diodi HER208 (raddrizzatore veloce 2 A, DO-15, corpo circa 6,5 x 3,6 mm,
piedini 0,8-0,9 mm) al posto del 1N4148: per la sola protezione dall'inversione dei fili va bene.

Piano dei fori: millefori **4 x 6 cm in orizzontale** (passo 2,54 mm; le 3 x 7 sono finite), colonne da 1 a 19 (sul lato lungo: la 4 x 6 ne ha una ventina) e righe da 1 a 8 (ne ha circa 14). Conta i fori della tua scheda prima di cominciare. Ogni cella e' un foro; le sigle sono:
J+ e J- = morsettiera VBus (+ e -), Ra e Rb = R1 (3,3 k), Dk e Da = D1 HER208 (catodo con la banda, anodo), Gi = foro di giunzione senza componente (rete dell'anodo del LED),
U1-U4 = piedini del PC817 (1 anodo, 2 catodo, 3 emettitore, 4 collettore), Sa e Sb = R2 (4,7 k), 3V / DT / GN = connettore verso la scheda principale.

```
col    1  2  3  4  5  6  7  8  9 10 11 12 13 14 15 16 17 18 19
r3     .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .
r4     .  . J+  .  . Ra  .  . Rb  .  .  .  .  .  .  .  . 3V  .
r5     .  .  .  .  .  .  .  .  . Gi U1  .  . U4  .  .  . DT  .
r6     .  . J-  .  .  .  .  .  .  . U2  .  . U3 Sa  .  . GN  .
r7     .  .  .  .  .  . Dk  .  .  . Da  .  .  . Sb  .  .  .  .
r8     .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .
```

D1 sta **in orizzontale sulla riga 7**, catodo (banda) in (7,7), anodo in (11,7) (4 fori di distanza, 10,16 mm: il corpo da 6,5 mm ci sta). In piedi non c'e' spazio: il corpo e' piu' largo del passo.

Ponticelli sul lato saldature (filo isolato sottile; i fori sono metallizzati, ogni foro e' un'isola):

- VBUS+: J+ (3,4) -> Ra (6,4)
- Anodo del LED: Rb (9,4) -> Gi (10,5); Dk (7,7) -> (7,5) -> Gi (10,5); goccia di stagno tra Gi (10,5) e U1 (11,5)
- VBUS-: J- (3,6) -> (3,8) -> (11,8) -> Da (11,7); goccia di stagno tra Da (11,7) e U2 (11,6)
- 3,3 V: U4 (14,5) -> (14,3) -> (18,3) -> 3V (18,4)
- Segnale: goccia di stagno tra U3 (14,6) e Sa (15,6); Sa (15,6) -> (16,6) -> (16,5) -> DT (18,5)
- Massa: Sb (15,7) -> (18,7) -> GN (18,6)

Note: R1 e' una resistenza da 1/4 W piatta a 3 fori di distanza, R2 in piedi; il PC817 va con il piedino 1
(pallino o tacca) in (11,5): piedini 1 e 2 sulla colonna 11, piedini 4 e 3 sulla colonna 14. La morsettiera da 5,08 mm ha i pin 5,08 mm (2 fori) distanti e il corpo largo circa 10 mm:
lascia libere le colonne 1-5 e le righe 3-7 prima di saldare; se il corpo tocca R1 sposta tutto un foro piu' a destra.
Il lato VBus (colonne 1-11, tranne il PC817 in se') e il lato scheda (colonne 12-19) non hanno altri collegamenti in comune.

## Corrispondenza con le sigle stampate sulla millefori 4 x 6

La scheda ha 14 colonne numerate 01-14 (lato corto) e 20 righe con le lettere A-T (lato lungo). Con la scheda **in verticale** (numeri in alto, 01 a sinistra,
lettere A in alto e T in basso) il piano orizzontale va ruotato di 90 gradi in senso orario: colonna del piano = lettera (1 = A), riga del piano r = numero 15 - r
(riga 1 = 14, riga 7 = 08). Esempio: PC817 piedino 1 (11,5) = K10.

| Pezzo | Piano (colonna, riga) | Sulla scheda |
|---|---|---|
| J4+ (morsettiera +) | (3,4) | C11 |
| J4- (morsettiera -) | (3,6) | C09 |
| R1 lato J4 | (6,4) | F11 |
| R1 lato PC817 | (9,4) | I11 |
| D1 catodo (banda) | (7,7) | G08 |
| D1 anodo | (11,7) | K08 |
| Gi (giunzione) | (10,5) | J10 |
| PC817 piedino 1 (pallino) | (11,5) | K10 |
| PC817 piedino 2 | (11,6) | K09 |
| PC817 piedino 3 | (14,6) | N09 |
| PC817 piedino 4 | (14,5) | N10 |
| R2 lato PC817 | (15,6) | O09 |
| R2 lato massa | (15,7) | O08 |
| J1 3V3 | (18,4) | R11 |
| J1 DATA | (18,5) | R10 |
| J1 GND | (18,6) | R09 |

## Costruita e provata (21/11/2026): interfaccia VBus

Millefori 4 x 6 cm in orizzontale (14 numeri x 20 lettere). Valori reali montati: **R1 = 1,89 kohm** (invece di 3,3 k) e **R2 = 2,4 kohm** (invece di 4,7 k), D1 = HER208 in orizzontale G08-K08,
PC817C (DIP-4) con piedini 1-2 su K10-K09 e piedini 4-3 su N10-N09. Connettore J1 a 3 poli sul bordo destro: **A (in alto) = 3V3, B = DATA, C = GND**.
Morsettiera: vite alta = +, vite bassa = - (la vite alta e' collegata al piedino 1 attraverso R1).

Prove con il tester (ohm sulla scala 2M; a vuoto il tester legge 0,005, usato come riferimento di circuito aperto; la prova diodi di questo tester non e' affidabile):
catodo di D1 con piedino 1: collegati; anodo di D1 con piedino 2: collegati; R1 = 1,89 k; R2 = 2,4 k; vite alta - piedino 1 = 1,89 k; vite bassa - piedino 2: collegate;
vite alta e vite bassa isolate da A, B, C; A isolato da B e da C. **Prova sotto tensione:** 3V3 su A, GND su C, 5 V sul morsetto +, GND sul morsetto -: la tensione su B e' **3,13 V**;
senza il filo dei 5 V e' **0,00 V**. Il circuito funziona.

Con R1 da 1,89 kohm la corrente nel LED sul VBus vero (circa 8 V) sara' circa 3,6 mA: se i pacchetti non arrivano o il regolatore ne risente, rimettere una resistenza piu' grande (3,3 kohm).

Da fare: collegare J1 alla scheda principale (A -> 3V3 e C -> GND dalla J22, B -> GPIO41 della J23), collegare i fili del VBus al regolatore e leggere il log con `logger: VERBOSE`.

## Cosa fa

1. **Due ingressi Pt1000** letti da un secondo ADS1115 (indirizzo 0x49; quello sulla scheda principale e' a 0x48 ed e' tutto occupato dalle NTC).
2. **Interfaccia VBus** isolata con optoaccoppiatore (schema della pagina ESPHome del componente `vbus`), uscita su GPIO41 della J23.

## Schema

```
(1) VBus -> GPIO41
J4(+) --[R1 3,3k]--+--> U2 pin1 (anodo LED PC817)
                   +--[D1 1N4148, banda verso pin1]--+
J4(-) ----------------------------------------------+--> U2 pin2 (catodo)
U2 pin4 (collettore) -> +3V3
U2 pin3 (emettitore) -> DATA -> filo verso GPIO41 della J23
                         +--[R2 4,7k]--> GND

(2) Pt1000 (uguale per A e B)
+3V3 --[R3 2,2k 0,1 %]--+-- A0 (ADS1115) , C1 100 nF verso GND , J2 pin1
                         J2 pin2 -> GND           (sonda Pt1000 tra J2 pin1 e pin2)
+3V3 --[R4 2,2k 0,1 %]--+-- A1 (ADS1115) , C2 100 nF verso GND , J3 pin1
                         J3 pin2 -> GND

(3) Controllo del 3,3 V (elimina l'errore dovuto alla tolleranza del regolatore)
+3V3 --[R5 10k 0,1 %]--+--[R6 10k 0,1 %]-- GND ; nodo -> A2 (ADS1115), C3 100 nF verso GND

ADS1115: VDD=3V3, GND, SDA, SCL dal connettore J1; ADDR -> VDD (indirizzo 0x49); A3 libero.
J1 (5 poli verso la scheda principale): 3V3, GND, SDA, SCL (alla J22), DATA (al GPIO41 della J23).
Condensatori sull'alimentazione dell'ADS: C4 100 nF + C5 10 uF vicino al modulo.
```

## Perche' questi valori

- Pt1000: 1000 ohm a 0 C, 1385 ohm a 100 C, circa 1760 ohm a 200 C. Con riferimento da 2,2 kohm la tensione va da circa 1,03 V (0 C) a 1,47 V (200 C):
  circa 2,4 mV per grado. Con guadagno ADS1115 a ±2,048 V un bit vale 62,5 uV, cioe' circa 0,026 K.
- La resistenza di riferimento e le sonde fanno un partitore dal 3,3 V. La lettura dell'ADS1115 non e' proporzionale al 3,3 V (ha il suo riferimento interno),
  quindi si legge anche meta' del 3,3 V (R5/R6 su A2) e si calcola R = Rref * V / (V3 - V) con V3 = 2 * V(A2). Cosi' la tolleranza dell'alimentazione non conta.
- Restano le tolleranze delle resistenze: 0,1 % per R3, R4, R5, R6 (costano poco) danno meno di 0,5 K di errore; con 1 % l'errore sale a qualche grado
  (accettabile per capire se c'e' richiesta di acqua calda, non per misure di precisione). Misura con il tester i valori reali e scrivili nel codice.
- Autoriscaldamento della Pt1000: circa 1,3 mA e 2 mW, trascurabile.

## Elenco componenti

| Q.ta | Componente | Note |
|---|---|---|
| 1 | millefori 5 x 7 cm | dal kit |
| 1 | modulo ADS1115 a 4 canali (tipo GY-ADS1115) | gia' in possesso (ne hai due); con pin a passo 2,54 mm; ADDR collegato a VDD. Il secondo resta di scorta o si aggiunge con ADDR a SDA (0x4A) per 4 canali in piu' |
| 1 | PC817 (DIP-4) | oppure EL817, LTV-817 |
| 1 | 1N4148 | protezione se i fili VBus sono invertiti |
| 1 | resistenza 3,3 kohm | R1 |
| 1 | resistenza 4,7 kohm | R2 |
| 2 | resistenza 2,2 kohm 0,1 % | R3, R4 |
| 2 | resistenza 10 kohm 0,1 % | R5, R6 |
| 3 | condensatore 100 nF ceramico | C1, C2, C3 (piu' uno per l'alimentazione, C4) |
| 1 | condensatore 10 uF | C5 |
| 3 | morsettiera a vite 2 poli, passo 5,08 mm | J2, J3 (sonde), J4 (VBus) |
| 1 | connettore a 5 poli (pin maschio o JST XH) | J1 |
| | cavo a 5 fili (anche schermato) per il collegamento alla scheda principale | meglio sotto 1-2 m per l'I2C |
| | scatolina in plastica con passacavo | |

## Posizionamento sulla millefori (50 x 70 mm, in verticale)

```
+----------------------------------------------------------+
|  J1 : 3V3  GND  SDA  SCL  DATA    (verso scheda principale) |
|                                                          |
|  [ modulo ADS1115 ]       C4 100nF   C5 10uF              |
|                                                          |
|  R3 2k2   R4 2k2   R5 10k   R6 10k    C1  C2  C3         |
|  [J2 Pt1000 A]    [J3 Pt1000 B]                           |
|                                                          |
|  - - - - - - fascia libera di almeno 8 mm - - - - - - - - |
|                                                          |
|  [J4 VBus]  R1 3k3   D1   [ PC817 ]  R2 4k7               |
+----------------------------------------------------------+
```

Regole: il PC817 sta a cavallo della fascia libera (pin 1 e 2 dal lato VBus, pin 3 e 4 dal lato 3,3 V); sul lato VBus ci sono solo J4, R1, D1 e i pin 1-2;
nessun filo del 3,3 V o della massa passa dal lato VBus. Sui fori metallizzati i collegamenti si fanno con ponticelli di filo sul lato saldature.

## Collegamento alla scheda principale

| Espansione J1 | Scheda principale |
|---|---|
| 3V3 | J22 (3V3) |
| GND | J22 (GND) |
| SDA | J22 (SDA, GPIO8) |
| SCL | J22 (SCL, GPIO9) |
| DATA | J23, GPIO41 (RX del VBus) |

I pull-up I2C da 4,7 kohm sono gia' sulla scheda principale (J22).

## ESPHome

```yaml
uart:
  id: uart_vbus
  rx_pin: GPIO41
  baud_rate: 9600

vbus:
  uart_id: uart_vbus

ads1115:
  - address: 0x49
    id: ads_exp

sensor:
  - platform: vbus
    model: deltasol_cs_plus        # verificare l'indirizzo con logger: VERBOSE
    temperature_1: { name: "Collettore" }
    temperature_2: { name: "Serbatoio solare" }
    pump_speed_1: { name: "Pompa solare" }
  - platform: ads1115
    ads1115_id: ads_exp
    multiplexer: A0_GND
    gain: 2.048
    id: v_pt_a
    update_interval: 1s
    internal: true
  - platform: ads1115
    ads1115_id: ads_exp
    multiplexer: A1_GND
    gain: 2.048
    id: v_pt_b
    update_interval: 1s
    internal: true
  - platform: ads1115
    ads1115_id: ads_exp
    multiplexer: A2_GND
    gain: 2.048
    id: v_meta3v3
    update_interval: 1s
    internal: true
  - platform: template
    name: "Sonda Pt1000 A"
    id: temp_pt_a
    unit_of_measurement: "°C"
    device_class: temperature
    state_class: measurement
    accuracy_decimals: 1
    update_interval: 5s
    lambda: |-
      const float RREF = 2200.0;   // valore misurato con il tester
      float v = id(v_pt_a).state, v3 = 2.0 * id(v_meta3v3).state;
      if (isnan(v) || isnan(v3) || v3 - v < 0.1) return NAN;
      float r = RREF * v / (v3 - v);
      const float A = 3.9083e-3, B = -5.775e-7;
      return (-A + sqrt(A*A - 4*B*(1 - r/1000.0))) / (2*B);
  # la B e' uguale, con v_pt_b e il suo RREF
```

## Prova a banco (prima di collegare le sonde vere)

- Prima prova il modulo ADS1115 da solo (scansione I2C e tensione nota, per esempio un ingresso a GND e uno a 3V3): un modulo difettoso gia' capitato leggeva
  sempre -0,002 V anche con l'ingresso a massa o a 3,3 V (vedi la memoria della scheda solare-termico). Usa quello che passa la prova.

- Al posto della Pt1000 metti una resistenza da 1 kohm (=> circa 0 C), poi 1,1 kohm (circa 26 C) e 1,385 kohm (circa 100 C): devono dare queste temperature.
- VBus: collega i fili al regolatore, `logger: VERBOSE`, cerca nel log l'indirizzo del dispositivo; se non arriva niente scambia i due fili.

## Semplificazione se si compra il CS Plus

Il CS Plus ha 4 ingressi Pt1000 (S1 collettore, S2 serbatoio, **S3 e S4 liberi**) e l'ESPHome `vbus` li espone come `temperature_3` e `temperature_4`.
In quel caso le due Pt1000 extra si collegano ai morsetti S3 e S4 del regolatore e la millefori si riduce alla sola **interfaccia VBus** (J4, R1, D1, PC817, R2):
niente ADS1115. Il blocco ADS1115 serve solo se si sceglie un regolatore senza VBus (per esempio il MISOL) o se servono piu' di due sonde in piu'.
Attenzione: S3 puo' essere usato dalle funzioni opzionali del regolatore (spegnimento di emergenza del serbatoio, termostato): con il sistema 1 e le opzioni
disattivate non fa nulla.

## Montaggio

La scheda va sul tappo della scatola del regolatore solare, a circa 20 cm dalla scatola con l'ESP32: cavo a 5 fili corto, nessun problema per l'I2C.
Tenere la bassa tensione (sonde, VBus, millefori) separata dai morsetti di rete del regolatore (almeno 6-8 mm, fili su percorsi diversi, morsetti di rete coperti).

## Da decidere

- Dove va la scatolina (vicino al regolatore o alla centralina) e quanto e' lungo il cavo a 5 fili.
- A cosa servono le due Pt1000 (per esempio una sul tubo dell'acqua calda).
- Se tenere l'ADS1115 oppure usare due MAX31865 (migliori ma piu' costosi).
