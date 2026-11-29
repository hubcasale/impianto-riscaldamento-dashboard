#!/usr/bin/env python3
"""Disegna la disposizione dei componenti sulla millefori 4x6 (orizzontale): disposizione.svg
Le coordinate (colonna, riga) sono quelle del piano fori in SPECIFICHE.md."""
COLS, ROWS, P = 21, 14, 28
X0, Y0 = 40, 46
def X(c): return X0 + (c - 0.5) * P
def Y(r): return Y0 + (r - 0.5) * P
W, H = 680, 570
o = []
a = o.append
a(f'<svg width="100%" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" role="img">')
a('<title>Disposizione dei componenti sulla millefori 4x6 cm</title>')
a('<desc>Interfaccia VBus: morsettiera, resistenza 3,3k, diodo, PC817, resistenza 4,7k e connettore a 3 poli, con i ponticelli sul lato saldature.</desc>')
T = 'font-family="Helvetica,Arial,sans-serif"'
# scheda
a(f'<rect x="{X0}" y="{Y0}" width="{COLS*P}" height="{ROWS*P}" rx="6" fill="#1f6b45" stroke="#0f3d27" stroke-width="2"/>')
# numeri
for c in range(1, COLS + 1):
    a(f'<text x="{X(c)}" y="{Y0-8}" text-anchor="middle" font-size="11" {T} style="fill:#888780">{c}</text>')
for r in range(1, ROWS + 1):
    a(f'<text x="{X0-8}" y="{Y(r)+4}" text-anchor="end" font-size="11" {T} style="fill:#888780">{r}</text>')
# fori
for r in range(1, ROWS + 1):
    for c in range(1, COLS + 1):
        a(f'<circle cx="{X(c)}" cy="{Y(r)}" r="5.2" fill="#c9a84c"/><circle cx="{X(c)}" cy="{Y(r)}" r="2.2" fill="#10281b"/>')
# fori di fissaggio agli angoli (indicativi)
for (cx, cy) in [(X0+11, Y0+11), (X0+COLS*P-11, Y0+11), (X0+11, Y0+ROWS*P-11), (X0+COLS*P-11, Y0+ROWS*P-11)]:
    a(f'<circle cx="{cx}" cy="{cy}" r="6" fill="#0b1f15" stroke="#c9a84c" stroke-width="1.5"/>')
# ---- componenti (lato componenti) ----
# morsettiera J4: pin (3,4) e (3,6), corpo colonne 1-5 e righe 3-7
a(f'<rect x="{X(1)-P/2+3}" y="{Y(3)-P/2+3}" width="{4.5*P-6}" height="{4*P-6}" rx="3" fill="#2d6cc0" stroke="#0e2f5e" stroke-width="1.5"/>')
for rr in (4, 6):
    a(f'<circle cx="{X(2.2)}" cy="{Y(rr)}" r="9" fill="#d9d9d9" stroke="#555" stroke-width="1"/><line x1="{X(2.2)-6}" y1="{Y(rr)}" x2="{X(2.2)+6}" y2="{Y(rr)}" stroke="#555" stroke-width="2"/>')
a(f'<text x="{X(4.2)}" y="{Y(5)+4}" font-size="12" font-weight="bold" text-anchor="middle" {T} style="fill:#fff;stroke:#10281b;stroke-width:3.5px;paint-order:stroke">J4</text>')
a(f'<text x="{X(3)+14}" y="{Y(4)-12}" font-size="11" {T} style="fill:#fff;stroke:#10281b;stroke-width:3.5px;paint-order:stroke">+</text><text x="{X(3)+14}" y="{Y(6)+18}" font-size="11" {T} style="fill:#fff;stroke:#10281b;stroke-width:3.5px;paint-order:stroke">−</text>')
# R1 (6,4)-(9,4) 3,3k: arancio arancio rosso
rx0, rx1 = X(6), X(9)
a(f'<line x1="{rx0}" y1="{Y(4)}" x2="{rx1}" y2="{Y(4)}" stroke="#bbb" stroke-width="3"/>')
a(f'<rect x="{rx0+14}" y="{Y(4)-9}" width="{rx1-rx0-28}" height="18" rx="8" fill="#d8c08a" stroke="#7a6a3a"/>')
for i, col in enumerate(("#e8731a", "#e8731a", "#c0281c")):
    a(f'<rect x="{rx0+24+i*11}" y="{Y(4)-9}" width="5" height="18" fill="{col}"/>')
a(f'<text x="{(rx0+rx1)/2}" y="{Y(4)-16}" font-size="12" font-weight="bold" text-anchor="middle" {T} style="fill:#fff;stroke:#10281b;stroke-width:3.5px;paint-order:stroke">R1 3,3k</text>')
# D1 HER208 (DO-15) in orizzontale sulla riga 7: catodo (banda) in (7,7), anodo in (11,7)
a(f'<line x1="{X(7)}" y1="{Y(7)}" x2="{X(11)}" y2="{Y(7)}" stroke="#bbb" stroke-width="3"/>')
a(f'<rect x="{X(9)-1.3*P}" y="{Y(7)-12}" width="{2.6*P}" height="24" rx="5" fill="#2a2a2a" stroke="#000"/>')
a(f'<rect x="{X(9)-1.3*P}" y="{Y(7)-12}" width="9" height="24" rx="3" fill="#e6e6e6"/>')
a(f'<text x="{X(9)}" y="{Y(6)+6}" font-size="12" font-weight="bold" text-anchor="middle" {T} style="fill:#fff">D1 HER208</text>')
# U2 PC817 (11,5)-(14,6)
a(f'<rect x="{X(11)-6}" y="{Y(5)-17}" width="{3*P+12}" height="{P+34}" rx="4" fill="#202020" stroke="#000" stroke-width="1.5"/>')
a(f'<circle cx="{X(11)+3}" cy="{Y(5)-5}" r="3.5" fill="#cfcfcf"/>')
a(f'<text x="{X(12.5)}" y="{Y(5)+6}" font-size="13" font-weight="bold" text-anchor="middle" {T} style="fill:#fff;stroke:#10281b;stroke-width:3.5px;paint-order:stroke">PC817</text>')
for n, (c, r) in {1: (11, 5), 2: (11, 6), 3: (14, 6), 4: (14, 5)}.items():
    a(f'<text x="{X(c)}" y="{Y(r)+(-22 if r==5 else 30)}" font-size="11" font-weight="bold" text-anchor="middle" {T} style="fill:#f4e29a;stroke:#10281b;stroke-width:3.5px;paint-order:stroke">{n}</text>')
# R2 in piedi (15,6)-(15,7) 4,7k: giallo viola rosso
a(f'<rect x="{X(15)-9}" y="{Y(6)-8}" width="18" height="{P+16}" rx="8" fill="#d8c08a" stroke="#7a6a3a"/>')
for i, col in enumerate(("#e8d21a", "#7a2f9a", "#c0281c")):
    a(f'<rect x="{X(15)-9}" y="{Y(6)-1+i*9}" width="18" height="5" fill="{col}"/>')
a(f'<text x="{X(15)}" y="{Y(8)+4}" font-size="12" font-weight="bold" text-anchor="middle" {T} style="fill:#fff;stroke:#10281b;stroke-width:3.5px;paint-order:stroke">R2 4,7k</text>')
# J1 connettore a 3 poli (18,4..6)
a(f'<rect x="{X(18)-11}" y="{Y(4)-12}" width="22" height="{2*P+24}" rx="3" fill="#161616" stroke="#000"/>')
for rr in (4, 5, 6):
    a(f'<rect x="{X(18)-3}" y="{Y(rr)-3}" width="6" height="6" fill="#d4b04a"/>')
for rr, nm in ((4, "3V3"), (5, "DATA"), (6, "GND")):
    a(f'<text x="{X(18)+18}" y="{Y(rr)+4}" font-size="12" font-weight="bold" {T} style="fill:#fff;stroke:#10281b;stroke-width:3.5px;paint-order:stroke">{nm}</text>')
a(f'<text x="{X(18)+18}" y="{Y(3)+4}" font-size="12" font-weight="bold" {T} style="fill:#fff;stroke:#10281b;stroke-width:3.5px;paint-order:stroke">J1</text>')
# ---- ponticelli (lato saldature, visti da sopra, tratteggiati) ----
def wire(p, q, col, via=None):
    pts = [p] + (via or []) + [q]
    d = " ".join(f"{X(c)},{Y(r)}" for c, r in pts)
    a(f'<polyline points="{d}" fill="none" stroke="{col}" stroke-width="3" stroke-dasharray="7 4" stroke-linecap="round" stroke-linejoin="round"/>')
wire((3, 4), (6, 4), "#ff5a4d")                   # VBUS+
wire((9, 4), (10, 5), "#ffb347")
wire((7, 7), (10, 5), "#ffb347", [(7, 5)])          # anodo (R1.b -> D1 catodo)
wire((3, 6), (11, 7), "#5fb3ff", [(3, 8), (11, 8)])          # VBUS-
wire((14, 5), (18, 4), "#ff5a4d", [(14, 3), (18, 3)])        # 3V3
wire((15, 6), (18, 5), "#7dff7d", [(16, 6), (16, 5)])                 # DATA
wire((15, 7), (18, 6), "#d0d0d0", [(18, 7)])        # GND
# gocce di stagno tra fori adiacenti
for (c1, r1), (c2, r2) in [((10, 5), (11, 5)), ((11, 6), (11, 7)), ((14, 6), (15, 6))]:
    a(f'<ellipse cx="{(X(c1)+X(c2))/2}" cy="{(Y(r1)+Y(r2))/2}" rx="{abs(X(c2)-X(c1))/2+3}" ry="5" fill="#bfc3c8" stroke="#6d7075" stroke-width="1"/>')
for (c, r) in [(11,5),(11,6),(14,5),(14,6)]:
    a(f'<circle cx="{X(c)}" cy="{Y(r)}" r="3.6" fill="#e6e6e6" stroke="#777"/>')
a(f'<rect x="{X(7)-14}" y="{Y(9)-14}" width="{12*P+4}" height="{5*P}" rx="6" fill="none" stroke="#9fd8b4" stroke-width="1.5" stroke-dasharray="6 5"/>')
a(f'<text x="{X(13)}" y="{Y(11)+4}" font-size="13" text-anchor="middle" {T} style="fill:#c9ecd5;stroke:#10281b;stroke-width:3.5px;paint-order:stroke">spazio libero: blocco ADS1115 (versione 2)</text>')
# ---- legenda ----
ly = Y0 + ROWS*P + 22
a(f'<text x="{X0}" y="{ly}" font-size="13" font-weight="bold" {T} style="fill:#888780">Legenda (linee tratteggiate = fili sul lato saldature)</text>')
items = [("#ff5a4d", "VBUS+ e 3,3 V"), ("#ffb347", "anodo del LED"), ("#5fb3ff", "VBUS−"), ("#7dff7d", "DATA (verso GPIO41)"), ("#d0d0d0", "massa")]
for i, (col, tx) in enumerate(items):
    x = X0 + (i % 3) * 205
    y = ly + 24 + (i // 3) * 22
    a(f'<line x1="{x}" y1="{y-4}" x2="{x+28}" y2="{y-4}" stroke="{col}" stroke-width="3" stroke-dasharray="7 4"/><text x="{x+36}" y="{y}" font-size="12" {T} style="fill:#888780">{tx}</text>')
a(f'<ellipse cx="{X0+410+8}" cy="{ly+24+22-4}" rx="10" ry="5" fill="#bfc3c8" stroke="#6d7075"/><text x="{X0+410+28}" y="{ly+24+22}" font-size="12" {T} style="fill:#888780">goccia di stagno tra fori adiacenti</text>')
a('</svg>')
open('disposizione.svg', 'w', encoding='utf8').write("\n".join(o))
print(len("\n".join(o)), "byte")
