import math, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Rectangle, Circle
import kokpit_layout as K
fig = plt.figure(figsize=(18, 10), facecolor="#14161a")
def ax_(pos, title):
    a = fig.add_axes(pos, facecolor="#1c1f24"); a.set_title(title, color="w", fontsize=12); a.tick_params(colors="#aaa", labelsize=8)
    for s in a.spines.values(): s.set_color("#555")
    a.set_aspect("equal"); a.grid(color="#2a2e35", lw=0.5); return a
# 1) ON GORUNUS (iceriden bakis: sol=CDR +Y)
a = ax_([0.02, 0.08, 0.47, 0.84], "ÖN DUVAR (içeriden bakış) — ölçüler m, sol = Komutan (+Y)")
R = K.RI_CAP; cz = K.CAB_C[2]
oct_ = [(-(R*math.cos(math.radians(22.5+45*k))), cz + R*math.sin(math.radians(22.5+45*k))) for k in range(8)]
a.add_patch(Polygon(oct_, fill=False, ec="#8aa", lw=2, label="iç ön kapak (sekizgen)"))
for s in (1, -1):
    w = K.WIN; P = [(-s*w["y_ust"][0], w["ust_z"]), (-s*w["y_ust"][1], w["ust_z"]), (-s*w["y_alt"][1], w["alt_z"]), (-s*w["y_alt"][0], w["alt_z"])]
    a.add_patch(Polygon(P, fc="#2b5f86", ec="#7cc4ff", lw=2, alpha=0.8))
a.add_patch(Rectangle((-0.40, 3.62), 0.80, 0.81, fill=False, ec="#f2a541", ls="--", lw=1.5)); a.text(0, 3.70, "ÖN KAPAK (hatch)\n0.81 x 0.81", color="#f2a541", ha="center", fontsize=8)
cols = {"TARIHI": "#9fd18b", "KURGU": "#e07ad6"}
for n, (y0, y1, z0, z1, eg, d, ic, tur) in K.PANELS.items():
    c = cols["KURGU" if tur.startswith("KURGU") else "TARIHI"]
    a.add_patch(Rectangle((-y1, z0), y1-y0, z1-z0, fc=c, alpha=0.35, ec=c, lw=1.5))
    a.text(-(y0+y1)/2, (z0+z1)/2, n.replace("_", "\n", 1) + f"\n{abs(y1-y0):.2f}x{z1-z0:.2f}", color="w", ha="center", va="center", fontsize=7)
a.axhline(K.Z_FLOOR, color="#c96", lw=2); a.text(0.9, K.Z_FLOOR+0.02, f"zemin z={K.Z_FLOOR}", color="#c96", fontsize=8, ha="right")
for e, n in ((K.EYE_CDR, "göz CDR"), (K.EYE_LMP, "göz LMP")):
    a.plot(-e[1], e[2], "o", color="#ffef5a"); a.text(-e[1], e[2]+0.03, n + f" z={e[2]:.2f}", color="#ffef5a", ha="center", fontsize=8)
for n, (p, ic, t) in K.OTHER.items():
    if n.startswith(("ACA", "TTCA", "AOT")):
        a.plot(-p[1], p[2], "s", color="#ff7b5a"); a.text(-p[1], p[2]-0.05, n, color="#ff7b5a", ha="center", fontsize=7)
a.set_xlim(-1.15, 1.15); a.set_ylim(3.5, 5.7); a.set_xlabel("← CDR (+Y)          y (m)          LMP (−Y) →", color="#ccc")
# 2) USTTEN
b = ax_([0.52, 0.52, 0.46, 0.42], "ÜSTTEN GÖRÜNÜŞ (+X ileri ↑)")
cab = [(-1.035, 0.15), (-1.035, 1.25), (-0.83, 1.40), (0.83, 1.40), (1.035, 1.25), (1.035, 0.15)]
b.add_patch(Polygon(cab, fill=False, ec="#8aa", lw=2)); b.add_patch(Rectangle((-1.10, -0.80), 2.20, 0.95, fill=False, ec="#8aa", lw=1.5, ls="--"))
b.text(0, -0.35, "ORTA BÖLÜM (motor kapağı, ECS, tünel kapağı üstte)", color="#ccc", ha="center", fontsize=8)
for n, (x0, x1, z0, z1, duv, ic, tur) in K.SIDE.items():
    yy = 1.0 if "+Y" in duv else -1.0
    b.add_patch(Rectangle((-yy - 0.04 if yy > 0 else -yy, x0), 0.04, x1-x0, fc="#9fd18b", alpha=0.6)); b.text(-yy*0.80, (x0+x1)/2, n.replace("_", "\n", 1), color="w", fontsize=7, ha="center")
for e in (K.EYE_CDR, K.EYE_LMP):
    b.plot(-e[1], e[0], "o", color="#ffef5a"); b.add_patch(Circle((-e[1], e[0]), 0.28, fill=False, ec="#ffef5a", ls=":"))
for n, (p, ic, t) in K.OTHER.items():
    if n.startswith(("ACA", "TTCA")): b.plot(-p[1], p[0], "s", color="#ff7b5a")
b.set_xlim(-1.3, 1.3); b.set_ylim(-0.95, 1.55)
# 3) YAN KESIT
c = ax_([0.52, 0.06, 0.46, 0.40], "YAN KESİT (CDR, y=+0.40) — görüş hattı")
c.plot([0.15, 1.25, 1.40, 1.40, 1.25, 0.15], [K.Z_CEIL, K.Z_CEIL, 5.30, 3.80, 3.52, 3.52], color="#8aa", lw=2)
c.axhline(K.Z_FLOOR, color="#c96", lw=2, xmax=0.75)
c.add_patch(Rectangle((1.38, K.WIN["alt_z"]), 0.04, K.WIN["ust_z"]-K.WIN["alt_z"], fc="#2b5f86", ec="#7cc4ff"))
e = K.EYE_CDR; c.plot(e[0], e[2], "o", color="#ffef5a")
for zt in (K.WIN["ust_z"], K.WIN["alt_z"]):
    k = (zt - e[2]) / (1.42 - e[0]); c.plot([e[0], 2.2], [e[2], e[2] + k*(2.2-e[0])], color="#ffef5a", lw=0.8, ls="--")
ang = math.degrees(math.atan2(e[2]-K.WIN["alt_z"], 1.42-e[0])); c.text(1.5, 4.55, f"pencere alt kenarına\nbakış −{ang:.0f}°", color="#ffef5a", fontsize=8)
c.plot([1.40-0.20*math.sin(math.radians(18)), 1.40], [4.45, 4.72], color="#9fd18b", lw=4); c.text(1.05, 4.62, "P1", color="#9fd18b")
c.plot([1.22, 1.33], [4.46, 4.68], color="#9fd18b", lw=4)
c.text(0.2, 3.85, f"zemin→tavan {K.Z_CEIL-K.Z_FLOOR:.2f} m\ngöz yüksekliği {K.EYE_H} m (ayakta, kemerli)", color="#ccc", fontsize=8)
c.set_xlim(0.0, 2.2); c.set_ylim(3.4, 5.7)
fig.text(0.01, 0.97, "AETHER9 KOKPİT v3 — YERLEŞİM PLANI (dış gövdeyle aynı koordinat; yeşil = Apollo LM karşılığı var, mor = Aether9 kurgusu)", color="w", fontsize=13)
fig.savefig("/tmp/A9_Kokpit_Yerlesim.png", dpi=110)
