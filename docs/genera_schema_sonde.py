#!/usr/bin/env python3
"""Schema riassuntivo dell'impianto (sonde sul CLESS, relè di consenso, logica): produce docs/schema-impianto-sonde.pdf.
Uso: python genera_schema_sonde.py   (serve matplotlib)"""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import FancyBboxPatch, Rectangle, Circle, Polygon
import numpy as np

CS, CAL, ESP, GR = "#2b6cb0", "#c05621", "#2f855a", "#4a5568"
HOT, COLD = "#e53e3e", "#3182ce"
DATA = "25 novembre 2026"


def pagina(titolo, sotto=""):
    fig = plt.figure(figsize=(297 / 25.4, 210 / 25.4))
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 297); ax.set_ylim(0, 210); ax.axis("off")
    ax.text(12, 198, titolo, fontsize=17, weight="bold", color="#1a202c")
    if sotto:
        ax.text(12, 190.5, sotto, fontsize=9.5, color=GR)
    ax.plot([12, 285], [187, 187], color="#cbd5e0", lw=0.8)
    ax.text(285, 6, f"Impianto Casale - bozza del {DATA}", fontsize=7, color=GR, ha="right")
    return fig, ax


def etichetta(ax, x, y, testo, colore, ha="left", w=78, h=9.5):
    x0 = x if ha == "left" else x - w
    ax.add_patch(FancyBboxPatch((x0, y - h / 2), w, h, boxstyle="round,pad=0.2,rounding_size=1.5", fc="white", ec=colore, lw=1.3))
    ax.add_patch(Rectangle((x0, y - h / 2), 2.2, h, fc=colore, ec="none"))
    ax.text(x0 + 4.5, y, testo, fontsize=7.6, va="center", color="#1a202c", linespacing=1.15)


def serpentina(ax, x0, x1, y0, y1, giri, colore):
    ys = np.linspace(y0, y1, giri * 2 + 1)
    xs = [x0 if i % 2 == 0 else x1 for i in range(len(ys))]
    ax.plot(xs, ys, color=colore, lw=1.6, solid_joinstyle="round")


def pag_sonde(pdf):
    fig, ax = pagina("1. Posizione delle sonde sul CLESS 600 2S", "")
    ax.text(285, 190.5, "Dopo l'arrivo del CS Plus e il passaggio della caldaia allo schema 03. Disegno non in scala.", fontsize=8, color=GR, ha="right")
    tx0, tx1, ty0, ty1 = 118, 180, 26, 176
    ax.add_patch(FancyBboxPatch((tx0, ty0), tx1 - tx0, ty1 - ty0, boxstyle="round,pad=0,rounding_size=14", fc="#f7fafc", ec="#2d3748", lw=2))
    # fasce di temperatura indicative
    for y0, y1, c in [(112, 172, "#fed7d7"), (88, 112, "#feebc8"), (30, 88, "#bee3f8")]:
        ax.add_patch(Rectangle((tx0 + 1.5, y0), tx1 - tx0 - 3, y1 - y0, fc=c, ec="none", alpha=0.75))
    # compensatore: camera alta (b) e bassa (c)
    ax.add_patch(Rectangle((tx0 + 1.5, 100), tx1 - tx0 - 3, 12, fc="none", ec="#744210", lw=1)); ax.text(149, 106, "camera alta (865 mm)", fontsize=6.5, ha="center", va="center", color="#744210")
    ax.add_patch(Rectangle((tx0 + 1.5, 88), tx1 - tx0 - 3, 12, fc="none", ec="#744210", lw=1)); ax.text(149, 94, "camera bassa (765 mm)", fontsize=6.5, ha="center", va="center", color="#744210")
    serpentina(ax, 135, 163, 120, 166, 6, "#b83280"); ax.text(149, 116.5, "serpentina acqua sanitaria", fontsize=6.5, ha="center", color="#97266d")
    serpentina(ax, 128, 170, 38, 78, 6, "#2c5282"); ax.text(149, 82, "serpentina solare (245-665 mm)", fontsize=6.5, ha="center", color="#2c5282")
    # pozzetti
    def pozzetto(y, lato, nome):
        x = tx0 if lato == "sx" else tx1
        ax.add_patch(Circle((x, y), 1.8, fc="white", ec="#1a202c", lw=1.2, zorder=5))
        ax.text(x + (4 if lato == "sx" else -4), y, nome, fontsize=8, weight="bold", ha="center", va="center", zorder=6)
    for y, n in [(160, "a"), (136, "a"), (106, "b"), (94, "c"), (52, "d")]:
        pozzetto(y, "sx", n)
    for y, n in [(106, "b"), (94, "c")]:
        pozzetto(y, "dx", n)
    # etichette a sinistra
    sx = [(156, "a superiore - CS Plus (S3)\ncima del puffer", CS), (136, "a inferiore - Caldaia (S. BOILER) + ESP32\nset del sanitario; copia locale per le docce", CAL),
          (112, "b sinistra - ESP32\nconsenso alla pompa dei termosifoni", ESP), (88, "c sinistra - ESP32\ncopia locale della zona di ritorno", ESP),
          (46, "d - CS Plus (S2)\nfondo, differenziale del solare", CS)]
    for (y, t, c), yp in zip(sx, [160, 136, 106, 94, 52]):
        etichetta(ax, 100, y, t, c, ha="right")
        ax.plot([100, tx0 - 1.8], [y, yp], color=c, lw=0.9)
    dx = [(118, 106, "b destra - Caldaia (S. PUF.H)\nsonda del puffer: DA CONFERMARE col tecnico", CAL), (82, 94, "c destra - libero\n(S. PUF.L solo se il tecnico la usa)", GR)]
    for y, yp, t, c in dx:
        etichetta(ax, 198, y, t, c)
        ax.plot([198, tx1 + 1.8], [y, yp], color=c, lw=0.9)
    # caldaia a destra (mandata nella camera alta, ritorno dalla bassa)
    ax.add_patch(FancyBboxPatch((245, 34), 34, 34, boxstyle="round,pad=0,rounding_size=2", fc="#fffaf0", ec=CAL, lw=1.6)); ax.text(262, 51, "Caldaia\nPolygon", fontsize=9, ha="center", va="center", color=CAL, weight="bold")
    ax.plot([268, 268, 190, 190, tx1], [68, 100, 100, 104, 104], color=HOT, lw=2.2); ax.plot([256, 256, 190, 190, tx1], [68, 92, 92, 96, 96], color=COLD, lw=2.2)
    ax.text(226, 101.5, "mandata", fontsize=6.5, color=HOT); ax.text(226, 88.5, "ritorno", fontsize=6.5, color=COLD)
    # termosifoni a sinistra, sotto le etichette
    ax.plot([tx0, 108, 108, 40], [104, 104, 71, 71], color=HOT, lw=2.2); ax.plot([tx0, 112, 112, 40], [96, 96, 64, 64], color=COLD, lw=2.2)
    for i in range(6):
        ax.add_patch(Rectangle((16 + i * 4, 59), 3, 16, fc="#edf2f7", ec="#4a5568", lw=0.8))
    ax.text(28, 77.5, "termosifoni", fontsize=7.5, ha="center", color=GR)
    ax.add_patch(Circle((84, 71), 3.6, fc="white", ec="#1a202c", lw=1.3, zorder=5)); ax.add_patch(Polygon([[82.2, 68.9], [82.2, 73.1], [86.4, 71]], fc="#1a202c", zorder=6))
    ax.text(84, 76.5, "pompa: termostato + relè di consenso", fontsize=6.5, ha="center", color="#1a202c")
    ax.add_patch(Circle((58, 64), 1.6, fc=ESP, ec="none", zorder=6)); ax.text(58, 58.5, "ESP: ritorno termosifoni", fontsize=6.5, ha="center", color=ESP)
    # acqua sanitaria in alto
    ax.plot([143, 143, 205], [176, 183, 183], color=HOT, lw=2); ax.plot([155, 155, 205], [176, 179.5, 179.5], color=COLD, lw=2)
    ax.add_patch(Rectangle((205, 177.5), 9, 7.5, fc="white", ec="#1a202c", lw=1.1)); ax.text(209.5, 181.2, "mix", fontsize=6.5, ha="center", va="center")
    ax.plot([214, 240], [183, 183], color="#dd6b20", lw=2); ax.text(242, 183, "acqua calda alle utenze", fontsize=7, va="center", color="#9c4221")
    ax.plot([214, 240], [179.5, 179.5], color=COLD, lw=2); ax.text(242, 178.6, "acqua fredda dalla rete", fontsize=7, va="center", color="#2c5282")
    ax.add_patch(Circle((226, 183), 1.6, fc=ESP, ec="none", zorder=6)); ax.add_patch(Circle((232, 179.5), 1.6, fc=ESP, ec="none", zorder=6))
    ax.text(229, 173.5, "ESP: uscita miscelata e ingresso fredda", fontsize=6.5, ha="center", color=ESP)
    # solare in basso a sinistra
    ax.add_patch(Polygon([[20, 20], [50, 20], [45, 37], [25, 37]], fc="#bee3f8", ec=CS, lw=1.5)); ax.text(35, 28, "collettore", fontsize=7.5, ha="center", va="center", color=CS)
    ax.plot([46, 108, 108, 128], [34, 34, 44, 44], color=HOT, lw=1.8); ax.plot([49, 104, 104, 128], [26, 26, 38, 38], color=COLD, lw=1.8)
    ax.add_patch(Circle((40, 34), 1.6, fc=CS, ec="none", zorder=6)); ax.text(14, 16, "CS Plus (S1): collettore", fontsize=6.5, color=CS)
    ax.add_patch(Circle((75, 26), 1.6, fc=CS, ec="none", zorder=6)); ax.text(58, 21, "CS Plus (S4): ritorno solare, con una Pt1000 di scorta (proposta)", fontsize=6.5, color=CS)
    # legenda
    for i, (c, t) in enumerate([(CS, "Centralina solare RESOL CS Plus (letta via VBus)"), (CAL, "Caldaia Nobis Polygon (letta via Bluetooth)"), (ESP, "ESP32 della centralina (lettura locale)")]):
        ax.add_patch(Rectangle((12, 181.5 - i * 5.2), 4, 3.2, fc=c, ec="none")); ax.text(18, 183.1 - i * 5.2, t, fontsize=7.2, va="center")
    ax.text(200, 16, "Funzione dei pozzetti secondo REQ.A:\na = sensore ACS   b = termostato di minima pompa circuito\nc = differenziale generatore   d = differenziale solare", fontsize=7, color=GR, linespacing=1.4)
    pdf.savefig(fig); plt.close(fig)


def pag_rele(pdf):
    fig, ax = pagina("2. Relè di consenso della pompa dei termosifoni", "Cablato, senza rete: la pompa gira solo se il termostato chiama E il pozzetto b è abbastanza caldo.")
    ax.text(285, 182.5, "Versione attuale: un solo modulo relè a 3,3 V comandato dall'ESP32.", fontsize=8, color="#c05621", ha="right")
    def filo(pts, c="#1a202c", lw=1.8, ls="-"):
        xs, ys = zip(*pts); ax.plot(xs, ys, color=c, lw=lw, ls=ls, solid_capstyle="round")
    def scatola(x, y, w, h, t, ec="#1a202c", fc="white", fs=8.5):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=2", fc=fc, ec=ec, lw=1.5)); ax.text(x + w / 2, y + h / 2, t, ha="center", va="center", fontsize=fs)
    ax.text(14, 176, "Circuito di potenza (230 V)", fontsize=11, weight="bold")
    filo([(20, 160), (52, 160)], "#742a2a"); ax.text(20, 163, "Fase dell'impianto", fontsize=8, color="#742a2a")
    scatola(52, 152, 46, 16, "Termostato\n(contatto del relè)")
    filo([(98, 160), (128, 160)], "#742a2a"); ax.text(113, 163, "filo che oggi\nva alla pompa", fontsize=6.8, ha="center", color=GR)
    scatola(128, 138, 60, 38, "", ec=ESP)
    ax.text(158, 171, "Modulo relè 3,3 V", fontsize=9, ha="center", weight="bold", color=ESP)
    ax.text(133, 163, "COM", fontsize=7.5); ax.text(184, 163, "NC", fontsize=7.5, ha="right")
    filo([(133, 160), (150, 160)], "#742a2a"); filo([(150, 160), (166, 160)], "#742a2a", 2.4); filo([(166, 160), (184, 160)], "#742a2a")
    ax.add_patch(Circle((150, 160), 1, fc="#742a2a")); ax.add_patch(Circle((166, 160), 1, fc="#742a2a"))
    ax.text(158, 153.5, "chiuso a riposo (NO resta libero)", fontsize=7, ha="center", color=GR)
    ax.text(158, 143, "VCC          GND          IN", fontsize=7.5, ha="center", color=ESP)
    filo([(188, 160), (222, 160)], "#742a2a"); ax.text(205, 163, "fase della pompa", fontsize=6.8, ha="center", color=GR)
    ax.add_patch(Circle((232, 160), 10, fc="white", ec="#1a202c", lw=1.6)); ax.add_patch(Polygon([[227, 154], [227, 166], [239, 160]], fc="#1a202c")); ax.text(232, 146, "pompa dei\ntermosifoni", fontsize=8, ha="center", va="top")
    filo([(242, 160), (270, 160), (270, 126), (20, 126)], "#2a4365"); ax.text(20, 128.5, "Neutro", fontsize=8, color="#2a4365")
    ax.text(14, 114, "Circuito di comando (3,3 V)", fontsize=11, weight="bold")
    scatola(60, 84, 62, 22, "ESP32-S3 della centralina\nfila J23: 3V3, GND, GPIO40", ec=ESP, fc="#f0fff4", fs=8)
    for x, n, c in [(143, "3V3", "#c53030"), (158, "GND", "#1a202c"), (173, "GPIO40", ESP)]:
        filo([(122, 95 + (158 - x) / 3), (x, 95 + (158 - x) / 3), (x, 138)], c, 1.4)
        ax.text(x + 1.2, 116, n, fontsize=7, color=c)
    scatola(14, 86, 36, 18, "Sonda NTC\npozzetto b sinistra", ec=ESP, fs=7.5); filo([(50, 95), (60, 95)], ESP, 1.4, "--")
    # tabella degli stati
    ax.text(190, 118, "Come si comporta", fontsize=11, weight="bold")
    righe = [("Situazione", "Relè", "Pompa"), ("Puffer caldo (b sopra la soglia)", "a riposo", "segue il termostato"),
             ("Puffer freddo (b sotto la soglia)", "eccitato", "bloccata"), ("ESP spento, guasto o senza sonda", "a riposo", "segue il termostato")]
    xs = [190, 240, 258]
    for i, r in enumerate(righe):
        y = 110 - i * 9
        if i == 0:
            ax.add_patch(Rectangle((188, y - 3.5), 98, 8, fc="#edf2f7", ec="none"))
        for x, t in zip(xs, r):
            ax.text(x, y, t, fontsize=7.4, va="center", weight="bold" if i == 0 else "normal", color="#c53030" if t == "bloccata" else "#1a202c")
        ax.plot([188, 286], [y - 4.2, y - 4.2], color="#e2e8f0", lw=0.6)
    note = ["Il relè è a riposo nel funzionamento normale: se l'ESP si ferma, i termosifoni funzionano col solo termostato.",
            "Deve essere un modulo con il suo stadio di pilotaggio (ingresso IN): un relè nudo a 3 V non si collega direttamente al piedino dell'ESP.",
            "Contatto del modulo dichiarato per 230 V; nella scatola della centralina entrano due fili a tensione di rete, separati dai fili delle sonde.",
            "Molti moduli si eccitano con l'ingresso a 0 V (comando «a livello basso»): si corregge nella configurazione dell'ESP, il cablaggio non cambia.",
            "In seguito: relè Finder 40.52 con bobina a 5 V sullo zoccolo 95.05 nel quadro (contatti 11 e 12), così la 230 V resta tutta nel quadro.",
            "Collegamenti a 230 V da far fare all'installatore, a impianto senza tensione."]
    for i, t in enumerate(note):
        ax.text(14, 62 - i * 7, "•  " + t, fontsize=8, color="#2d3748")
    pdf.savefig(fig); plt.close(fig)


def pag_logica(pdf):
    fig = plt.figure(figsize=(297 / 25.4, 210 / 25.4))
    fig.text(0.04, 0.943, "3. Logica del consenso e misure", fontsize=17, weight="bold", color="#1a202c")
    fig.text(0.04, 0.908, "A sinistra un esempio (valori inventati) di come lavora la soglia con isteresi; a destra le temperature misurate il 23 novembre con la caldaia in uso.", fontsize=9.5, color=GR)
    fig.text(0.96, 0.03, f"Impianto Casale - bozza del {DATA}", fontsize=7, color=GR, ha="right")
    ax = fig.add_axes([0.07, 0.42, 0.5, 0.42])
    t = np.linspace(0, 12, 400)
    b = 44 - 7 * np.exp(-((t - 4.2) ** 2) / 3.2) + 0.25 * np.sin(t * 2.1)
    soglia, ist = 40.0, 2.0
    blocco = np.zeros_like(t, dtype=bool); st = False
    for i, v in enumerate(b):
        st = True if v < soglia else (False if v >= soglia + ist else st); blocco[i] = st
    ax.plot(t, b, color=ESP, lw=2.2, label="pozzetto b (esempio)")
    ax.axhline(soglia, color="#c53030", lw=1.2, ls="--"); ax.text(12.1, soglia, "soglia 40 °C\n(blocca)", fontsize=7.5, va="center", color="#c53030")
    ax.axhline(soglia + ist, color="#2b6cb0", lw=1.2, ls="--"); ax.text(12.1, soglia + ist, "42 °C\n(sblocca)", fontsize=7.5, va="center", color="#2b6cb0")
    ax.fill_between(t, 34, 48, where=blocco, color="#fed7d7", alpha=0.7, lw=0, label="pompa bloccata")
    ax.set_xlim(0, 12); ax.set_ylim(34, 48); ax.set_xlabel("ore", fontsize=8.5); ax.set_ylabel("°C", fontsize=8.5); ax.tick_params(labelsize=8)
    ax.set_title("Soglia con isteresi: il relè non «balla» attorno a 40 °C", fontsize=10, loc="left"); ax.legend(fontsize=8, loc="lower right", frameon=False)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax2 = fig.add_axes([0.72, 0.42, 0.22, 0.42])
    nomi = ["d (basso, S2)", "c (ritorno)", "b (mandata)", "a (alto, S3)"]; val = [36.7, 43.1, 43.3, 54.8]; col = [CS, ESP, ESP, CS]
    ax2.barh(nomi, val, color=col, height=0.6)
    for i, v in enumerate(val):
        ax2.text(v + 0.6, i, f"{v:.1f} °C".replace(".", ","), va="center", fontsize=8.5)
    ax2.set_xlim(20, 64); ax2.tick_params(labelsize=8); ax2.set_xlabel("°C", fontsize=8.5)
    ax2.set_title("Stratificazione misurata (23/11)", fontsize=10, loc="left")
    for s in ("top", "right"):
        ax2.spines[s].set_visible(False)
    testo = [("Regole dell'ESP32 (tutte locali, senza rete)", None),
             ("•  b sotto la soglia: relè eccitato, pompa bloccata.   •  b sopra soglia + isteresi: relè a riposo, pompa libera.", None),
             ("•  Sonda guasta o lettura mancante: relè a riposo (non si resta senza riscaldamento).", None),
             ("•  Soglia e isteresi modificabili da Home Assistant e dal display, salvate nell'ESP32.", None),
             ("Cosa dicono le misure", None),
             ("•  La caldaia entra a 865 mm ed esce a 765 mm: il fondo (dove lavora il solare) resta più freddo di circa 18 °C rispetto alla cima.", None),
             ("•  Lo spazio per l'apporto del solare c'è con qualunque schema della caldaia: dipende dai collegamenti idraulici.", None),
             ("•  Doccia del 19/11: si sono raffreddati b (-4,6 °C) e c (-7,6 °C), la cima non si è mossa.", None)]
    y = 0.33
    for t_, _ in testo:
        titolo = not t_.startswith("•")
        fig.text(0.05, y, t_, fontsize=10 if titolo else 8.8, weight="bold" if titolo else "normal", color="#1a202c" if titolo else "#2d3748")
        y -= 0.036 if not titolo else 0.04
    pdf.savefig(fig); plt.close(fig)


def tabella(ax, x, y, titolo, colonne, righe, larghezze, colore):
    ax.text(x, y, titolo, fontsize=10.5, weight="bold", color=colore)
    y -= 7
    ax.add_patch(Rectangle((x, y - 3), sum(larghezze), 6.5, fc="#edf2f7", ec="none"))
    xs = [x + sum(larghezze[:i]) + 1.5 for i in range(len(larghezze))]
    for xx, c in zip(xs, colonne):
        ax.text(xx, y, c, fontsize=7.6, weight="bold", va="center")
    for r in righe:
        y -= 6.6
        for xx, c in zip(xs, r):
            ax.text(xx, y, c, fontsize=7.4, va="center", color="#2d3748")
        ax.plot([x, x + sum(larghezze)], [y - 3.3, y - 3.3], color="#e2e8f0", lw=0.5)
    return y - 13


def pag_tabelle(pdf):
    fig, ax = pagina("4. Riepilogo: chi misura cosa e cosa resta da chiarire")
    y = tabella(ax, 12, 180, "ESP32 della centralina: sei sonde NTC", ["N.", "Dove", "A cosa serve"],
                [("1", "pozzetto b sinistra", "consenso alla pompa dei termosifoni (relè)"), ("2", "pozzetto c sinistra", "copia locale del ritorno, stima docce, grafici"),
                 ("3", "uscita ACS dopo il miscelatore", "controllo del miscelatore, richiesta di acqua calda"), ("4", "ingresso acqua fredda", "energia prelevata (con il flussimetro)"),
                 ("5", "pozzetto a inferiore", "stima delle docce senza dipendere dal Bluetooth della caldaia"), ("6", "ritorno dei termosifoni", "impianto caldo, calore assorbito")], [8, 48, 80], ESP)
    y = tabella(ax, 12, y, "Centralina solare RESOL CS Plus (VBus, sola lettura)", ["Ingresso", "Dove", "Nota"],
                [("S1", "collettore", "temperatura vera del pannello"), ("S2", "pozzetto d", "fondo, differenziale del solare"), ("S3", "pozzetto a superiore", "cima del puffer"),
                 ("S4", "ritorno del solare", "proposta: Pt1000 di scorta, per il conteggio del calore")], [16, 48, 72], CS)
    y2 = tabella(ax, 158, 180, "Caldaia Polygon, schema 03 (morsetti, p. 41 del manuale)", ["Morsetto", "Pozzetto", "Stato"],
                 [("S. BOILER", "a inferiore", "già montata: set del sanitario"), ("S. PUF.H", "b destra", "da confermare col tecnico"), ("T.EXT/PUF.L", "c destra", "solo se il tecnico la usa"),
                  ("FLUX", "-", "flussostato, non installato"), ("AUX", "-", "circolatore di rilancio «solo connessione»")], [26, 26, 74], CAL)
    ax.text(158, y2, "Domande per il tecnico Nobis", fontsize=10.5, weight="bold", color="#1a202c")
    dom = ["1. Attiva lo schema 03 senza il kit della valvola a tre vie?", "2. Con la sonda bassa (PUF.L) collegata, che logica segue: parte sull'alta e si ferma sulla bassa?",
           "3. Che tipo di sonde servono, e ci stanno nei pozzetti del CLESS?", "4. Fino a quanto si può allargare il «Delta riaccensione»?",
           "5. L'uscita AUX è comandata dalla caldaia o è solo un morsetto di passaggio?", "6. Negli schemi 02/03 il circolatore parte a soglia fissa", "    o confrontando l'acqua di caldaia con il puffer?"]
    for i, d in enumerate(dom):
        ax.text(158, y2 - 7.5 - i * 6.6, d, fontsize=7.8, color="#2d3748")
    yb = min(y, y2 - 7.5 - len(dom) * 6.6) - 4
    ax.text(12, yb, "Da verificare prima di montare", fontsize=10.5, weight="bold", color="#1a202c")
    ver = ["Pozzetto a inferiore: ci stanno due sonde (S. BOILER della caldaia e NTC dell'ESP)?", "Modulo relè a 3,3 V: contatto per 230 V e livello di comando (alto o basso).", "Manuale del CS Plus: il conteggio del calore usa S1 e S4?",
           "Sonde a fascetta sui tubi in multistrato: montarle sui raccordi in ottone, con pasta termica e isolante.", "Display: misure reali per la custodia e piedini dello schermo; dati dalla centralina via seriale (J21)."]
    for i, v in enumerate(ver):
        ax.text(12, yb - 7 - i * 6.6, "•  " + v, fontsize=7.8, color="#2d3748")
    pdf.savefig(fig); plt.close(fig)


if __name__ == "__main__":
    out = Path(__file__).parent / "schema-impianto-sonde.pdf"
    with PdfPages(out) as pdf:
        pag_sonde(pdf); pag_rele(pdf); pag_logica(pdf); pag_tabelle(pdf)
    print(out)
