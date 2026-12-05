# Aether-9 Ay arazisi üreticisi (prosedürel, numpy). Çıktı: GLB'ler (UE cm koordinatı, köşe rengi = boşluk/parlaklık).
#   Merkez : ±320 m, 2 m aralık, 4x4 parça (160 m), kayalar dahil, dış kenarda etek
#   Halka 2: ±2048 m, 16 m aralık, merkez delikli, 4 parça
#   Halka 3: ±6144 m, 64 m aralık, halka 2 delikli, 4 parça
# Başlangıç pisti (0,0): 10 m yarıçap düz, 30 m'ye kadar yumuşak geçiş; krater merkezi yok.
# Kullanım: python ay_arazi.py <çıktı_klasörü> [tohum]
import os, sys, json, math
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
import glbio

OUT = sys.argv[1] if len(sys.argv) > 1 else "ay"
SEED = int(sys.argv[2]) if len(sys.argv) > 2 else 1969
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(SEED)

# ------------------------------------------------------------------ gürültü
class ValueNoise:
    def __init__(self, seed, size=256):
        r = np.random.default_rng(seed)
        self.t = r.random((size, size)) * 2 - 1
        self.s = size
    def __call__(self, x, y):
        s = self.s
        xi = np.floor(x).astype(np.int64); yi = np.floor(y).astype(np.int64)
        fx = x - xi; fy = y - yi
        ux = fx * fx * (3 - 2 * fx); uy = fy * fy * (3 - 2 * fy)
        a = self.t[xi % s, yi % s]; b = self.t[(xi + 1) % s, yi % s]
        c = self.t[xi % s, (yi + 1) % s]; d = self.t[(xi + 1) % s, (yi + 1) % s]
        return (a * (1 - ux) + b * ux) * (1 - uy) + (c * (1 - ux) + d * ux) * uy

NOISES = [ValueNoise(SEED + k) for k in range(8)]
def fbm(x, y):
    # (dalga boyu m, genlik m)
    h = np.zeros_like(x)
    for k, (wl, amp) in enumerate(((900, 14.0), (380, 6.0), (150, 2.4), (60, 1.0), (24, 0.45), (9, 0.18), (3.5, 0.07))):
        h += NOISES[k](x / wl + 17.3 * k, y / wl - 9.1 * k) * amp
    return h

# ------------------------------------------------------------------ kraterler
def make_craters():
    C = []  # (cx, cy, R)
    def add(n, rmin, rmax, extent, alpha=2.2):
        u = rng.random(n)
        R = (rmin ** (1 - alpha) + u * (rmax ** (1 - alpha) - rmin ** (1 - alpha))) ** (1 / (1 - alpha))  # güç yasası
        for r in R:
            for _ in range(20):
                cx, cy = rng.uniform(-extent, extent, 2)
                if math.hypot(cx, cy) > r + 28:      # pist korunur
                    C.append((cx, cy, r)); break
    add(10, 250, 700, 6000, 1.8)
    add(40, 60, 250, 2500)
    add(260, 12, 60, 900)
    add(650, 2.0, 12, 330)
    return np.array(C)

CRATERS = make_craters()

def crater_height(x, y):
    h = np.zeros_like(x)
    for cx, cy, R in CRATERS:
        ext = R * 3.0
        m = (np.abs(x - cx) < ext) & (np.abs(y - cy) < ext)
        if not m.any():
            continue
        d = np.hypot(x[m] - cx, y[m] - cy) / R
        depth = 2 * R * (0.19 if R < 30 else (0.15 if R < 150 else 0.10))
        rim = 2 * R * 0.035
        inside = depth * (d * d - 1.0) + rim
        floor = -depth * 0.82 + rim                               # büyük kraterlerde düz taban
        inside = np.maximum(inside, floor) if R > 80 else inside
        outside = rim * np.maximum(np.power(np.maximum(d, 1.0), -3.0) - 1.0 / 27.0, 0.0) * (27.0 / 26.0)  # ejecta, d=3'te sıfır
        blend = np.clip((d - 0.9) / 0.2, 0, 1)
        blend = blend * blend * (3 - 2 * blend)
        h[m] += inside * (1 - blend) + outside * blend
    return h

def pad_mask(x, y):
    r = np.hypot(x, y)
    t = np.clip((r - 10.0) / 20.0, 0, 1)
    return t * t * (3 - 2 * t)

def height_m(x, y):
    return (fbm(x, y) - fbm(np.zeros(1), np.zeros(1))[0] + crater_height(x, y)) * pad_mask(x, y)

def brightness(x, y, h):
    # Taze krater ejectası daha parlak, eski düzlükler koyu; küçük ölçek leke.
    b = 0.72 + 0.12 * NOISES[7](x / 220.0, y / 220.0) + 0.06 * NOISES[6](x / 31.0, y / 31.0)
    for cx, cy, R in CRATERS:
        if R < 25:
            continue
        ext = R * 3.5
        m = (np.abs(x - cx) < ext) & (np.abs(y - cy) < ext)
        if m.any():
            d = np.hypot(x[m] - cx, y[m] - cy) / R
            b[m] += 0.18 * np.exp(-((d - 1.15) / 0.55) ** 2) * (1.0 if R < 120 else 0.5)
    return np.clip(b, 0.35, 1.0)

# ------------------------------------------------------------------ ızgara mesh
def grid(x0, x1, y0, y1, step, hole=None, skirt=0.0):
    nx = int(round((x1 - x0) / step)); ny = int(round((y1 - y0) / step))
    xs = np.linspace(x0, x1, nx + 1); ys = np.linspace(y0, y1, ny + 1)
    X, Y = np.meshgrid(xs, ys, indexing="ij")
    H = height_m(X, Y)
    # normal: merkezi fark
    e = step * 0.5
    hx = (height_m(X + e, Y) - height_m(X - e, Y)) / (2 * e)
    hy = (height_m(X, Y + e) - height_m(X, Y - e)) / (2 * e)
    N = np.stack([-hx, -hy, np.ones_like(hx)], -1); N /= np.linalg.norm(N, axis=-1, keepdims=True)
    # boşluk (cavity): yükseklik - komşu ortalama
    Hp = np.pad(H, 1, mode="edge")
    avg = (Hp[:-2, 1:-1] + Hp[2:, 1:-1] + Hp[1:-1, :-2] + Hp[1:-1, 2:]) / 4.0
    cav = np.clip(0.5 + (H - avg) / max(step * 0.12, 0.05), 0.0, 1.0)
    slope = 1.0 - N[..., 2]
    ao = np.clip(0.55 + 0.45 * cav - 0.8 * slope, 0.25, 1.0)
    B = brightness(X, Y, H) * ao
    V = np.stack([X * 100, Y * 100, H * 100], -1).reshape(-1, 3)
    NN = N.reshape(-1, 3); UV = np.stack([X / 4.0, Y / 4.0], -1).reshape(-1, 2)
    COL = B.reshape(-1)
    idx = np.arange((nx + 1) * (ny + 1)).reshape(nx + 1, ny + 1)
    a = idx[:-1, :-1]; b = idx[1:, :-1]; c = idx[:-1, 1:]; d = idx[1:, 1:]
    cxq = (X[:-1, :-1] + X[1:, 1:]) / 2; cyq = (Y[:-1, :-1] + Y[1:, 1:]) / 2
    keep = np.ones_like(cxq, bool)
    if hole is not None:
        keep &= ~((np.abs(cxq) < hole) & (np.abs(cyq) < hole))
    F = np.concatenate([np.stack([a[keep], b[keep], d[keep]], -1), np.stack([a[keep], d[keep], c[keep]], -1)])
    # Yön: +Z normaline göre düzelt
    v = V[F]; fn = np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0])
    flip = fn[:, 2] < 0; F[flip] = F[flip][:, ::-1]
    parts = [(V, F, NN, UV, COL)]
    if skirt > 0:
        parts.append(skirt_strip(X, Y, H, skirt))
    return parts

def skirt_strip(X, Y, H, depth):
    # Parçanın dış sınırı boyunca aşağı inen etek (çözünürlük geçişindeki çatlakları gizler)
    border = np.concatenate([np.stack([X[:, 0], Y[:, 0], H[:, 0]], -1), np.stack([X[-1, :], Y[-1, :], H[-1, :]], -1),
                             np.stack([X[::-1, -1], Y[::-1, -1], H[::-1, -1]], -1), np.stack([X[0, ::-1], Y[0, ::-1], H[0, ::-1]], -1)])
    n = len(border)
    top = border * [100, 100, 100]; bot = top.copy(); bot[:, 2] -= depth * 100
    V = np.vstack([top, bot]); N = np.tile([0, 0, 1.0], (2 * n, 1))
    F = []
    for i in range(n - 1):
        F += [[i, i + 1, n + i + 1], [i, n + i + 1, n + i]]
    F = np.array(F)
    return (V, F, N, V[:, :2] / 400.0, np.full(2 * n, 0.3))

# ------------------------------------------------------------------ kayalar
def icosphere():
    t = (1 + 5 ** 0.5) / 2
    v = np.array([[-1, t, 0], [1, t, 0], [-1, -t, 0], [1, -t, 0], [0, -1, t], [0, 1, t], [0, -1, -t], [0, 1, -t],
                  [t, 0, -1], [t, 0, 1], [-t, 0, -1], [-t, 0, 1]], float)
    f = np.array([[0, 11, 5], [0, 5, 1], [0, 1, 7], [0, 7, 10], [0, 10, 11], [1, 5, 9], [5, 11, 4], [11, 10, 2], [10, 7, 6],
                  [7, 1, 8], [3, 9, 4], [3, 4, 2], [3, 2, 6], [3, 6, 8], [3, 8, 9], [4, 9, 5], [2, 4, 11], [6, 2, 10], [8, 6, 7], [9, 8, 1]])
    v /= np.linalg.norm(v, axis=1, keepdims=True)
    # bir kez böl
    cache = {}; V = list(v); F = []
    def mid(a, b):
        k = (min(a, b), max(a, b))
        if k not in cache:
            m = (V[a] + V[b]) / 2; V.append(m / np.linalg.norm(m)); cache[k] = len(V) - 1
        return cache[k]
    for a, b, c in f:
        ab, bc, ca = mid(a, b), mid(b, c), mid(c, a)
        F += [[a, ab, ca], [b, bc, ab], [c, ca, bc], [ab, bc, ca]]
    return np.array(V), np.array(F)

ICO_V, ICO_F = icosphere()

def rocks_in(x0, x1, y0, y1, count_bias):
    out = []
    # yoğunluk: krater kenarlarında fazla
    cand = rng.uniform([x0, y0], [x1, y1], (int(480 * count_bias), 2))
    w = np.full(len(cand), 0.15)
    for cx, cy, R in CRATERS:
        if R < 3 or R > 140:
            continue
        d = np.hypot(cand[:, 0] - cx, cand[:, 1] - cy) / R
        w += 0.9 * np.exp(-((d - 1.1) / 0.35) ** 2)
    keep = rng.random(len(cand)) < np.clip(w, 0, 1) * 0.5
    keep &= np.hypot(cand[:, 0], cand[:, 1]) > 16.0
    for px, py in cand[keep]:
        size = float(np.clip(rng.pareto(2.6) * 0.35 + 0.18, 0.15, 3.0))   # m
        v = ICO_V.copy()
        v *= 1 + 0.28 * rng.standard_normal((len(v), 1)) * 0.6
        v *= [size * rng.uniform(0.8, 1.3), size * rng.uniform(0.8, 1.3), size * rng.uniform(0.45, 0.8)]
        ang = rng.uniform(0, 2 * np.pi); c, s = np.cos(ang), np.sin(ang)
        v = v @ np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]]).T
        gz = float(height_m(np.array([px]), np.array([py]))[0])
        v += [px, py, gz - size * 0.25]
        n = v - [px, py, gz]; n /= np.linalg.norm(n, axis=1, keepdims=True)
        F = ICO_F.copy()
        vv = v[F]; fn = np.cross(vv[:, 1] - vv[:, 0], vv[:, 2] - vv[:, 0]); cn = vv.mean(1) - [px, py, gz]
        flip = (fn * cn).sum(1) < 0; F[flip] = F[flip][:, ::-1]
        col = np.clip(0.55 + 0.45 * (n[:, 2] * 0.5 + 0.5) + 0.1, 0.4, 1.0)
        out.append((v * 100, F, n, v[:, :2] / 4.0, col))
    return out

# ------------------------------------------------------------------ yaz
def write(name, parts):
    V, F, N, UV, C = [], [], [], [], []
    off = 0
    for v, f, n, uv, c in parts:
        V.append(v); F.append(f + off); N.append(n); UV.append(uv); C.append(c); off += len(v)
    V = np.vstack(V); F = np.vstack(F); N = np.vstack(N); UV = np.vstack(UV); C = np.concatenate(C)
    col = np.c_[C, C, C, np.ones_like(C)]
    glbio.write_glb_vc(os.path.join(OUT, name + ".glb"), V, F, N, UV, col)
    print("%-22s %7d üçgen  z %.1f..%.1f m" % (name, len(F), V[:, 2].min() / 100, V[:, 2].max() / 100))
    return len(F)

total = 0
# Merkez 4x4
for i in range(4):
    for j in range(4):
        x0 = -320 + i * 160; y0 = -320 + j * 160
        parts = grid(x0, x0 + 160, y0, y0 + 160, 2.0)
        outer_edge = i in (0, 3) or j in (0, 3)
        if outer_edge:
            g = grid(x0, x0 + 160, y0, y0 + 160, 2.0, skirt=4.0)
            parts = g
        parts += rocks_in(x0, x0 + 160, y0, y0 + 160, 1.0)
        total += write("SM_A9_Ay_M_%d%d" % (i, j), parts)
# Halka 2 ve 3: dört şerit
for ring, (ext, step, hole) in enumerate(((2048, 16.0, 320), (6144, 64.0, 2048)), start=2):
    strips = [(-ext, ext, -ext, -hole), (-ext, ext, hole, ext), (-ext, -hole, -hole, hole), (hole, ext, -hole, hole)]
    for k, (x0, x1, y0, y1) in enumerate(strips):
        total += write("SM_A9_Ay_H%d_%d" % (ring, k), grid(x0, x1, y0, y1, step, skirt=8.0 if ring == 2 else 30.0))
print("TOPLAM", total, "üçgen,", len(CRATERS), "krater")
json.dump({"seed": SEED, "craters": len(CRATERS)}, open(os.path.join(OUT, "bilgi.json"), "w"))
