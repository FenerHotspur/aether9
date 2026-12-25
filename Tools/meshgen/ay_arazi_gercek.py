# Aether-9 Ay arazisi v2: GERÇEK yükseklik verisi (LROC NAC DTM, Apollo 15 / Hadley, 5 m/piksel) + ince yapay ayrıntı.
#   Kaynak: https://data.lroc.im-ldi.com/lroc/view_rdr/NAC_DTM_APOLLO15_2  (NASA / GSFC / Arizona State University)
#   Aynı 24 parça adı ve yerleşimi üretilir (harita değişmez); çarpışma ağı ile görünen ağ aynıdır.
#   Merkez : ±320 m, 2 m   | Halka 2: ±2048 m (içte 8 m, dışta 24 m) | Halka 3: ±6144 m, 48 m
#   Bölge dokuları (±6144 m): T_A9_Bolge_Normal (4096), T_A9_Bolge_Renk (R parlaklık, G pişmiş güneş gölgesi, B boşluk)
# Dark Horizon (uzak yüz, Apollo havzası kıyısı): A9_SITE=9090,2500 A9_GSD=4 A9_TOHUM=1968 ile NAC_DTM_CHANGE6.TIF ve ortofoto yerine "-"
# Kullanım: python ay_arazi_gercek.py <NAC_DTM.TIF> <NAC_ORTO.TIF> <çıktı_glb> <çıktı_doku>
import os, sys, math, json
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import glbio
DTM, ORTO, OUT, DOKU = sys.argv[1:5]
os.makedirs(OUT, exist_ok=True); os.makedirs(DOKU, exist_ok=True)
TOHUM = int(os.environ.get("A9_TOHUM", "1971")); GSD = float(os.environ.get("A9_GSD", "5")); rng = np.random.default_rng(TOHUM)
SITE = tuple(int(v) for v in os.environ.get("A9_SITE", "4000,1290").split(","))         # DTM satır, sütun: inişin merkezi (ova; kanyon ve dağ ön tarafta)
YON = float(os.environ.get("A9_YON", "0"))     # oyunun +X yönünün DTM'deki yönü (derece; 0 = güney)
EXT = 6144.0
SUN_PITCH, SUN_YAW = -12.0, 35.0               # haritadaki Gunes aktörü

# ---------------------------------------------------------------- gerçek yükseklik
d = cv2.imread(DTM, cv2.IMREAD_UNCHANGED).astype(np.float32)
bad = ~np.isfinite(d) | (d < -1e5)
r0, r1 = max(SITE[0] - 1900, 0), SITE[0] + 1900
d = d[r0:r1]; bad = bad[r0:r1]; site = (SITE[0] - r0, SITE[1])
base = float(np.median(d[site[0]-3:site[0]+4, site[1]-3:site[1]+4]))
pad = 1700
D = np.full((d.shape[0], d.shape[1] + 2 * pad), np.nan, np.float32); D[:, pad:-pad] = np.where(bad, np.nan, d); site = (site[0], site[1] + pad)
# Veri şeridinin dışı: kenar yansıması (ölçülmüş şerit ~13 km geniştir; dışarısı ufuk içindir ve belgede yazılıdır)
M = np.isnan(D)
for r in range(D.shape[0]):
    ok = np.where(~M[r])[0]
    if len(ok) < 50: continue
    a, b = ok[0], ok[-1]; L = b - a
    x = np.arange(D.shape[1]); t = np.abs((x - a) % (2 * L)); t = np.where(t > L, 2 * L - t, t)
    row = np.interp(a + t, ok, D[r, ok]); D[r] = np.where((x < a) | (x > b) | M[r], row, D[r])
D = np.where(np.isnan(D), base, D)
if TOHUM != 1971: D = cv2.GaussianBlur(D, (0, 0), 0.8)
soft = cv2.GaussianBlur(D, (0, 0), 6); D = np.where(cv2.dilate(M.astype(np.uint8), np.ones((9, 9))) > 0, soft, D).astype(np.float32)
# Stereo eşleme gürültüsü (gölgeli dik yamaçta 1-3 piksellik tanecik) süzülür; düz ovadaki gerçek kraterler korunur
_b = cv2.GaussianBlur(D, (0, 0), 4.0); _g = np.degrees(np.arctan(np.hypot(cv2.Sobel(_b, cv2.CV_32F, 1, 0, ksize=3) / (8 * GSD), cv2.Sobel(_b, cv2.CV_32F, 0, 1, ksize=3) / (8 * GSD))))
_w = cv2.GaussianBlur(np.clip((_g - 9) / 9, 0, 1), (0, 0), 3); D = (D * (1 - _w) + cv2.GaussianBlur(D, (0, 0), 3.2) * _w).astype(np.float32)
C, S = math.cos(math.radians(YON)), math.sin(math.radians(YON))
def dtm(x, y):
    # oyun (x ileri, y sağ) -> DTM (satır güneye, sütun doğuya). YON=0: ileri = güney, sağ = batı
    south = x * C - y * S; west = x * S + y * C
    mr = (site[0] + south / GSD).astype(np.float32); mc = (site[1] - west / GSD).astype(np.float32)
    sh = mr.shape; q = lambda a: a.reshape(-1, min(sh[-1], 4096)) if a.ndim == 1 else a
    if mr.ndim == 1:
        n = len(mr); w = 4096; k = -n % w; mr = np.pad(mr, (0, k), mode="edge").reshape(-1, w); mc = np.pad(mc, (0, k), mode="edge").reshape(-1, w)
        return (cv2.remap(D, mc, mr, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT).reshape(-1)[:n] - base).astype(np.float64)
    return (cv2.remap(D, mc, mr, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT) - base).astype(np.float64)

# ---------------------------------------------------------------- ölçümün altındaki ince ayrıntı (5 m'den küçük yapılar)
class ValueNoise:
    def __init__(s, seed, size=256): s.t = np.random.default_rng(seed).random((size, size)) * 2 - 1; s.s = size
    def __call__(s, x, y):
        n = s.s; xi = np.floor(x).astype(np.int64); yi = np.floor(y).astype(np.int64); fx = x - xi; fy = y - yi
        ux = fx * fx * (3 - 2 * fx); uy = fy * fy * (3 - 2 * fy); t = s.t
        return (t[xi % n, yi % n] * (1 - ux) + t[(xi + 1) % n, yi % n] * ux) * (1 - uy) + (t[xi % n, (yi + 1) % n] * (1 - ux) + t[(xi + 1) % n, (yi + 1) % n] * ux) * uy
NO = [ValueNoise(TOHUM + k) for k in range(5)]
def fine(x, y): return sum(NO[k](x / w + 9.7 * k, y / w - 5.3 * k) * a for k, (w, a) in enumerate(((31, .22), (13, .13), (6, .07), (3, .035))))
def craters():
    out = []
    def add(n, lo, hi, ext, al):
        u = rng.random(n); R = (lo ** (1 - al) + u * (hi ** (1 - al) - lo ** (1 - al))) ** (1 / (1 - al))
        for r in R:
            for _ in range(20):
                c = rng.uniform(-ext, ext, 2)
                if np.hypot(*c) > r + 28: out.append((c[0], c[1], r, rng.uniform(0.25, 1.0) ** 1.4)); break   # son: tazelik (yaşlı krater sığ ve yumuşak)
    add(170, 9, 34, 900, 2.6); add(700, 1.8, 9, 340, 2.6); add(420, 12, 30, 2300, 2.8)
    return np.array(out)
CR = craters()
def crater_h(x, y):
    h = np.zeros_like(x)
    x0, x1, y0, y1 = x.min(), x.max(), y.min(), y.max()
    for cx, cy, R, f in CR:
        e = R * 3
        if cx + e < x0 or cx - e > x1 or cy + e < y0 or cy - e > y1: continue
        m = (np.abs(x - cx) < e) & (np.abs(y - cy) < e)
        if not m.any(): continue
        q = np.hypot(x[m] - cx, y[m] - cy) / R
        dep = 2 * R * (0.05 + 0.13 * f); rim = 2 * R * 0.036 * f; p = 2.0 + 1.0 * (1 - f)
        ins = dep * (np.minimum(q, 1.2) ** p - 1) + rim
        out = rim * np.maximum(np.maximum(q, 1) ** -3.0 - 1 / 27, 0) * (27 / 26)
        w = 0.1 + 0.22 * (1 - f); b = np.clip((q - 1 + w) / (2 * w), 0, 1); b = b * b * (3 - 2 * b)
        h[m] += ins * (1 - b) + out * b
    return h
def pad_mask(x, y):
    t = np.clip((np.hypot(x, y) - 10) / 24, 0, 1); return t * t * (3 - 2 * t)
def kenar(x, y, h):
    # 5,2 km'den 13 km'ye: arazi, ufuk küresinin yüzeyine (150 m aşağıda, yarıçap 300 km) yuvarlak ve uzun bir geçişle iner.
    # (Önceki kare ve 1,4 km'lik iniş alçak güneşte karanlık bir çerçeve gibi görünüyordu; sahibin resmi, 25 Aralık 2026.)
    r = np.hypot(x, y); t = np.clip((r - 5200) / 7800, 0, 1); t = t * t * t * (t * (6 * t - 15) + 10)
    return h * (1 - t) + (-148.0 - (x * x + y * y) / 6.0e5) * t
def height(x, y): return kenar(x, y, (dtm(x, y) + fine(x, y) + crater_h(x, y)) * pad_mask(x, y))

# ---------------------------------------------------------------- bölge dokuları
N = 4096; step = 2 * EXT / N
ax = (np.arange(N) + 0.5) * step - EXT
X, Y = np.meshgrid(ax, ax, indexing="xy")     # sütun = X, satır = Y
Hm = np.zeros((N, N), np.float64)
for i in range(0, N, 512): Hm[i:i+512] = height(X[i:i+512], Y[i:i+512])
gx = np.gradient(Hm, step, axis=1); gy = np.gradient(Hm, step, axis=0)
n = np.sqrt(gx * gx + gy * gy + 1)
nrm = np.dstack([1 / n, -gy / n, -gx / n]) * 0.5 + 0.5     # BGR: Z, Y, X (dünya uzayı)
cv2.imwrite(os.path.join(DOKU, "T_A9_Bolge_Normal.png"), (nrm * 255 + 0.5).astype(np.uint8))
# Pişmiş güneş gölgesi: ışık yönünde yükseklik taraması (yumuşak kenar güneşin açısal çapından büyük tutulur)
az = math.radians(SUN_YAW + 180); dxs, dys = math.cos(az), math.sin(az); tan = math.tan(math.radians(-SUN_PITCH))
occ = np.full((N, N), -1e9, np.float32); H32 = Hm.astype(np.float32); xx, yy = np.meshgrid(np.arange(N, dtype=np.float32), np.arange(N, dtype=np.float32))
t = 1.2
while t < 1700:
    s = cv2.remap(H32, xx + np.float32(dxs * t), yy + np.float32(dys * t), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    occ = np.maximum(occ, (s - H32) / np.float32(t * step)); t = t * 1.035 + 0.35
shadow = np.clip((tan + 0.012 - occ) / 0.024, 0, 1)
# Parlaklık: ortofoto (yüksek güneşli görüntü) yalnız geniş ölçekli albedo için; kısa ölçekteki gölgeler süzülür
if ORTO == "-": alb = np.ones_like(Hm)
else:
  o = cv2.imread(ORTO, cv2.IMREAD_GRAYSCALE).astype(np.float32)[r0:r1]; ob = o < 1
  o = np.where(ob, np.nan, o); oo = np.where(ob, float(np.nanmedian(o)), o); w = (~ob).astype(np.float32)
  lo = cv2.GaussianBlur(oo * w, (0, 0), 14) / np.maximum(cv2.GaussianBlur(w, (0, 0), 14), .05); med = float(np.nanmedian(o))
  OP = np.full(D.shape, med, np.float32); OP[:, pad:-pad] = np.where(cv2.GaussianBlur(w, (0, 0), 14) > .5, lo, med)
  south = X * C - Y * S; west = X * S + Y * C
  alb = cv2.remap(cv2.GaussianBlur(OP, (0, 0), 6), (site[1] - west / 5).astype(np.float32), (site[0] + south / 5).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
  alb = np.clip((alb / med) ** 0.45, 0.72, 1.45)
slope = np.degrees(np.arccos(1 / n)); alb *= 1 + 0.22 * np.clip((slope - 14) / 20, 0, 1)        # dik yamaçta taze malzeme daha parlaktır
for cx, cy, R, f in CR:                                                                       # taze krater ejektası
    if f < 0.72 or R < 6: continue
    k = int((cx + EXT) / step), int((cy + EXT) / step); e = int(R * 4 / step) + 2; sl = (slice(max(k[1]-e, 0), k[1]+e), slice(max(k[0]-e, 0), k[0]+e))
    q = np.hypot(X[sl] - cx, Y[sl] - cy) / R; alb[sl] *= 1 + 0.35 * (f - 0.6) * np.exp(-((q - 0.9) / 0.9) ** 2)
cav = np.clip(0.5 + (Hm - cv2.GaussianBlur(Hm, (0, 0), 3)) / 1.6, 0, 1)
rgb = np.dstack([cav, shadow, np.clip(alb * 0.55, 0, 1)])
cv2.imwrite(os.path.join(DOKU, "T_A9_Bolge_Renk.png"), (rgb * 255 + 0.5).astype(np.uint8))

# ---------------------------------------------------------------- ağlar
def samp(tex, x, y):
    return cv2.remap(tex.astype(np.float32), ((x + EXT) / step - 0.5).astype(np.float32), ((y + EXT) / step - 0.5).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
def grid(x0, x1, y0, y1, st, hole=None, skirt=0.0):
    nx = int(round((x1 - x0) / st)); ny = int(round((y1 - y0) / st))
    GX, GY = np.meshgrid(np.linspace(x0, x1, nx + 1), np.linspace(y0, y1, ny + 1), indexing="ij")
    # Geniş aralıklı ağlarda örnekleme: yüksekliğin süzülmüş hali (krater kenarı atlanınca diken olmaz)
    H = height(GX, GY) if st <= 8 else samp(cv2.GaussianBlur(Hm, (0, 0), st / step * 0.35), GX, GY).astype(np.float64)
    e = max(st * 0.5, 1.0)
    if st <= 8: hx = (height(GX + e, GY) - height(GX - e, GY)) / (2 * e); hy = (height(GX, GY + e) - height(GX, GY - e)) / (2 * e)
    else: hx = np.gradient(H, st, axis=0); hy = np.gradient(H, st, axis=1)
    Nn = np.stack([-hx, -hy, np.ones_like(hx)], -1); Nn /= np.linalg.norm(Nn, axis=-1, keepdims=True)
    B = np.clip(samp(alb * 0.75, GX, GY), 0.35, 1.0)
    V = np.stack([GX * 100, GY * 100, H * 100], -1).reshape(-1, 3)
    idx = np.arange((nx + 1) * (ny + 1)).reshape(nx + 1, ny + 1); a, b, c, dd = idx[:-1, :-1], idx[1:, :-1], idx[:-1, 1:], idx[1:, 1:]
    qx = (GX[:-1, :-1] + GX[1:, 1:]) / 2; qy = (GY[:-1, :-1] + GY[1:, 1:]) / 2; keep = np.ones_like(qx, bool)
    if hole: keep &= ~((np.abs(qx) < hole) & (np.abs(qy) < hole))
    F = np.concatenate([np.stack([a[keep], b[keep], dd[keep]], -1), np.stack([a[keep], dd[keep], c[keep]], -1)])
    v = V[F]; fl = np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0])[:, 2] < 0; F[fl] = F[fl][:, ::-1]
    parts = [(V, F, Nn.reshape(-1, 3), np.stack([GX / 4, GY / 4], -1).reshape(-1, 2), B.reshape(-1))]
    if skirt:
        for ln in ((GX[:, 0], GY[:, 0], H[:, 0]), (GX[-1], GY[-1], H[-1]), (GX[:, -1], GY[:, -1], H[:, -1]), (GX[0], GY[0], H[0])):
            tp = np.stack(ln, -1) * 100; k = len(tp); bt = tp.copy(); bt[:, 2] -= skirt * 100; i = np.arange(k - 1)
            f1 = np.concatenate([np.stack([i, i + 1, k + i + 1], -1), np.stack([i, k + i + 1, k + i], -1)])
            parts.append((np.vstack([tp, bt]), np.vstack([f1, f1[:, ::-1]]), np.tile([0, 0, 1.0], (2 * k, 1)), np.vstack([tp, bt])[:, :2] / 400, np.full(2 * k, .7)))
    return parts
# ---- kayalar: 6 farklı köşeli biçim (kırık yüzlü); krater kenarında yoğun, düzlükte seyrek
def rock_shape(seed):
    r = np.random.default_rng(seed); t = (1 + 5 ** .5) / 2
    v = np.array([[-1,t,0],[1,t,0],[-1,-t,0],[1,-t,0],[0,-1,t],[0,1,t],[0,-1,-t],[0,1,-t],[t,0,-1],[t,0,1],[-t,0,-1],[-t,0,1]], float); v /= np.linalg.norm(v[0])
    f = np.array([[0,11,5],[0,5,1],[0,1,7],[0,7,10],[0,10,11],[1,5,9],[5,11,4],[11,10,2],[10,7,6],[7,1,8],[3,9,4],[3,4,2],[3,2,6],[3,6,8],[3,8,9],[4,9,5],[2,4,11],[6,2,10],[8,6,7],[9,8,1]])
    c = {}; Vv = list(v); Ff = []
    def mid(a, b):
        k = (min(a, b), max(a, b))
        if k not in c: m = Vv[a] + Vv[b]; Vv.append(m / np.linalg.norm(m)); c[k] = len(Vv) - 1
        return c[k]
    for a, b, q in f: ab, bc, ca = mid(a, b), mid(b, q), mid(q, a); Ff += [[a, ab, ca], [b, bc, ab], [q, ca, bc], [ab, bc, ca]]
    V = np.array(Vv); F = np.array(Ff)
    for _ in range(9):                                       # rastgele düzlemlerle kes: köşeli kırık yüzler
        nn = r.normal(size=3); nn /= np.linalg.norm(nn); k = r.uniform(.55, .86); s = V @ nn; V = V - np.outer(np.maximum(s - k, 0), nn)
    return V * r.uniform([.8, .8, .55], [1.35, 1.1, .95]), F
SH = [rock_shape(200 + k) for k in range(6)]
nr = 0
def rocks(x0, x1, y0, y1):
    global nr; out = []
    c = rng.uniform([x0, y0], [x1, y1], (620, 2)); w = np.full(len(c), .10)
    for cx, cy, R, f in CR:
        if R < 3 or f < .5: continue
        w += f * np.exp(-((np.hypot(c[:, 0] - cx, c[:, 1] - cy) / R - 1.05) / .4) ** 2)
    k = (rng.random(len(c)) < np.clip(w, 0, 1) * .5) & (np.hypot(c[:, 0], c[:, 1]) > 16)
    c = c[k]; gz = height(c[:, 0].copy(), c[:, 1].copy()) if len(c) else []
    for (px, py), z in zip(c, gz):
        sz = float(np.clip(rng.pareto(2.4) * .30 + .16, .14, 3.4)); V, F = SH[rng.integers(6)]
        a = rng.uniform(0, 6.283); ca, sa = math.cos(a), math.sin(a); v = V @ np.array([[ca, -sa, 0], [sa, ca, 0], [0, 0, 1]]).T * sz + [px, py, z + sz * (rng.uniform(-.12, .10) if TOHUM == 1971 else rng.uniform(-.05, .18))]
        tri = v[F].reshape(-1, 3); fn = np.cross(tri[1::3] - tri[0::3], tri[2::3] - tri[0::3]); cen = v.mean(0); mc = (tri[0::3] + tri[1::3] + tri[2::3]) / 3
        sg = np.sign((fn * (mc - cen)).sum(1)); fn = fn * sg[:, None]; fn /= np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-9)
        ix = np.arange(len(tri)).reshape(-1, 3); ix[sg < 0] = ix[sg < 0][:, ::-1]                 # düz yüz normalleri
        out.append((tri * 100, ix, np.repeat(fn, 3, 0), tri[:, :2] / 4, np.full(len(tri), -rng.uniform(.62, .98)))); nr += 1
    return out
tot = 0
def write(name, parts):
    global tot
    V, F, Nn, U, Cc, off = [], [], [], [], [], 0
    for v, f, nn, u, c in parts: V.append(v); F.append(f + off); Nn.append(nn); U.append(u); Cc.append(c); off += len(v)
    V, F, Nn, U, Cc = np.vstack(V), np.vstack(F), np.vstack(Nn), np.vstack(U), np.concatenate(Cc)
    glbio.write_glb_vc(os.path.join(OUT, name + ".glb"), V, F, Nn, U, np.c_[np.abs(Cc), np.abs(Cc), (Cc > 0) * 1.0, np.ones_like(Cc)]); tot += len(F)   # B = 0: kaya (bölge normali uygulanmaz)
    print("%-18s %7d ucgen z %.0f..%.0f m" % (name, len(F), V[:, 2].min() / 100, V[:, 2].max() / 100))
for i in range(4):
    for j in range(4):
        x0, y0 = -320 + i * 160, -320 + j * 160; edge = i in (0, 3) or j in (0, 3)
        write("SM_A9_Ay_M_%d%d" % (i, j), grid(x0, x0 + 160, y0, y0 + 160, 2.0, skirt=5.0 if edge else 1.2) + rocks(x0, x0 + 160, y0, y0 + 160))
I = 1024
H2 = [[(-2048, 2048, -2048, -I, 24), (-I, I, -I, -320, 8)], [(-2048, 2048, I, 2048, 24), (-I, I, 320, I, 8)],
      [(-2048, -I, -I, I, 24), (-I, -320, -320, 320, 8)], [(I, 2048, -I, I, 24), (320, I, -320, 320, 8)]]
def fit(a, b, s): return (b - a) / max(round((b - a) / s), 1)
for k, cells in enumerate(H2):
    p = []
    for x0, x1, y0, y1, s in cells:
        s2 = 32 if s == 24 else 8; p += grid(x0, x1, y0, y1, s2, skirt=26.0 if s2 == 32 else 9.0)
    write("SM_A9_Ay_H2_%d" % k, p)
E3 = 6144; J = 2048
for k, (x0, x1, y0, y1) in enumerate([(-E3, E3, -E3, -J), (-E3, E3, J, E3), (-E3, -J, -J, J), (J, E3, -J, J)]): write("SM_A9_Ay_H3_%d" % k, grid(x0, x1, y0, y1, 64.0, skirt=70.0))
# ---- etek: 6,1-20,5 km. Malzemesi 13,5-19,5 km arasında noktalanarak söner; altında ufuk küresi belirir (kürenin deliği 13,3 km).
def etek(st, dis, ic):
    global D
    eski = D; D = cv2.GaussianBlur(D, (0, 0), st / GSD * 0.4); n = int(round(2 * dis / st)); ax_ = np.linspace(-dis, dis, n + 1); GX, GY = np.meshgrid(ax_, ax_, indexing="ij")
    H = kenar(GX, GY, dtm(GX, GY)); D = eski
    hx = np.gradient(H, st, axis=0); hy = np.gradient(H, st, axis=1); Nn = np.stack([-hx, -hy, np.ones_like(hx)], -1); Nn /= np.linalg.norm(Nn, axis=-1, keepdims=True)
    V = np.stack([GX * 100, GY * 100, H * 100], -1).reshape(-1, 3); idx = np.arange((n + 1) ** 2).reshape(n + 1, n + 1); a, b, c, dd = idx[:-1, :-1], idx[1:, :-1], idx[:-1, 1:], idx[1:, 1:]
    q = (ax_[:-1] + ax_[1:]) / 2; qx, qy = np.meshgrid(q, q, indexing="ij"); k = ~((np.abs(qx) < ic) & (np.abs(qy) < ic)) & (np.hypot(qx, qy) < dis)
    F = np.concatenate([np.stack([a[k], b[k], dd[k]], -1), np.stack([a[k], dd[k], c[k]], -1)]); v = V[F]; fl = np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0])[:, 2] < 0; F[fl] = F[fl][:, ::-1]
    kul = np.unique(F); yeni = np.full(len(V), -1); yeni[kul] = np.arange(len(kul)); return [(V[kul], yeni[F], Nn.reshape(-1, 3)[kul], V[kul][:, :2] / 400, np.full(len(kul), .55 * .75 / .55))]
write("SM_A9_Ay_Etek", etek(192.0, 20352.0, 6144.0))
print("TOPLAM", tot, "ucgen", len(CR), "krater", nr, "kaya; yukseklik", round(Hm.min()), round(Hm.max()), "golge orani", round(1 - float(shadow.mean()), 3))
os.makedirs("/tmp/ay", exist_ok=True); np.save("/tmp/ay/Hm%s.npy" % ("" if TOHUM == 1971 else TOHUM), Hm.astype(np.float32))
