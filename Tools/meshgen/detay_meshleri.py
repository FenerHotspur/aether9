# Aether-9 kokpit mekanik detayları (adım 12). Birimler: UE cm, X ileri (pencere), Y sağ, Z yukarı.
# kokpit_meshleri.py yardımcılarını kullanır. Köşe rengi R = sabit iç mekân AO tahmini (kabin içi).
#   SM_A9_SigortaPaneli   : 40x30 perçinli taban plakası + etiket şeritleri (yan konsol üstü)
#   SM_A9_Sigorta_Bas     : 3x8 devre kesici başlığı (siyah bakalit, çekilip itilen tip)
#   SM_A9_Sigorta_Halka   : başlıkların beyaz renk halkaları (kesik durumda görünen bant)
#   SM_A9_SalterKoruma    : şalter koruma barı (iki dikme + pilot tarafında yatay çubuk)
#   SM_A9_KabloDemeti     : 200 cm, 7 telli, örgülü demet; 25 cm'de bir kelepçe noktası, aralarda sarkma
#   SM_A9_KabloKelepce    : demetin P-kelepçeleri ve duvar vidaları
#   SM_A9_Kadran_Bilezik  : derin kadran bileziği (kadran yüzü 2.7 cm içeride kalır)
#   SM_A9_Kadran_Cam      : hafif bombeli kadran camı
#   SM_A9_KonsolPercin    : yan konsol üst plakasının çevresinde 4 cm aralıklı perçin sırası
import os, sys, math
import numpy as np, trimesh
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "out_detay")
src = open(os.path.join(HERE, "kokpit_meshleri.py"), encoding="utf-8").read()
head = src.split("# ------------------------------------------------------------------ kabuk ve konsollar")[0]
_argv = sys.argv; sys.argv = [sys.argv[0], OUT]
exec(compile(head, "kokpit_meshleri_yardimci", "exec"))
sys.argv = _argv
import glbio

def tube(path, r, sections=8):
    """Çoklu çizgi boyunca yumuşak normalli boru (paralel taşıma çerçevesi)."""
    P = np.asarray(path, float)
    T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    up = np.array([0, 0, 1.0]) if abs(T[0][2]) < 0.9 else np.array([0, 1.0, 0])
    Nv = np.cross(T[0], up); Nv /= np.linalg.norm(Nv)
    V, Nn, UV = [], [], []
    acc = 0.0
    for i, (p, t) in enumerate(zip(P, T)):
        if i > 0:
            Nv = Nv - t * np.dot(Nv, t); Nv /= np.linalg.norm(Nv)
            acc += np.linalg.norm(P[i] - P[i - 1])
        B = np.cross(t, Nv)
        for k in range(sections + 1):
            a = 2 * np.pi * k / sections
            d = np.cos(a) * Nv + np.sin(a) * B
            V.append(p + d * r); Nn.append(d); UV.append([acc * 0.01 * 3.0, k / sections * 0.3])
    F = []
    S = sections + 1
    for i in range(len(P) - 1):
        for k in range(sections):
            a = i * S + k; b = a + 1; c = a + S; d = c + 1
            F += [[a, c, b], [b, c, d]]
    return Part(V, F, Nn, UV)

# ------------------------------------------------------------------ devre kesici paneli
BRK = [(x, y) for x in (-13.0, 0.0, 13.0) for y in np.linspace(-10.5, 10.5, 8)]   # (X satır, Y sütun)
def sigorta():
    P = [chamfer_box((40, 30, 1.2), (0, 0, 0), 0.35)]
    for x in (-17.6, -4.6, 8.4):                                      # etiket şeritleri (her satırın pilot tarafında)
        P.append(chamfer_box((2.2, 27, 0.25), (x, 0, 0.72), 0.08))
    edge = [(x, y) for x in np.arange(-18, 18.1, 4.0) for y in (-13.8, 13.8)] + [(x, y) for x in (-18.6, 18.6) for y in np.arange(-11.5, 11.6, 4.6)]
    P += [cylinder(0.42, 0.45, (x, y, 0.75), sections=8, r_top=0.25) for x, y in edge]     # perçin başı (kubbe)
    for x, y in BRK:                                                   # altıgen gövde somunları (plakaya gömülü)
        P.append(cylinder(1.05, 0.5, (x, y, 0.85), sections=6, smooth=False))
    save("SM_A9_SigortaPaneli", P)
    save("SM_A9_Sigorta_Bas", [cylinder(0.78, 1.5, (x, y, 2.35), sections=14) for x, y in BRK] +
         [cylinder(0.62, 0.35, (x, y, 3.2), sections=14, r_top=0.48) for x, y in BRK])
    save("SM_A9_Sigorta_Halka", [cylinder(0.80, 0.42, (x, y, 1.33), sections=14) for x, y in BRK])
sigorta()

# ------------------------------------------------------------------ şalter koruma barı (şalter pivotuna göre)
def koruma():
    P = []
    for y in (-5.2, 5.2):
        P.append(chamfer_box((6.4, 0.45, 7.4), (-0.6, y, 1.7), 0.12))            # dikme plakası (raf üstü z=-2)
        P.append(chamfer_box((7.2, 1.6, 0.5), (-0.6, y, -1.75), 0.12))           # ayak flanşı
        P.append(cylinder(0.32, 0.35, (-3.0, y, -1.45), sections=8))             # vida
        P.append(cylinder(0.32, 0.35, (1.8, y, -1.45), sections=8))
    P.append(cylinder(0.38, 10.9, (-3.6, 0, 5.0), axis="y", sections=12))         # pilot tarafı yatay çubuk
    save("SM_A9_SalterKoruma", P)
koruma()

# ------------------------------------------------------------------ kablo demeti (+X boyunca, duvara z'de kelepçeli)
def kablo():
    L, span, sag = 200.0, 25.0, 2.2
    xs = np.linspace(0, L, 161)
    rng = np.random.default_rng(7)
    wires = [(0.0, 0.0, 0.62)] + [(0.95 * math.cos(a), 0.95 * math.sin(a), rng.uniform(0.36, 0.5)) for a in np.linspace(0, 2 * np.pi, 6, endpoint=False)]
    P = []
    for i, (oy, oz, r) in enumerate(wires):
        tw = 2 * np.pi * xs / 140.0                                        # hafif bükülme (örgü)
        y = oy * np.cos(tw) - oz * np.sin(tw)
        z = oy * np.sin(tw) + oz * np.cos(tw)
        sagz = -sag * np.sin(np.pi * (xs % span) / span) ** 2
        P.append(tube(np.c_[xs - L / 2, y, z + sagz], r, sections=7))
    save("SM_A9_KabloDemeti", P)
    C = []
    for x in np.arange(0, L + 0.1, span) - L / 2:                          # P-kelepçe: halka + duvar dili + vida
        C.append(ring(1.75, 2.15, 1.6, (x, 0, 0), axis="x", sections=16))
        C.append(chamfer_box((1.6, 1.2, 3.0), (x, -2.4, -2.2), 0.15))
        C.append(cylinder(0.38, 0.5, (x, -3.05, -3.0), axis="y", sections=8))
    save("SM_A9_KabloKelepce", C)
kablo()

# ------------------------------------------------------------------ derin kadran bileziği + cam (kadran gövdesi yereli, ön -X)
def kadran_derin():
    P = [ring(4.95, 6.35, 2.3, (-1.75, 0, 0), axis="x", sections=36),
         ring(4.75, 5.05, 0.5, (-2.65, 0, 0), axis="x", sections=36)]       # camı tutan iç dudak
    P += screws_x([(5.75 * math.cos(a), 5.75 * math.sin(a)) for a in (0.0, 2.094, 4.189)], -2.95, 0.3, 0.25)
    save("SM_A9_Kadran_Bilezik", P)
    # Bombeli cam disk (-X'e bakar)
    rings_, segs = 6, 36
    V, N, UV, F = [], [], [], []
    for j in range(rings_ + 1):
        rr = 4.9 * j / rings_
        for i in range(segs):
            a = 2 * np.pi * i / segs
            bul = 0.35 * (1 - (rr / 4.9) ** 2)
            V.append([-2.45 - bul, rr * np.cos(a), rr * np.sin(a)])
            n = np.array([-1.0, 0.7 * rr / 24.0 * np.cos(a), 0.7 * rr / 24.0 * np.sin(a)]); N.append(n / np.linalg.norm(n))
            UV.append([0.5 + 0.5 * rr / 4.9 * np.cos(a), 0.5 + 0.5 * rr / 4.9 * np.sin(a)])
    for j in range(rings_):
        for i in range(segs):
            a = j * segs + i; b = j * segs + (i + 1) % segs; c = a + segs; d = b + segs
            F += [[a, c, b], [b, c, d]]
    save("SM_A9_Kadran_Cam", Part(V, F, N, UV))
kadran_derin()

# ------------------------------------------------------------------ yan konsol perçin sırası (konsol yereli; üst plaka 100x34, üst z=28)
def percin():
    pts = [(x, y) for x in np.arange(-48, 48.1, 4.0) for y in (-16.4, 16.4)] + [(x, y) for x in (-49.2, 49.2) for y in np.arange(-14, 14.1, 4.0)]
    save("SM_A9_KonsolPercin", [cylinder(0.38, 0.4, (x, y, 28.15), sections=8, r_top=0.22) for x, y in pts])
percin()

AO_IN = {"SM_A9_KabloDemeti": 0.22, "SM_A9_KabloKelepce": 0.22, "SM_A9_SalterKoruma": 0.3}
for name, p in PARTS.items():
    a = np.full(len(p.v), AO_IN.get(name, 0.35))
    glbio.write_glb_vc(os.path.join(OUT, name + ".glb"), p.v, p.f, p.n, p.uv, np.c_[a, a, a, np.ones_like(a)])
for k, v in sorted(made.items()):
    print("%-24s %6d üçgen" % (k, v))
print("TOPLAM", sum(made.values()))
