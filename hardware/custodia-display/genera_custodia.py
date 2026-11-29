#!/usr/bin/env python3
"""Custodia del display ESP32 2,8" (ELEGOO "ESP32-32E", scheda 86 x 50 mm) da avvitare sul coperchio della scatola.

Due pezzi da stampare, piu' la dima per forare il coperchio:
  cornice.stl   la cornice esterna: il display ci entra a faccia in giu', nessuna vite sul davanti
  pressore.stl  il telaio che sta tra il retro della scheda e il coperchio e tiene ferma la scheda
  dima.pdf      i quattro fori delle viti e il foro del cavo, in scala 1:1 (stampare al 100 %)

Le viti (M3 autofilettanti o da plastica, 4 pezzi) entrano dall'interno del coperchio e mordono nella cornice.
TUTTE le misure del display qui sotto sono quelle dichiarate per questo tipo di scheda: vanno controllate col calibro
quando arriva, poi si rilancia lo script.   Uso:  python genera_custodia.py   (servono manifold3d, trimesh, matplotlib)
"""
from pathlib import Path
import numpy as np
import trimesh
from manifold3d import Manifold, CrossSection, JoinType

# ---- misure del display (DA CONTROLLARE) ------------------------------------
PCB_L = 86.0        # lunghezza della scheda
PCB_W = 50.0        # larghezza della scheda
PCB_T = 1.6         # spessore della scheda
PANEL_H = 4.0       # quanto sporge il vetro (LCD + touch) dalla faccia della scheda
REAR = 7.0          # spazio dietro la scheda per il componente piu' alto (connettori, modulo ESP32)
ACTIVE_L = 57.6     # area visibile, lato lungo
ACTIVE_W = 43.2     # area visibile, lato corto
WIN_OFF_L = 0.0     # spostamento della finestra rispetto al centro della scheda, lungo il lato lungo (+ = verso destra)
WIN_OFF_W = 0.0     # idem lungo il lato corto
CORNER = 7.0        # lato dei quadratini liberi da componenti agli angoli della scheda (dove preme il pressore)

# ---- custodia ---------------------------------------------------------------
CLEAR = 0.3         # gioco attorno alla scheda
WALL = 2.4          # pareti lunghe
FRONT = 1.6         # spessore del frontale
WIN_MARGIN = 1.0    # bordo in piu' attorno all'area visibile
EAR = 9.0           # blocchi pieni alle due estremita', dove mordono le viti
SCREW_PILOT = 2.6   # foro per vite M3 autofilettante (4,0 per inserti a caldo M3)
SCREW_DEPTH = 10.0
SCREW_DY = 18.0     # distanza delle viti dall'asse lungo
LID_HOLE = 3.5      # foro passante nel coperchio per le viti
CABLE_HOLE = 14.0   # foro del cavo nel coperchio
RADIUS = 3.0        # raccordo degli spigoli verticali

H = FRONT + PANEL_H + PCB_T + REAR
OUT_L = PCB_L + 2 * CLEAR + 2 * EAR
OUT_W = PCB_W + 2 * CLEAR + 2 * WALL
SCREW_X = PCB_L / 2 + CLEAR + EAR / 2
SCREWS = [(sx * SCREW_X, sy * SCREW_DY) for sx in (-1, 1) for sy in (-1, 1)]


def box(l, w, h, z=0.0, x=0.0, y=0.0):
    return Manifold.cube([l, w, h], True).translate([x, y, z + h / 2])


def rounded(l, w, h, r):
    return CrossSection.square([l - 2 * r, w - 2 * r], True).offset(r, JoinType.Round, 2.0, 48).extrude(h)


def cornice():
    body = rounded(OUT_L, OUT_W, H, RADIUS)
    # finestra svasata verso l'esterno (lato piano di stampa), cosi' il dito arriva ai bordi del touch
    wl, ww = ACTIVE_L + 2 * WIN_MARGIN, ACTIVE_W + 2 * WIN_MARGIN
    big = CrossSection.square([wl + 2 * FRONT, ww + 2 * FRONT], True)
    win = big.extrude(FRONT + 0.02, 0, 0.0, (wl / (wl + 2 * FRONT), ww / (ww + 2 * FRONT))).translate([WIN_OFF_L, WIN_OFF_W, -0.01])
    pocket = box(PCB_L + 2 * CLEAR, PCB_W + 2 * CLEAR, H, z=FRONT)
    out = body - win - pocket
    for x, y in SCREWS:
        out -= Manifold.cylinder(SCREW_DEPTH + 0.01, SCREW_PILOT / 2, SCREW_PILOT / 2, 32).translate([x, y, H - SCREW_DEPTH])
    return out


def pressore():
    """Telaio sottile contro il coperchio con quattro piedini che premono sugli angoli della scheda."""
    l, w = PCB_L - 0.4, PCB_W - 0.4
    plate_t, strip = 1.2, 4.0
    plate = box(l, w, plate_t) - box(l - 2 * strip, w - 2 * strip, plate_t + 1, z=-0.5)
    out = plate
    leg_h = REAR - 0.1
    for sx in (-1, 1):
        for sy in (-1, 1):
            out += box(CORNER, CORNER, leg_h, x=sx * (l - CORNER) / 2, y=sy * (w - CORNER) / 2)
    return out


def save(m, path):
    mesh = m.to_mesh()
    t = trimesh.Trimesh(vertices=np.asarray(mesh.vert_properties)[:, :3], faces=np.asarray(mesh.tri_verts), process=True)
    assert t.is_watertight, path
    t.export(path)
    return t


def dima(path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Circle, Rectangle
    fig = plt.figure(figsize=(210 / 25.4, 297 / 25.4))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(-105, 105); ax.set_ylim(-148.5, 148.5); ax.set_aspect("equal"); ax.axis("off")
    ax.add_patch(Rectangle((-OUT_L / 2, -OUT_W / 2), OUT_L, OUT_W, fill=False, lw=0.8))
    ax.add_patch(Rectangle((-PCB_L / 2, -PCB_W / 2), PCB_L, PCB_W, fill=False, lw=0.4, ls="--"))
    for x, y in SCREWS:
        ax.add_patch(Circle((x, y), LID_HOLE / 2, fill=False, lw=0.8))
        ax.plot([x - 4, x + 4], [y, y], "k", lw=0.3); ax.plot([x, x], [y - 4, y + 4], "k", lw=0.3)
    ax.add_patch(Circle((0, 0), CABLE_HOLE / 2, fill=False, lw=0.8))
    ax.plot([-5, 5], [0, 0], "k", lw=0.3); ax.plot([0, 0], [-5, 5], "k", lw=0.3)
    ax.plot([-50, 50], [-60, -60], "k", lw=0.8)
    for x in (-50, 50):
        ax.plot([x, x], [-62, -58], "k", lw=0.8)
    ax.text(0, -66, "controllo della scala: questo tratto deve misurare 100 mm", ha="center", fontsize=8)
    ax.text(0, OUT_W / 2 + 6, f"Dima di foratura del coperchio (vista dall'ESTERNO) - cornice {OUT_L:.1f} x {OUT_W:.1f} mm", ha="center", fontsize=9)
    ax.text(0, OUT_W / 2 + 12, f"4 fori da {LID_HOLE} mm (viti M3, interasse {2 * SCREW_X:.1f} x {2 * SCREW_DY:.1f} mm) e un foro da {CABLE_HOLE:.0f} mm per il cavo", ha="center", fontsize=8)
    ax.text(0, -80, "Stampare al 100 % (senza «adatta alla pagina»). Tratteggio: la scheda del display.", ha="center", fontsize=8)
    fig.savefig(path)


def anteprima(parts, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection
    fig = plt.figure(figsize=(11, 5))
    for i, (title, t, elev, azim) in enumerate(parts):
        ax = fig.add_subplot(1, len(parts), i + 1, projection="3d")
        ax.add_collection3d(Poly3DCollection(t.vertices[t.faces], facecolor="#6b8fb5", edgecolor="#2b3d52", linewidths=0.15))
        lo, hi = t.bounds
        c, r = (lo + hi) / 2, (hi - lo).max() / 2
        ax.set_xlim(c[0] - r, c[0] + r); ax.set_ylim(c[1] - r, c[1] + r); ax.set_zlim(c[2] - r, c[2] + r)
        ax.view_init(elev, azim); ax.set_axis_off(); ax.set_title(title, fontsize=10)
    fig.tight_layout(); fig.savefig(path, dpi=130)


if __name__ == "__main__":
    here = Path(__file__).parent
    c = save(cornice(), here / "cornice.stl")
    p = save(pressore(), here / "pressore.stl")
    dima(here / "dima.pdf")
    anteprima([("Cornice, davanti", c, -60, -60), ("Cornice, retro (lato coperchio)", c, 55, -60), ("Pressore", p, 40, -60)], here / "anteprima.png")
    print(f"cornice {OUT_L:.1f} x {OUT_W:.1f} x {H:.1f} mm, viti a x=±{SCREW_X:.1f} y=±{SCREW_DY:.1f}")
    print(f"pressore {PCB_L - 0.4:.1f} x {PCB_W - 0.4:.1f} x {REAR - 0.1:.1f} mm")
