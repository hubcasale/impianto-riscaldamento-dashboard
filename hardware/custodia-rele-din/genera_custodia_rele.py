#!/usr/bin/env python3
"""Custodia da barra DIN (TH35) per il modulo rele' a 1 canale con optoisolatore (Songle SRD-03VDC-SL-C, scheda stretta).

Due pezzi, da stampare entrambi appoggiati sul fianco (cosi' il gancio della barra DIN viene robusto):
  guscio.stl     fondo, pareti, clip per la barra (gancio fisso sopra, linguetta a molla sotto), appoggi della scheda
  coperchio.stl  il fianco che chiude, a incastro: sei linguette a scatto (2 davanti, 2 dietro, 1 per testa), senza viti;
                 per aprirlo si fa leva con un cacciavite piatto tra coperchio e guscio

La scheda entra di fianco, con i morsetti a 230 V (COM/NC/NO) in basso e quelli di comando (DC+/DC-/IN) in alto.
I fili entrano dalle feritoie in alto e in basso; le viti dei morsetti si stringono dai fori sul davanti.
La scheda (70 x 17 mm) si infila di fianco: le due estremita' libere entrano nel piede della custodia, che la tiene ferma.
Le pareti di testa sono a filo delle morsettiere, cosi' il filo entra direttamente nel morsetto.
Uso:  python genera_custodia_rele.py   (servono manifold3d, trimesh, matplotlib)
"""
from pathlib import Path
import numpy as np
import trimesh
from manifold3d import Manifold, CrossSection, JoinType

# ---- misure della scheda (prese dalla scansione in scala reale del 26/11/2026) ----
PCB_L = 70.0     # lunghezza della scheda
PCB_W = 17.0     # larghezza della scheda (misurata 16,5-17)
PCB_T = 1.6      # spessore della scheda
H_RELE = 16.0    # altezza del rele' blu sopra la scheda
H_MORS = 14.6    # altezza delle morsettiere verdi sopra la scheda
RIENTRO = 4.5    # di quanto le morsettiere rientrano dalle estremita' della scheda (uguale ai due lati)
D_MORS = 10.5    # profondita' delle morsettiere alla base
VITE_M = 9.75    # distanza delle viti dei morsetti dalle estremita' della scheda
PASSO = 5.0      # passo tra i tre morsetti
PIN = 3.0        # spazio sotto la scheda per le saldature

# ---- custodia ---------------------------------------------------------------
T = 2.0          # spessore delle pareti
GIOCO = 0.3      # gioco attorno alla scheda
# linguette a scatto del coperchio
LING_L = 6.0     # larghezza
LING_S = 1.1     # spessore
LING_H = 7.2     # lunghezza (quanto scende lungo la parete)
LING_Z = 6.2     # distanza del dente dal bordo
DENTE = 0.45     # quanto il dente entra nella parete
BORDO = 1.5      # altezza del bordo del coperchio
BORDO_S = 1.6    # spessore del bordo del coperchio
# barra DIN TH35
RAIL = 35.0

Lc = PCB_L + 2 * GIOCO           # cavita', lungo la scheda
Wi = PCB_W + 2 * GIOCO           # cavita', in larghezza
ZP = T + 1.0 + PIN               # faccia inferiore della scheda (fondo spesso T+1)
ZT = ZP + PCB_T
Z_HIGH = ZT + max(H_RELE, H_MORS) + 0.8   # soffitto
Y0, Y1 = -Lc / 2, Lc / 2


def rect(x0, y0, x1, y1):
    return CrossSection([[(x0, y0), (x1, y0), (x1, y1), (x0, y1)]])


FA = RIENTRO - 0.3               # la parete di testa sta a contatto della morsettiera (0,3 mm di gioco)
Z_PIEDE = ZT + 0.25 + 1.6        # altezza della parte bassa che ospita le estremita' della scheda


def profilo_esterno():
    """Sagoma vista di fianco: X = lungo la scheda (verticale sul quadro), Y = profondita' dalla barra.
    Parte alta: chiusa a filo delle morsettiere, cosi' il filo entra subito nel morsetto.
    Parte bassa (piede): piu' lunga, ospita le estremita' della scheda."""
    return rect(Y0 + FA - T, 0, Y1 - FA + T, Z_HIGH + T) + rect(Y0 - T, 0, Y1 + T, Z_PIEDE)


def cavita():
    c = rect(Y0 + FA, T + 1.0, Y1 - FA, Z_HIGH) + rect(Y0, T + 1.0, Y1, ZT + 0.25)
    # appoggi sotto le estremita' della scheda (sopra la tiene il piede)
    c -= rect(Y0, T + 1.0, Y0 + FA, ZP - 0.15) + rect(Y1 - FA, T + 1.0, Y1, ZP - 0.15)
    return c


# Profilo della clip: gancio fisso in alto, linguetta a molla zigrinata in basso (si tira verso il basso per sganciare).
# Ricavato dal modello "relay_din_rail_mount.stl" indicato dall'utente. X = lungo la scheda (0 = centro della barra),
# Y = profondita' (0 = retro della custodia, la falda della barra appoggia a Y = -DIST_BARRA).
DIST_BARRA = 6.0
CLIP = [(-30.13, -6.11), (-29.86, -5.31), (-29.28, -4.92), (-28.00, -4.33), (-26.64, -3.98), (-25.23, -3.86), (-23.83, -4.00), (-19.09, -5.31), (-18.97, -5.25), (-18.39, -4.62), (-17.85, -3.89), (-17.38, -3.10), (-17.00, -2.27), (-16.62, -0.97), (-16.63, -0.74), (-16.81, -0.31), (-16.97, -0.14), (-17.19, 0.00), (-23.43, 0.01), (-23.72, 0.11), (-23.98, 0.29), (-24.13, 0.50), (22.73, 0.50), (22.73, -0.11), (22.33, -0.27), (22.00, -0.48), (21.70, -0.73), (21.44, -1.03), (21.24, -1.37), (21.09, -1.73), (21.00, -2.11), (20.97, -6.82), (20.93, -7.29), (20.82, -7.75), (20.64, -8.19), (20.39, -8.59), (20.08, -8.95), (19.72, -9.25), (19.31, -9.50), (18.87, -9.68), (18.41, -9.78), (14.25, -9.82), (14.00, -9.57), (14.00, -8.32), (14.49, -7.73), (17.50, -7.20), (17.50, -6.00), (13.30, -5.98), (13.06, -5.92), (12.63, -5.70), (12.30, -5.34), (10.07, -0.66), (9.92, -0.47), (9.53, -0.17), (9.07, -0.02), (-7.61, -0.02), (-8.07, -0.17), (-8.46, -0.47), (-8.61, -0.66), (-10.72, -5.13), (-10.99, -5.53), (-11.17, -5.70), (-11.60, -5.92), (-11.84, -5.98), (-16.00, -6.00), (-16.29, -5.55), (-13.70, 0.00), (-14.68, -0.00), (-15.05, -0.31), (-15.23, -0.74), (-15.46, -1.76), (-15.79, -2.75), (-16.23, -3.71), (-16.77, -4.61), (-17.39, -5.45), (-18.10, -6.22), (-18.10, -7.21), (-16.50, -7.20), (-16.00, -7.68), (-16.00, -8.10), (-16.60, -9.17), (-17.08, -9.55), (-19.70, -9.91), (-20.17, -10.08), (-20.57, -9.22), (-20.14, -8.97), (-20.74, -8.12), (-21.12, -8.44), (-21.79, -7.77), (-21.47, -7.38), (-22.32, -6.79), (-22.57, -7.22), (-23.43, -6.82), (-23.26, -6.35), (-24.26, -6.08), (-24.35, -6.57), (-25.30, -6.49), (-25.30, -5.99), (-26.33, -6.08), (-26.24, -6.57), (-27.16, -6.82), (-27.33, -6.35), (-28.27, -6.79), (-28.02, -7.22), (-28.80, -7.77)]


def ganci():
    return CrossSection([CLIP[::-1]])


def box(x0, x1, y0, y1, z0, z1):
    return Manifold.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])


def linguette():
    """(asse normale alla parete, verso, quota della parete, centro lungo la parete). Posti liberi da fori e dalla clip."""
    yp = (1.2 + Z_PIEDE - 1.2) / 2
    return [("y", +1, Z_HIGH + T, -10.0), ("y", +1, Z_HIGH + T, 10.0),      # davanti, tra le due morsettiere
            ("y", -1, 0.0, 29.5), ("y", -1, 0.0, -33.5),                    # dietro, sopra e sotto la clip
            ("x", +1, Y1 + T, yp), ("x", -1, Y0 - T, yp)]                   # teste del piede


def _lungo(asse, verso, quota, centro, n0, n1, mezza, z0, z1):
    """Scatola riferita alla parete: n = distanza dalla faccia esterna (positiva verso fuori)."""
    a, b = sorted((quota + verso * n0, quota + verso * n1))
    if asse == "y":
        return box(centro - mezza, centro + mezza, a, b, z0, z1)
    return box(a, b, centro - mezza, centro + mezza, z0, z1)


def _dente(asse, verso, quota, centro, z):
    r = 0.8
    c = Manifold.cylinder(LING_L, r, r, 24).translate([0, 0, -LING_L / 2])
    n = quota + verso * (0.25 - (DENTE + 0.25) + r)
    if asse == "y":
        return c.rotate([0, 90, 0]).translate([centro, n, z])
    return c.rotate([90, 0, 0]).translate([n, centro, z])


def guscio():
    est = profilo_esterno()
    m = (est + ganci()).extrude(T + Wi)
    m -= cavita().extrude(Wi + 1).translate([0, 0, T])
    zc = T + Wi / 2
    for k in (-1, 0, 1):
        z = zc + k * PASSO
        # feritoie dei fili nelle pareti di testa, a filo delle morsettiere
        m -= box(Y0 + FA - T - 1, Y0 + FA + 1, Z_PIEDE + 0.2, ZT + 8.0, z - 2.2, z + 2.2)
        m -= box(Y1 - FA - 1, Y1 - FA + T + 1, Z_PIEDE + 0.2, ZT + 8.0, z - 2.2, z + 2.2)
        # fori per il cacciavite sopra le viti dei morsetti
        for y in (-PCB_L / 2 + VITE_M, PCB_L / 2 - VITE_M):
            m -= Manifold.cylinder(T + 2, 2.3, 2.3, 32).rotate([-90, 0, 0]).translate([y, Z_HIGH - 1, z])
    H = T + Wi
    for asse, verso, quota, centro in linguette():      # sedi dei denti
        m -= _lungo(asse, verso, quota, centro, -(DENTE + 0.15), 0.2, LING_L / 2 + 0.5, H - LING_Z - 0.9, H - LING_Z + 0.9)
    return m


def coperchio(montato=False):
    """Stampato con la piastra sul piano e il bordo verso l'alto."""
    est = profilo_esterno()
    davanti = rect(-200, 0.4, 200, 200)                      # il bordo non gira sul retro: li' c'e' la barra
    largo = est.offset(BORDO_S + 0.25, JoinType.Miter)
    m = (largo ^ rect(-200, 0, 200, 200)).extrude(T)
    m += ((largo - est.offset(0.25, JoinType.Miter)) ^ davanti).extrude(BORDO).translate([0, 0, T])
    for asse, verso, quota, centro in linguette():
        m += _lungo(asse, verso, quota, centro, 0.25, 0.25 + LING_S, LING_L / 2, 0, T + LING_H)
        m += _dente(asse, verso, quota, centro, T + LING_Z)
    if montato:      # nella posizione di montaggio sul guscio (serve solo per il controllo delle interferenze)
        return m.mirror([0, 0, 1]).translate([0, 0, 2 * T + Wi])
    return m.mirror([1, 0, 0])   # il pezzo da stampare: capovolto sul piano, quindi speculare


def save(m, path):
    mesh = m.to_mesh()
    t = trimesh.Trimesh(vertices=np.asarray(mesh.vert_properties)[:, :3], faces=np.asarray(mesh.tri_verts))
    t.export(path)
    return t


def anteprima(parts, path):
    """A sinistra la sezione di fianco con la scheda e la barra DIN, a destra i due pezzi in 3D."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection
    fig = plt.figure(figsize=(13, 6.2))
    ax = fig.add_axes([0.03, 0.05, 0.42, 0.88])
    corpo = (profilo_esterno() + ganci()) - cavita()
    for poly in corpo.to_polygons():
        ax.fill(poly[:, 1], poly[:, 0], fc="#b8cbe0", ec="#2b3d52", lw=1.0)
    for poly in cavita().to_polygons():
        ax.fill(poly[:, 1], poly[:, 0], fc="white", ec="#2b3d52", lw=1.0)
    r = RAIL / 2; f = -DIST_BARRA
    ax.add_patch(Rectangle((f - 1.0, -r), 1.0, 5, fc="#888", ec="none")); ax.add_patch(Rectangle((f - 1.0, r - 5), 1.0, 5, fc="#888", ec="none"))
    ax.add_patch(Rectangle((f - 7.5, -r + 5), 1.0, RAIL - 10, fc="#888", ec="none"))
    ax.add_patch(Rectangle((f - 7.5, -r + 5), 7.5, 1.0, fc="#888", ec="none")); ax.add_patch(Rectangle((f - 7.5, r - 6), 7.5, 1.0, fc="#888", ec="none"))
    ax.text(f - 9, 0, "barra DIN", rotation=90, va="center", ha="right", fontsize=8, color="#555")
    ax.annotate("linguetta a molla:\ntirare giù per sganciare", (f - 6, -r - 8), (f - 4, Y0 - 13), fontsize=8, arrowprops=dict(arrowstyle="->", color="#555"), color="#555", ha="center")
    ax.add_patch(Rectangle((ZP, -PCB_L / 2), PCB_T, PCB_L, fc="#2f855a", ec="none"))
    ax.add_patch(Rectangle((ZT, -PCB_L / 2 + RIENTRO), H_MORS, D_MORS, fc="#68d391", ec="#276749")); ax.add_patch(Rectangle((ZT, PCB_L / 2 - RIENTRO - D_MORS), H_MORS, D_MORS, fc="#68d391", ec="#276749"))
    ax.add_patch(Rectangle((ZT, -PCB_L / 2 + 16.5), H_RELE, 18.5, fc="#63b3ed", ec="#2b6cb0"))
    ax.text(ZT + H_RELE / 2, -PCB_L / 2 + 26, "relè", ha="center", va="center", fontsize=8)
    ax.annotate("230 V: COM, NC, NO\n(fili da sotto)", (ZT + 5, Y0 + FA - T), (ZT + 16, Y0 - 9), fontsize=8, arrowprops=dict(arrowstyle="->", color="#742a2a"), color="#742a2a")
    ax.annotate("comando: DC+, DC−, IN\n(fili da sopra)", (ZT + 5, Y1 - FA + T), (ZT + 16, Y1 + 5), fontsize=8, arrowprops=dict(arrowstyle="->", color="#276749"), color="#276749")
    ax.annotate("fori per il cacciavite", (Z_HIGH + T, PCB_L / 2 - VITE_M), (Z_HIGH + 7, PCB_L / 2 - 22), fontsize=8, arrowprops=dict(arrowstyle="->", color="#555"), color="#555")
    ax.set_aspect("equal"); ax.set_xlim(-24, 50); ax.set_ylim(Y0 - 16, Y1 + 16); ax.set_axis_off()
    ax.set_title("Sezione di fianco (montata sul quadro)", fontsize=11)
    for i, (nome, t, vista) in enumerate(parts):
        a3 = fig.add_axes([0.46 + i * 0.27, 0.05, 0.27, 0.88], projection="3d")
        a3.add_collection3d(Poly3DCollection(t.vertices[t.faces], facecolors="#8fb0d4", shade=True))
        lo, hi = t.bounds; c = (lo + hi) / 2; rr = (hi - lo).max() / 2 * 0.62
        a3.set_xlim(c[0] - rr, c[0] + rr); a3.set_ylim(c[1] - rr, c[1] + rr); a3.set_zlim(c[2] - rr, c[2] + rr)
        a3.set_box_aspect((1, 1, 1)); a3.view_init(*vista); a3.set_axis_off(); a3.set_title(nome, fontsize=11)
    fig.savefig(path, dpi=120)


if __name__ == "__main__":
    qui = Path(__file__).parent
    g = save(guscio(), qui / "guscio.stl"); c = save(coperchio(), qui / "coperchio.stl")
    urto = (guscio() ^ coperchio(montato=True)).volume()
    print(f"interferenza coperchio/guscio: {urto:.2f} mm3")
    for n, t in (("guscio", g), ("coperchio", c)):
        print(n, "x".join(f"{v:.1f}" for v in t.extents), "mm", "chiuso" if t.is_watertight else "NON CHIUSO")
    anteprima([("guscio (come si stampa)", g, (50, -60)), ("coperchio (come si stampa)", c, (50, -60))], qui / "anteprima.png")
