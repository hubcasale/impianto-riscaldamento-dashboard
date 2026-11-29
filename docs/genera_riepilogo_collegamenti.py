#!/usr/bin/env python3
"""Riepilogo dei collegamenti della centralina del locale caldaia (scheda rev D): riepilogo-collegamenti-centralina.pdf

Uso:  python genera_riepilogo_collegamenti.py   (serve matplotlib)
Stato al 27/11/2026: Ethernet, VBus e ADS1115 provati; relè, Finder, sonde e display ancora da collegare/provare.
"""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import FancyBboxPatch, Circle

A4 = (11.69, 8.27)
INK, GRIGIO, FASE, NEUTRO, SEGN, MASSA, V33, OK, ATT = "#1a202c", "#718096", "#c05621", "#2b6cb0", "#2f855a", "#4a5568", "#c53030", "#2f855a", "#b7791f"


def pagina(pdf, titolo, sotto=None):
    fig = plt.figure(figsize=A4)
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 100); ax.set_ylim(0, 70); ax.set_axis_off()
    ax.text(4, 65.5, titolo, fontsize=17, weight="bold", color=INK, va="center")
    if sotto:
        ax.text(4, 62.6, sotto, fontsize=9.5, color=GRIGIO, va="center")
    ax.plot([4, 96], [61, 61], color="#cbd5e0", lw=0.8)
    ax.text(96, 2, f"Centralina locale caldaia - scheda rev D - riepilogo del 27/11/2026 - pag. {pdf.get_pagecount() + 1}", fontsize=7, color=GRIGIO, ha="right")
    return fig, ax


def box(ax, x, y, w, h, testo="", fc="#edf2f7", ec=INK, fs=9, **kw):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.8", fc=fc, ec=ec, lw=1.1))
    if testo:
        ax.text(x + w / 2, y + h / 2, testo, ha="center", va="center", fontsize=fs, color=INK, **kw)


def filo(ax, punti, colore, lw=1.8, ls="-"):
    ax.plot([p[0] for p in punti], [p[1] for p in punti], color=colore, lw=lw, ls=ls, solid_capstyle="round", solid_joinstyle="round")


def nodo(ax, x, y, colore):
    ax.add_patch(Circle((x, y), 0.55, fc=colore, ec=colore))


def tabella(ax, x, y, colonne, righe, larghezze, fs=8.6, h=2.55, intest="#2d3748"):
    cx = x
    for c, w in zip(colonne, larghezze):
        ax.add_patch(plt.Rectangle((cx, y - h), w, h, fc=intest, ec="white", lw=0.6))
        ax.text(cx + 0.7, y - h / 2, c, fontsize=fs, color="white", va="center", weight="bold")
        cx += w
    yy = y - h
    for i, r in enumerate(righe):
        cx = x
        for j, (c, w) in enumerate(zip(r, larghezze)):
            ax.add_patch(plt.Rectangle((cx, yy - h), w, h, fc="#f7fafc" if i % 2 == 0 else "white", ec="#e2e8f0", lw=0.6))
            ax.text(cx + 0.7, yy - h / 2, c, fontsize=fs, color=INK, va="center", weight="bold" if j == 0 else "normal")
            cx += w
        yy -= h
    return yy


def elenco(ax, x, y, righe, fs=9, passo=2.5, colore=INK):
    for r in righe:
        ax.text(x, y, r, fontsize=fs, color=colore, va="top")
        y -= passo * (1 + r.count("\n"))
    return y


with PdfPages(Path(__file__).parent / "riepilogo-collegamenti-centralina.pdf") as pdf:
    # ------------------------------------------------------------------ 1: quadro d'insieme
    fig, ax = pagina(pdf, "Centralina del locale caldaia: chi è collegato a cosa",
                     "La centralina legge e comanda da sola; Home Assistant guarda e comanda da fuori, ma non è necessario al funzionamento.")
    box(ax, 38, 26, 24, 16, "SCHEDA rev D\nESP32-S3\n\nalimentazione 5 V\ndalla morsettiera", fc="#e6fffa", fs=10.5, weight="bold")
    blocchi = [
        (4, 43.5, "Regolatore solare CS Plus\ncollettore, puffer alto e basso", "VBus, 2 fili\n→ schedina opto → pin 41", SEGN),
        (4, 31, "6 sonde NTC 10k\npuffer, solare, acqua calda", "morsettiere J11–J16", SEGN),
        (4, 18.5, "Display sul coperchio", "J21: 5V, GND, TX 15, RX 16", SEGN),
        (4, 6, "Rete (powerline)", "modulo W5500 sul retro", SEGN),
        (74, 43.5, "Cronotermostato Beca\n(in casa)", "Finder 40.52 (bobina 230 V)\n→ contatto pulito → pin 38", ATT),
        (74, 31, "Pompa del riscaldamento", "relè 1 ← pin 40\n(in serie al termostato)", FASE),
        (74, 18.5, "Caldaia Nobis\nmorsetto T.EXT/PUF.L", "relè 2 ← pin 39\n(contatto pulito)", FASE),
        (74, 6, "Caldaia Nobis\n(dati e comandi)", "Bluetooth diretto,\nantenna esterna", ATT),
    ]
    for x, y, nome, come, col in blocchi:
        box(ax, x, y, 22, 9.5, nome, fc="white", fs=9.5, weight="bold")
        sx = x + 22 if x < 50 else x
        dx = 38 if x < 50 else 62
        ym = y + 4.75
        filo(ax, [(sx, ym), (dx, min(max(ym, 28), 40))], col, lw=1.6)
        ax.text((sx + dx) / 2, (ym + min(max(ym, 28), 40)) / 2 + 2.3, come, fontsize=7.6, color=col, ha="center", va="center",
                bbox=dict(fc="white", ec="none", pad=0.6))
    ax.text(50, 57.6, "Provato il 27/11/2026: alimentazione dalla morsettiera, rete via cavo, lettura del CS Plus, convertitore delle sonde.\n"
                    "Da collegare e provare: sonde vere, display, i due relè, il Finder, il Bluetooth diretto con la caldaia.",
            fontsize=9, color=INK, ha="center", va="center")
    pdf.savefig(fig); plt.close(fig)

    # ------------------------------------------------------------------ 2: quadro elettrico
    fig, ax = pagina(pdf, "Quadro elettrico: termostato, Finder, i due relè",
                     "TOGLIERE TENSIONE dal quadro prima di lavorare. Arancione = fase 230 V, blu = neutro, verde = segnali a 3,3 V, grigio = contatto pulito della caldaia.")
    # linee di rete
    filo(ax, [(4, 57), (30, 57)], FASE, 2.4); ax.text(4, 58.3, "FASE dell'impianto (L)", fontsize=8.5, color=FASE)
    filo(ax, [(4, 5.5), (97, 5.5)], NEUTRO, 2.4); ax.text(4, 3.3, "NEUTRO (N)", fontsize=8.5, color=NEUTRO)
    # termostato
    box(ax, 6, 42, 15, 10, "Cronotermostato\nBeca (in casa)\n\ncontatto", fc="#fffaf0", fs=8.6)
    filo(ax, [(13.5, 57), (13.5, 52)], FASE)
    filo(ax, [(21, 47), (60, 47)], FASE)
    ax.text(27, 48.2, "filo che scende dal termostato\n(oggi va alla pompa)", fontsize=7.6, color=FASE)
    nodo(ax, 42, 47, FASE)
    # Finder
    box(ax, 32, 24, 20, 18, "", fc="#fffff0")
    ax.text(42, 36.5, "FINDER 40.52", fontsize=10, weight="bold", ha="center", color=INK)
    ax.text(42, 33.8, "zoccolo 95.05\nbobina 230 V AC", fontsize=7.8, ha="center", va="top", color=GRIGIO)
    filo(ax, [(42, 47), (42, 42)], FASE); ax.text(43, 40.2, "A1", fontsize=8.5, weight="bold")
    filo(ax, [(42, 24), (42, 5.5)], NEUTRO); ax.text(43, 24.8, "A2", fontsize=8.5, weight="bold"); nodo(ax, 42, 5.5, NEUTRO)
    ax.text(51.3, 30.2, "11 (+21)", fontsize=8, weight="bold", ha="right"); ax.text(51.3, 26.2, "14 (+24)", fontsize=8, weight="bold", ha="right")
    filo(ax, [(52, 30), (56.5, 30), (56.5, 16.5), (62, 16.5)], MASSA, 1.5)
    filo(ax, [(52, 26), (54.5, 26), (54.5, 10.5), (62, 10.5)], SEGN, 1.5)
    # relè 1
    box(ax, 60, 41, 17, 12, "", fc="#ebf8ff")
    ax.text(68.5, 50.6, "RELÈ 1 - POMPA", fontsize=9.3, weight="bold", ha="center")
    ax.text(68.5, 45.2, "DC+ ← 3V3   DC− ← GND\nIN ← pin 40", fontsize=7.6, ha="center", va="center", color=SEGN)
    ax.text(60.6, 48.2, "COM", fontsize=8, weight="bold"); ax.text(76.4, 48.2, "NC", fontsize=8, weight="bold", ha="right")
    filo(ax, [(77, 47), (86, 47)], FASE)
    box(ax, 86, 42, 11, 10, "POMPA\nriscalda-\nmento", fc="white", fs=8.6, weight="bold")
    filo(ax, [(91.5, 42), (91.5, 5.5)], NEUTRO); nodo(ax, 91.5, 5.5, NEUTRO)
    # relè 2
    box(ax, 60, 24, 17, 12, "", fc="#ebf8ff")
    ax.text(68.5, 33.6, "RELÈ 2 - CALDAIA", fontsize=9.3, weight="bold", ha="center")
    ax.text(68.5, 28.2, "DC+ ← 3V3   DC− ← GND\nIN ← pin 39", fontsize=7.6, ha="center", va="center", color=SEGN)
    ax.text(76.4, 32.2, "COM", fontsize=8, weight="bold", ha="right"); ax.text(76.4, 25.6, "NC", fontsize=8, weight="bold", ha="right")
    filo(ax, [(77, 32), (84, 32)], MASSA, 1.5); filo(ax, [(77, 26), (84, 26)], MASSA, 1.5)
    box(ax, 84, 23, 13, 12, "CALDAIA\nNOBIS\nT.EXT/PUF.L\n(2 morsetti)", fc="white", fs=8.2, weight="bold")
    # J23
    box(ax, 62, 8, 35, 11, "", fc="#e6fffa")
    ax.text(79.5, 17, "SCHEDA rev D - barretta J23", fontsize=9, weight="bold", ha="center")
    ax.text(63, 16.5, "GND", fontsize=8, weight="bold", va="center"); ax.text(63, 10.5, "38", fontsize=8, weight="bold", va="center")
    ax.text(79.5, 11.6, "3V3 e GND → DC+ e DC− dei due relè\npin 40 → IN relè 1     pin 39 → IN relè 2", fontsize=7.8, ha="center", va="center", color=SEGN)
    elenco(ax, 4, 38, [
        "Finder 40.52 sullo zoccolo:",
        "  A1 ← filo del termostato",
        "  A2 ← neutro",
        "  11 e 21 (ponticellati) → GND",
        "  14 e 24 (ponticellati) → pin 38",
        "I due scambi in parallelo rendono",
        "più sicuro il contatto a 3,3 V.",
        "Sul Finder passa solo il segnale:",
        "la corrente della pompa NO.",
    ], fs=8.2, passo=2.25)
    ax.text(4, 14.5, "Jumper dei moduli relè su H (si eccitano con il pin alto).\nContatti usati: COM e NC, cioè chiusi a riposo.",
            fontsize=8.2, color=INK, va="top")
    pdf.savefig(fig); plt.close(fig)

    # ------------------------------------------------------------------ 3: barretta J23 e schedina
    fig, ax = pagina(pdf, "Barretta unica sulla J23 (10 poli) e distribuzione sulla schedina VBus",
                     "Una sola barretta dalla posizione 1 alla 10: sei fili collegati, quattro posizioni vuote. Leggere le scritte stampate sulla scheda, non contare.")
    nomi = ["3V3", "5V", "GND", "1", "2", "42", "41", "40", "39", "38", "48", "47"]
    usi = {0: ("3,3 V", V33), 2: ("massa", MASSA), 6: ("VBus\nDATA", SEGN), 7: ("relè 1\npompa", FASE), 8: ("relè 2\ncaldaia", FASE), 9: ("termo-\nstato", ATT)}
    for i, n in enumerate(nomi):
        x = 8 + i * 7
        dentro = i < 10
        col = usi[i][1] if i in usi else ("#e2e8f0" if dentro else "white")
        ax.add_patch(plt.Rectangle((x, 46), 6, 6, fc=col if i in usi else col, ec=INK if dentro else "#a0aec0", lw=1.2, ls="-" if dentro else ":"))
        ax.text(x + 3, 49, n, ha="center", va="center", fontsize=11, weight="bold", color="white" if i in usi else GRIGIO)
        ax.text(x + 3, 54, str(i + 1), ha="center", fontsize=8, color=GRIGIO)
        if i in usi:
            ax.text(x + 3, 42.3, usi[i][0], ha="center", va="center", fontsize=8.6, color=usi[i][1], weight="bold")
        elif dentro:
            ax.text(x + 3, 42.8, "vuoto", ha="center", va="center", fontsize=7.8, color=GRIGIO)
    ax.plot([8, 77], [56.3, 56.3], color=INK, lw=1.2); ax.text(42.5, 57.3, "barretta da 10 poli", ha="center", fontsize=9, weight="bold")
    ax.text(85, 42.8, "fuori dalla\nbarretta", ha="center", va="center", fontsize=7.8, color=GRIGIO)
    ax.text(4, 37.5, "Attenzione: la posizione 2 è il 5 V. Deve restare vuota: un filo lì brucia i moduli a 3,3 V.", fontsize=9.5, color=V33, weight="bold")
    y = tabella(ax, 4, 34, ["Filo dalla barretta", "Arriva a", "Poi prosegue verso"],
                [["3V3 (pos. 1)", "schedina VBus, polo A", "DC+ del relè 1 e DC+ del relè 2"],
                 ["GND (pos. 3)", "schedina VBus, polo C", "DC− dei due relè; Finder 11 + 21"],
                 ["41 (pos. 7)", "schedina VBus, polo B (DATA)", "-"],
                 ["40 (pos. 8)", "relè 1 (pompa), morsetto IN", "-"],
                 ["39 (pos. 9)", "relè 2 (caldaia), morsetto IN", "-"],
                 ["38 (pos. 10)", "Finder 14 + 24", "- (resistenza interna dell'ESP32, attivata dal firmware)"]],
                [22, 30, 40])
    elenco(ax, 4, y - 2, [
        "La schedina VBus (millefori) fa da punto di distribuzione: nella metà libera si saldano due file di morsetti, una per il 3V3 e una per la massa.",
        "Facoltativa: una resistenza da 1 kΩ tra il filo del pin 38 e il 3V3, da aggiungere solo se l'ingresso risultasse instabile (lasciare lo spazio).",
        "Così dalla scheda esce un solo fascio e verso il quadro vanno cinque fili: 3V3, GND, pin 40, pin 39, pin 38.",
        "Lettura del pin 38: a massa (Finder chiuso) = il cronotermostato chiama; alto = non chiama.",
        "Sostituire i cavetti Dupont singoli con la barretta crimpata o saldata: i falsi contatti del 26-27/11 venivano da lì.",
    ], fs=8.8, passo=2.3)
    pdf.savefig(fig); plt.close(fig)

    # ------------------------------------------------------------------ 4: resto della scheda
    fig, ax = pagina(pdf, "Gli altri collegamenti della scheda", "Sonde, regolatore solare, display, rete, alimentazione.")
    ax.text(4, 58.5, "Sonde NTC 10k (ogni sonda tra i due morsetti del suo canale, senza polarità)", fontsize=10, weight="bold")
    y = tabella(ax, 4, 57, ["Morsettiera", "Canale", "Sonda", "Dove"],
                [["J11", "ADS1115 A0", "solare ingresso", "tubo di mandata dal collettore"],
                 ["J12", "ADS1115 A1", "puffer b", "pozzetto b (soglia della pompa)"],
                 ["J13", "ADS1115 A2", "solare uscita", "tubo di ritorno al collettore"],
                 ["J14", "ADS1115 A3", "puffer c", "pozzetto c"],
                 ["J15", "pin 4", "ACS miscelata", "valvola termostatica: uscita verso casa"],
                 ["J16", "pin 5", "ACS fredda", "valvola termostatica: ingresso acqua fredda"]],
                [14, 16, 22, 40], fs=8.4, h=2.35)
    ax.text(4, y - 1.6, "Puffer alto e puffer basso non sono più sonde della scheda: li legge il regolatore solare (S3 e S2) e arrivano via VBus.", fontsize=8.4, color=ATT)
    y -= 1.6
    ax.text(4, y - 2.2, "Schedina VBus (regolatore solare CS Plus)", fontsize=10, weight="bold")
    y = tabella(ax, 4, y - 3.7, ["Punto", "Va a", "Nota"],
                [["morsettiera blu, 2 viti", "morsetti «VBus» del CS Plus", "se non arrivano dati, scambiare i due fili"],
                 ["polo A / B / C", "3V3 / pin 41 / GND", "funziona com'è costruita (R1 1,89 kΩ, R2 2,4 kΩ)"]],
                [24, 28, 40], fs=8.4, h=2.35)
    ax.text(4, y - 2.2, "Display (J21, connettore bianco a 4 poli)", fontsize=10, weight="bold")
    y = tabella(ax, 4, y - 3.7, ["Pin di J21", "Segnale", "Sul display"],
                [["1", "5 V", "ingresso 5 V (oppure si alimenta dalla sua USB-C)"],
                 ["2", "GND", "massa"],
                 ["3", "TX (pin 15)", "IO27 del display (connettore «SPI»), NON RXD: il CH340 lo tiene alto"],
                 ["4", "RX (pin 16)", "TX del display"]],
                [14, 20, 58], fs=8.4, h=2.35)
    ax.text(4, y - 2.2, "Rete e alimentazione", fontsize=10, weight="bold")
    elenco(ax, 4, y - 4, [
        "Modulo di rete W5500: innestato DA DIETRO la scheda (l'impronta è specchiata: da sopra fa corto). Pin 12, 11, 13, 10, 14, 17.",
        "Alimentazione: 5 V (almeno 2 A) sulla morsettiera «+5V / GND». Alimenta ESP32, modulo di rete, schedina, relè e display.",
        "Antenna esterna del Bluetooth: sul connettorino u.FL del modulo ESP32.",
    ], fs=8.8, passo=2.5)
    pdf.savefig(fig); plt.close(fig)

    # ------------------------------------------------------------------ 5: pin, comportamento, controlli
    fig, ax = pagina(pdf, "Pin dell'ESP32, comportamento in caso di guasto, controlli", None)
    ax.text(4, 58.5, "Tutti i pin usati", fontsize=10, weight="bold")
    y = tabella(ax, 4, 57, ["Pin", "Funzione", "Connettore"],
                [["4, 5", "sonde ACS miscelata e ACS fredda (ingressi analogici)", "J15, J16"],
                 ["8, 9", "I2C: convertitore ADS1115 (sonde A0–A3)", "sulla scheda / J22"],
                 ["10, 11, 12, 13, 14, 17", "rete W5500 (CS, MOSI, SCLK, MISO, INT, RST)", "J20 / J24"],
                 ["15, 16", "seriale verso il display (TX, RX)", "J21"],
                 ["38", "ingresso: il cronotermostato chiama (contatto del Finder)", "J23, pos. 10"],
                 ["39", "uscita: relè 2, contatto pulito verso la caldaia", "J23, pos. 9"],
                 ["40", "uscita: relè 1, consenso alla pompa", "J23, pos. 8"],
                 ["41", "ingresso: dati VBus del regolatore solare", "J23, pos. 7"],
                 ["1, 2, 42, 47, 48", "liberi", "J23"]],
                [24, 46, 22], fs=8.2, h=2.0)
    ax.text(4, y - 2.2, "Cosa succede se...", fontsize=10, weight="bold")
    y = tabella(ax, 4, y - 3.7, ["Situazione", "Pompa", "Caldaia"],
                [["tutto funziona", "parte se il termostato chiama E l'ESP32 dà il consenso", "l'ESP32 apre o chiude il contatto T.EXT"],
                 ["ESP32 spento o guasto", "segue il termostato, come oggi (relè 1 a riposo = chiuso)", "contatto chiuso: lavora sull'acqua, come oggi"],
                 ["rete o Home Assistant fermi", "nessun cambiamento", "nessun cambiamento"],
                 ["Finder guasto", "segue il termostato; l'ESP32 non sa più se chiama", "decide solo sul puffer"]],
                [24, 38, 30], fs=7.9, h=2.1)
    ax.text(4, y - 1.9, "Limite voluto (scelta del 27/11): l'ESP32 può FERMARE la pompa, ma non accenderla quando il termostato non chiama.", fontsize=8.8, color=ATT, weight="bold")
    ax.text(4, y - 4.6, "Controlli prima di dare tensione", fontsize=10, weight="bold")
    elenco(ax, 4, y - 6.2, [
        "1. Con il quadro senza tensione: continuità COM–NC di ciascun relè a riposo; nessuna continuità tra i contatti e i morsetti DC+/DC−/IN.",
        "2. Finder: nessuna continuità tra A1/A2 e i contatti 11, 14, 21, 24. Il filo del pin 38 non deve mai toccare la fase.",
        "3. Barretta J23: posizione 2 (5 V) vuota; 3V3 e GND non in corto (in ohm, a scheda spenta).",
        "4. Caldaia: prima di collegare il relè 2 chiedere al tecnico Nobis se T.EXT resta libero con lo schema scelto (è condiviso con la sonda PUF.L)",
        "    e accendere «Abilita termostato ambiente» in Preferenze utente.",
        "5. Il cavetto verso la caldaia e quello verso la scheda viaggiano separati dai cavi a 230 V.",
    ], fs=8.4, passo=2.05)
    pdf.savefig(fig); plt.close(fig)

print("scritto riepilogo-collegamenti-centralina.pdf")
