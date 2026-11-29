#!/usr/bin/env python3
"""Supporto da incollare sul fondo della scatola per la scheda della centralina (120 x 80 mm, 4 fori M3 a 4 mm dagli angoli).

Serve a tenere la scheda sollevata quanto basta per il modulo RJ45 (W5500 Lite) montato SUL RETRO della scheda
nelle sue prese (rev D: impronta specchiata, vedi SPECIFICHE della scheda): sotto la scheda restano liberi il modulo,
la spina RJ45 e il cavo. Un pezzo solo: base con finestre di alleggerimento + 4 colonnine con foro per viti
autofilettanti 2,9 x 9,5 (o M3 x 8 che mordono nella plastica). Si stampa con la base sul piano, senza supporti.
L'altezza sotto la scheda (ALTEZZA) va controllata sul modulo vero innestato, poi si rilancia lo script.
Uso:  python genera_supporto.py   (servono manifold3d, trimesh, matplotlib)
"""
from pathlib import Path
import numpy as np
import trimesh
from manifold3d import Manifold, CrossSection

# ---- scheda ------------------------------------------------------------------
PCB_L, PCB_W = 120.0, 80.0
FORI = [(4, 4), (116, 4), (4, 76), (116, 76)]      # fori M3 (x da sinistra, y dall'alto, vista dal lato componenti)
# ---- quanto sporge il modulo RJ45 sotto la scheda: MISURATO 26 mm il 26/11/2026 a modulo innestato (restano 2 mm di aria) ----
PRESA = 8.5        # presa femmina sul retro della scheda
DISTANZ = 2.5      # plastica della fila di pin del modulo
MODULO_PCB = 1.6   # scheda del modulo
RJ45 = 14.0        # corpo della presa RJ45
ARIA = 1.4         # spazio tra RJ45 e base
ALTEZZA = PRESA + DISTANZ + MODULO_PCB + RJ45 + ARIA      # dal piano della base al retro della scheda (28 mm)
# zona del modulo sotto la scheda (stesse coordinate della scheda), con la spina che esce verso il basso (y crescente)
MOD = (1.5, 6.5, 27.5, 36.0)
# ---- supporto ----------------------------------------------------------------
BASE = 2.4         # spessore della base
BORDO = 12.0       # larghezza dei traversi della base
COL_D = 8.0        # diametro delle colonnine
PIEDE_D = 14.0     # diametro del piede (raccordo conico) alla base
PIEDE_H = 6.0
FORO = 2.6         # foro pilota della vite
FORO_P = 12.0      # profondita' del foro
# ---- schedina VBus (millefori 4 x 6 cm) sotto la scheda, sulla base, lontano dal modulo RJ45 ---------------------
# Si infila su 4 pioli con spallamento; sta in orizzontale (60 mm lungo x) nella meta' destra della base.
# DA VERIFICARE col calibro sulla millefori vera: distanza tra i centri dei fori d'angolo e loro diametro.
MF_L, MF_W = 60.0, 40.0      # millefori
MF_FORI = (56.0, 36.0)       # interasse dei fori d'angolo (centri a 2 mm dai bordi)
MF_X0, MF_Y0 = 56.0, 20.0    # angolo in alto a sinistra della millefori (coordinate della scheda)
PIOLO_D = 1.8                # piolo (fori da 2 mm)
PIOLO_H = 3.4                # sporge sopra lo spallamento: 1,6 di scheda + 1,8 da schiacciare a caldo o incollare
SPALLA_D = 5.0               # spallamento su cui appoggia la millefori
SPALLA_H = 4.0               # spazio sotto la millefori per saldature e ponticelli
PIAZZ_D = 10.0               # piazzola nella base sotto ogni piolo


def pioli_xy():
    cx, cy = MF_X0 + MF_L / 2, MF_Y0 + MF_W / 2
    return [(cx + sx * MF_FORI[0] / 2, cy + sy * MF_FORI[1] / 2) for sx in (-1, 1) for sy in (-1, 1)]


def rect(x0, y0, x1, y1):
    return CrossSection([[(x0, y0), (x1, y0), (x1, y1), (x0, y1)]])


def supporto():
    piena = CrossSection.square([PCB_L, PCB_W]).offset(-3, ).offset(3)      # angoli arrotondati (raggio 3)
    finestre = rect(BORDO, BORDO, PCB_L / 2 - BORDO / 2, PCB_W - BORDO) + rect(PCB_L / 2 + BORDO / 2, BORDO, PCB_L - BORDO, PCB_W - BORDO)
    m = (piena - finestre.offset(-3).offset(3)).extrude(BASE)
    for x, y in FORI:
        c = Manifold.cylinder(BASE + ALTEZZA, COL_D / 2, COL_D / 2, 48)
        c += Manifold.cylinder(PIEDE_H, PIEDE_D / 2, COL_D / 2, 48).translate([0, 0, BASE])
        m += c.translate([x, y, 0])
    for x, y in pioli_xy():
        m += Manifold.cylinder(BASE, PIAZZ_D / 2, PIAZZ_D / 2, 40).translate([x, y, 0])
        m += Manifold.cylinder(SPALLA_H, SPALLA_D / 2 + 1.0, SPALLA_D / 2, 40).translate([x, y, BASE])
        m += Manifold.cylinder(PIOLO_H - 0.5, PIOLO_D / 2, PIOLO_D / 2, 32).translate([x, y, BASE + SPALLA_H])
        m += Manifold.cylinder(0.5, PIOLO_D / 2, PIOLO_D / 2 - 0.3, 32).translate([x, y, BASE + SPALLA_H + PIOLO_H - 0.5])
    # le colonnine non devono toccare il modulo RJ45 (quella in alto a sinistra gli passa accanto)
    x0, y0, x1, y1 = MOD
    m -= Manifold.cube([x1 - x0, y1 - y0, ALTEZZA]).translate([x0, y0, BASE + 4.0])
    for x, y in FORI:
        m -= Manifold.cylinder(FORO_P + 0.1, FORO / 2, FORO / 2, 24).translate([x, y, BASE + ALTEZZA - FORO_P])
    return m


def save(m, path):
    mesh = m.to_mesh()
    t = trimesh.Trimesh(vertices=np.asarray(mesh.vert_properties)[:, :3], faces=np.asarray(mesh.tri_verts))
    t.export(path)
    return t


def anteprima(t, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle, Circle
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection
    fig = plt.figure(figsize=(13, 5.6))
    ax = fig.add_axes([0.03, 0.08, 0.44, 0.8])
    z0 = BASE + ALTEZZA
    ax.add_patch(Rectangle((0, 0), PCB_L, BASE, fc="#8fb0d4", ec="#2b3d52"))
    for x in (4, 116):
        ax.add_patch(Rectangle((x - COL_D / 2, BASE), COL_D, ALTEZZA, fc="#8fb0d4", ec="#2b3d52"))
    ax.add_patch(Rectangle((0, z0), PCB_L, 1.6, fc="#2f855a", ec="none")); ax.text(60, z0 + 4, "scheda (lato componenti in alto)", ha="center", fontsize=8.5)
    mx0, mx1 = 3.0, 26.0
    ax.add_patch(Rectangle((mx0, z0 - PRESA), 2.5, PRESA, fc="#444", ec="none")); ax.add_patch(Rectangle((mx1 - 2.5, z0 - PRESA), 2.5, PRESA, fc="#444", ec="none"))
    ax.add_patch(Rectangle((mx0, z0 - PRESA - DISTANZ - MODULO_PCB), mx1 - mx0, MODULO_PCB, fc="#1a202c", ec="none"))
    ax.add_patch(Rectangle((mx0 + 3, z0 - PRESA - DISTANZ - MODULO_PCB - RJ45), mx1 - mx0 - 6, RJ45, fc="#cbd5e0", ec="#4a5568"))
    ax.text((mx0 + mx1) / 2, z0 - PRESA - DISTANZ - MODULO_PCB - RJ45 / 2, "RJ45", ha="center", va="center", fontsize=8)
    zs = BASE + SPALLA_H
    for x, _ in pioli_xy()[::2]:
        ax.add_patch(Rectangle((x - SPALLA_D / 2, BASE), SPALLA_D, SPALLA_H, fc="#8fb0d4", ec="#2b3d52"))
        ax.add_patch(Rectangle((x - PIOLO_D / 2, zs), PIOLO_D, PIOLO_H, fc="#8fb0d4", ec="#2b3d52"))
    ax.add_patch(Rectangle((MF_X0, zs), MF_L, 1.6, fc="#b7791f", ec="none"))
    ax.add_patch(Rectangle((MF_X0 + 3, zs + 1.6), 10, 11, fc="#2b6cb0", ec="none"))
    ax.text(MF_X0 + MF_L / 2 + 6, zs + 8, "schedina VBus", ha="center", fontsize=8)
    ax.annotate("", (40, BASE), (40, z0), arrowprops=dict(arrowstyle="<->", color="#c53030")); ax.text(42, BASE + ALTEZZA / 2, f"{ALTEZZA:.0f} mm".replace(".", ","), color="#c53030", fontsize=10, va="center")
    ax.text(60, -5, "fondo della scatola (base incollata)", ha="center", fontsize=8.5, color="#555")
    ax.set_xlim(-6, 126); ax.set_ylim(-9, z0 + 10); ax.set_aspect("equal"); ax.set_axis_off(); ax.set_title("Vista di fianco", fontsize=11)
    a3 = fig.add_axes([0.5, 0.0, 0.5, 1.0], projection="3d")
    a3.add_collection3d(Poly3DCollection(t.vertices[t.faces], facecolors="#8fb0d4", shade=True))
    lo, hi = t.bounds; c = (lo + hi) / 2; r = (hi - lo).max() / 2 * 0.72
    a3.set_xlim(c[0] - r, c[0] + r); a3.set_ylim(c[1] - r, c[1] + r); a3.set_zlim(c[2] - r, c[2] + r)
    a3.set_box_aspect((1, 1, 1)); a3.view_init(32, -62); a3.set_axis_off(); a3.set_title("Il pezzo (come si stampa)", fontsize=11)
    fig.savefig(path, dpi=120)


if __name__ == "__main__":
    qui = Path(__file__).parent
    t = save(supporto(), qui / "supporto_scheda.stl")
    print("supporto", "x".join(f"{v:.1f}" for v in t.extents), "mm", "chiuso" if t.is_watertight else "NON CHIUSO", f"altezza sotto la scheda {ALTEZZA:.1f} mm")
    print("pioli schedina VBus (x, y):", [(round(x, 1), round(y, 1)) for x, y in pioli_xy()],
          f"- spazio sopra la millefori fino alla scheda: {ALTEZZA - SPALLA_H - 1.6:.1f} mm")
    anteprima(t, qui / "anteprima.png")
