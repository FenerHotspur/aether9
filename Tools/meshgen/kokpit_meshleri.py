# Aether-9 kokpit meshleri — düşük poligonlu, prosedürel. Birimler: UE cm, X ileri, Y sağ, Z yukarı.
# Her mesh, yerini aldığı greybox kutusunun merkezinde (0,0,0) ve aynı boyutta üretilir; ölçek 1.
# UV: yüzey dokuları için metre ölçekli kutu izdüşümü; ekran/kadran/top gibi parçalar için 0..1.
# trimesh UV kuralı: v=1 nesnenin ÜSTÜ (glTF/UE'ye aktarılınca V=0 üstte olur).
import os, sys, math
import numpy as np, trimesh
import glbio

OUT = sys.argv[1] if len(sys.argv) > 1 else "out"
os.makedirs(OUT, exist_ok=True)

# ------------------------------------------------------------------ yardımcılar
class Part:
    def __init__(self, v, f, n, uv):
        self.v, self.f, self.n, self.uv = np.asarray(v, float), np.asarray(f, int), np.asarray(n, float), np.asarray(uv, float)

def box_uv(v, n, scale=0.01, off=(0, 0, 0)):
    """Baskın normal eksenine göre metre ölçekli izdüşüm."""
    p = (v + np.asarray(off)) * scale
    a = np.abs(n).argmax(axis=1)
    uv = np.zeros((len(v), 2))
    m = a == 0; uv[m] = p[m][:, [1, 2]] * np.c_[np.sign(n[m, 0]), np.ones(m.sum())]
    m = a == 1; uv[m] = p[m][:, [0, 2]] * np.c_[-np.sign(n[m, 1]), np.ones(m.sum())]
    m = a == 2; uv[m] = p[m][:, [1, 0]]
    return uv

def from_trimesh(tm, uv=None, smooth_angle=None):
    """Sert kenarlarda ayrılmış normallerle Part yapar."""
    if smooth_angle is None:
        tm = trimesh.Trimesh(tm.vertices[tm.faces].reshape(-1, 3), np.arange(len(tm.faces) * 3).reshape(-1, 3), process=False)
        n = np.repeat(tm.face_normals, 3, axis=0)
    else:
        tm = tm.smooth_shaded if smooth_angle else tm
        tm = trimesh.Trimesh(tm.vertices, tm.faces, process=False)
        n = tm.vertex_normals
    v = tm.vertices
    if uv is None:
        uv = box_uv(v, n)
    return Part(v, tm.faces, n, uv)

def chamfer_box(size, center=(0, 0, 0), bevel=0.4):
    sx, sy, sz = [s / 2.0 for s in size]
    b = min(bevel, sx * 0.45, sy * 0.45, sz * 0.45)
    pts = []
    for X in (-sx, sx):
        for Y in (-sy, sy):
            for Z in (-sz, sz):
                for d in ((b, 0, 0), (0, b, 0), (0, 0, b)):
                    pts.append((X - np.sign(X) * (b - d[0]), Y - np.sign(Y) * (b - d[1]), Z - np.sign(Z) * (b - d[2])))
    hull = trimesh.convex.convex_hull(np.array(pts))
    hull.apply_translation(center)
    return from_trimesh(hull)

def cylinder(r, h, center=(0, 0, 0), axis="z", sections=20, smooth=True, r_top=None):
    """Yan yüzey yumuşak, kapaklar sert. r_top verilirse koni kesiti."""
    rt = r if r_top is None else r_top
    ang = np.linspace(0, 2 * np.pi, sections, endpoint=False)
    c, s = np.cos(ang), np.sin(ang)
    V, F, N, UV = [], [], [], []
    def add(vs, ns, uvs, fs):
        base = len(V); V.extend(vs); N.extend(ns); UV.extend(uvs); F.extend([[base + a, base + b, base + c_] for a, b, c_ in fs])
    # yan
    slope = (r - rt) / h
    vs, ns, uvs = [], [], []
    for i in range(sections + 1):
        k = i % sections
        nn = np.array([c[k], s[k], slope]); nn /= np.linalg.norm(nn)
        vs += [[r * c[k], r * s[k], -h / 2], [rt * c[k], rt * s[k], h / 2]]
        ns += [nn, nn]
        u = i / sections * 2 * np.pi * max(r, 0.5) * 0.01
        uvs += [[u, 0], [u, h * 0.01]]
    fs = []
    for i in range(sections):
        a, b, cc, d = 2 * i, 2 * i + 1, 2 * i + 2, 2 * i + 3
        fs += [[a, cc, b], [b, cc, d]]
    add(vs, ns, uvs, fs)
    # kapaklar
    for z, rr, sgn in ((h / 2, rt, 1), (-h / 2, r, -1)):
        vs = [[0, 0, z]] + [[rr * c[k], rr * s[k], z] for k in range(sections)]
        ns = [[0, 0, sgn]] * (sections + 1)
        uvs = [[p[0] * 0.01, p[1] * 0.01] for p in vs]
        fs = [[0, 1 + k, 1 + (k + 1) % sections] if sgn > 0 else [0, 1 + (k + 1) % sections, 1 + k] for k in range(sections)]
        add(vs, ns, uvs, fs)
    V, N = np.array(V, float), np.array(N, float)
    R = axis_rot(axis)
    return Part(V @ R.T + center, F, N @ R.T, UV)

def axis_rot(axis):
    if axis == "z":
        return np.eye(3)
    if axis == "x":   # z -> x
        return np.array([[0, 0, 1], [0, 1, 0], [-1, 0, 0]], float)
    if axis == "-x":
        return np.array([[0, 0, -1], [0, 1, 0], [1, 0, 0]], float)
    if axis == "y":
        return np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float)
    raise ValueError(axis)

def ring(r_in, r_out, h, center=(0, 0, 0), axis="z", sections=32):
    tm = trimesh.creation.annulus(r_min=r_in, r_max=r_out, height=h, sections=sections)
    R = axis_rot(axis)
    tm.vertices = tm.vertices @ R.T + center
    return from_trimesh(tm, smooth_angle=True)

def frame(outer_w, outer_h, inner_w, inner_h, depth, center=(0, 0, 0), bevel=0.3):
    """YZ düzleminde dikdörtgen çerçeve (X derinlik)."""
    cx, cy, cz = center
    bw = (outer_w - inner_w) / 2.0
    bh = (outer_h - inner_h) / 2.0
    return [chamfer_box((depth, outer_w, bh), (cx, cy, cz + inner_h / 2 + bh / 2), bevel),
            chamfer_box((depth, outer_w, bh), (cx, cy, cz - inner_h / 2 - bh / 2), bevel),
            chamfer_box((depth, bw, inner_h), (cx, cy - inner_w / 2 - bw / 2, cz), bevel),
            chamfer_box((depth, bw, inner_h), (cx, cy + inner_w / 2 + bw / 2, cz), bevel)]

def plane_yz(w, h, center=(0, 0, 0), nx=1, ny=1, bulge=0.0, uv_off=(0, 0)):
    """-X'e (pilota) bakan YZ düzlemi; UV 0..1 (u: +Y, v: +Z üst). bulge: ortası -X'e şişer."""
    ys = np.linspace(-w / 2, w / 2, nx + 1); zs = np.linspace(-h / 2, h / 2, ny + 1)
    V, UV, N = [], [], []
    for j, z in enumerate(zs):
        for i, y in enumerate(ys):
            ry, rz = 2 * y / w, 2 * z / h
            V.append([center[0] - bulge * (1 - ry * ry) * (1 - rz * rz), center[1] + y, center[2] + z])
            UV.append([i / nx + uv_off[0], j / ny + uv_off[1]])
            fy = bulge * 8 * y / (w * w) * (1 - rz * rz)
            fz = bulge * 8 * z / (h * h) * (1 - ry * ry)
            nn = np.array([-1.0, fy, fz]); N.append(nn / np.linalg.norm(nn))
    F = []
    for j in range(ny):
        for i in range(nx):
            a = j * (nx + 1) + i; b = a + 1; c = a + nx + 1; d = c + 1
            F += [[a, b, c], [b, d, c]]
    return Part(V, F, N, UV)

def plane_xy(w, d, center=(0, 0, 0), uv_off=(0, 0)):
    """+Z'ye bakan düzlem; u: +Y, v: -X (pilottan uzağa doğru 'üst')."""
    x0, y0, z0 = center
    V = [[x0 - d / 2, y0 - w / 2, z0], [x0 - d / 2, y0 + w / 2, z0], [x0 + d / 2, y0 - w / 2, z0], [x0 + d / 2, y0 + w / 2, z0]]
    UV = [[uv_off[0], uv_off[1]], [1 + uv_off[0], uv_off[1]], [uv_off[0], 1 + uv_off[1]], [1 + uv_off[0], 1 + uv_off[1]]]
    return Part(V, [[0, 1, 2], [1, 3, 2]], [[0, 0, 1]] * 4, UV)

def sphere_latlong(r, segs=32, rings=16):
    V, N, UV = [], [], []
    for j in range(rings + 1):
        th = np.pi * j / rings           # 0 üst kutup
        for i in range(segs + 1):
            ph = 2 * np.pi * i / segs
            n = np.array([np.sin(th) * np.cos(ph), np.sin(th) * np.sin(ph), np.cos(th)])
            V.append(n * r); N.append(n); UV.append([i / segs, 1 - j / rings])
    F = []
    for j in range(rings):
        for i in range(segs):
            a = j * (segs + 1) + i; b = a + 1; c = a + segs + 1; d = c + 1
            F += [[a, c, b], [b, c, d]]
    return Part(V, F, N, UV)

def merge(parts):
    V, F, N, UV = [], [], [], []
    off = 0
    for p in parts:
        V.append(p.v); N.append(p.n); UV.append(p.uv); F.append(p.f + off); off += len(p.v)
    return Part(np.vstack(V), np.vstack(F), np.vstack(N), np.vstack(UV))

def fix_winding(p):
    """Üçgen normalini verilen köşe normalleriyle aynı yöne çevirir."""
    v = p.v[p.f]
    fn = np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0])
    vn = p.n[p.f].sum(axis=1)
    flip = (fn * vn).sum(axis=1) < 0
    p.f[flip] = p.f[flip][:, ::-1]
    return p

made = {}
PARTS = {}
def save(name, parts):
    p = fix_winding(merge(parts if isinstance(parts, list) else [parts]))
    PARTS[name] = p
    made[name] = len(p.f)

def screws_x(points, x, r=0.55, h=0.5):
    return [cylinder(r, h, (x, y, z), axis="-x", sections=10) for y, z in points]

# ------------------------------------------------------------------ kabuk ve konsollar
# Ana panel: greybox 8 x 190 x 62. Ön yüz x=-4 (pilota bakan). Kenarda 1.5 cm çıkıntılı çerçeve.
def ana_panel():
    P = [chamfer_box((8, 190, 62), (0, 0, 0), 0.8)]
    P += frame(190, 62, 186, 58, 1.5, (-4.75, 0, 0), 0.3)
    P.append(chamfer_box((1.0, 186, 1.6), (-4.5, 0, 9.5), 0.2))       # yatay ayırıcı şerit
    pts = [(y, z) for y in (-94, -47, 0, 47, 94) for z in (-30, 30)]
    P += screws_x(pts, -5.6)
    return P
save("SM_A9_AnaPanel", ana_panel())

def salter_rafi():
    P = [chamfer_box((35, 190, 4), (0, 0, 0), 0.6),
         chamfer_box((2.5, 190, 3.5), (-16.5, 0, 1.5), 0.4),           # ön dudak
         chamfer_box((6, 160, 0.4), (-11, 0, 2.2), 0.1)]               # etiket şeridi
    P += [cylinder(0.5, 0.4, (x, y, 2.2), sections=8) for x in (-14, 14) for y in (-90, -45, 0, 45, 90)]
    return P
save("SM_A9_SalterRafi", salter_rafi())

def yan_konsol():
    P = [chamfer_box((110, 40, 56), (0, 0, -2), 1.0),
         chamfer_box((100, 34, 2), (0, 0, 27), 0.5),                    # üst kapak plakası
         chamfer_box((108, 38, 6), (0, 0, -27), 0.6)]                    # taban (tekme sacı)
    for side in (-1, 1):                                                  # iki yanda havalandırma ızgarası
        for k in range(7):
            P.append(chamfer_box((40, 1.2, 1.2), (5, side * 20.4, -14 + k * 3.2), 0.3))
        P.append(chamfer_box((44, 0.6, 24), (5, side * 20.1, -4.5), 0.2))
    P += [cylinder(0.55, 0.4, (x, y, 28.1), sections=10) for x in (-48, -16, 16, 48) for y in (-15, 15)]
    return P
save("SM_A9_YanKonsol", yan_konsol())

def tavan_paneli():
    P = [chamfer_box((110, 120, 12), (0, 0, 0), 0.8),
         chamfer_box((100, 52, 1.5), (0, -30, -6.6), 0.3),
         chamfer_box((100, 52, 1.5), (0, 30, -6.6), 0.3)]
    for row in range(3):                                                  # sigorta (devre kesici) sıraları
        for k in range(12):
            for side in (-1, 1):
                P.append(cylinder(0.65, 1.4, (-30 + row * 22, side * (8 + k * 3.6), -8.0), sections=8))
    return P
save("SM_A9_TavanPaneli", tavan_paneli())

def pencere_cerceve():
    # Pencere açıklığı 100 x 75 (Y x Z). Duvar x=0'da; çerçeve -14..+10 derin, dış flanş pilot tarafında.
    P = frame(124, 99, 100, 75, 24, (-2, 0, 0), 0.6)
    P += frame(132, 107, 120, 95, 2.0, (-14, 0, 0), 0.4)
    P += screws_x([(y, z) for y in (-60, -30, 0, 30, 60) for z in (-50.5, 50.5)] +
                  [(y, z) for y in (-63, 63) for z in (-25, 0, 25)], -15.2)
    return P
save("SM_A9_PencereCerceve", pencere_cerceve())

# Duvar/zemin/tavan plakaları (greybox boyutlarında, metre UV'li)
for label, size in (("Zemin", (260, 230, 5)), ("Tavan", (260, 230, 5)), ("ArkaDuvar", (5, 230, 195)),
                    ("SolDuvar", (260, 5, 195)), ("SagDuvar", (260, 5, 195)), ("OnAlt", (5, 230, 72)),
                    ("OnUst", (5, 230, 52)), ("OnSol", (5, 65, 75)), ("OnSag", (5, 65, 75))):
    P = [chamfer_box(size, (0, 0, 0), 0.5)]
    if label in ("SolDuvar", "SagDuvar"):          # iç yüzde iki yatay takviye kaburgası + dikey dikmeler
        inner = 1 if label == "SolDuvar" else -1
        for z in (-40, 45):
            P.append(chamfer_box((250, 3, 6), (0, inner * 4, z), 0.8))
        for x in (-90, -30, 30, 90):
            P.append(chamfer_box((5, 2, 185), (x, inner * 3.5, 0), 0.6))
    if label == "ArkaDuvar":
        for y in (-80, 80):
            P.append(chamfer_box((2, 5, 185), (3.5, y, 0), 0.6))
        P.append(chamfer_box((3, 220, 6), (4, 0, 45), 0.8))
    if label == "Tavan":
        for x in (-80, 0, 80):
            P.append(chamfer_box((6, 220, 3), (x, 0, -4), 0.8))
    save("SM_A9_" + label, P)

def koltuk():
    save("SM_A9_KoltukOturak", [chamfer_box((55, 55, 12), (0, 0, 0), 3.0), chamfer_box((50, 6, 5), (0, -27, 4), 1.5),
                                chamfer_box((50, 6, 5), (0, 27, 4), 1.5)])
    save("SM_A9_KoltukSirt", [chamfer_box((12, 55, 95), (0, 0, 0), 3.0), chamfer_box((8, 40, 18), (-4, 0, 38), 3.0)])
koltuk()

# ------------------------------------------------------------------ şalter (ABaseCockpitSwitch bileşenleri)
# Kök (0,0,0) = kolun pivotu. Raf üstü z=-2. Kol +Z'ye uzanır ve Y ekseni etrafında ±25° döner.
save("SM_A9_Salter_Govde", [chamfer_box((5.5, 4.5, 0.6), (0, 0, -1.7), 0.15),
                             cylinder(0.95, 0.35, (0, 0, -1.25), sections=6, smooth=False),   # altıgen somun
                             cylinder(0.6, 1.3, (0, 0, -0.55), sections=16),                   # burç
                             chamfer_box((0.4, 3.2, 0.3), (-2.2, 0, -1.25), 0.05)])            # etiket kılavuzu
save("SM_A9_Salter_Kol", [cylinder(0.32, 4.2, (0, 0, 2.1), sections=12, r_top=0.22),
                           cylinder(0.42, 0.6, (0, 0, 4.4), sections=12)])
# Koruma kapağı: menteşe pivotu (0,0,0), gövde -X yönünde uzanır. Bileşen konumu (2.6, 0, -1.2).
def kapak():
    L, W, H, t = 5.6, 3.4, 6.2, 0.25
    return [chamfer_box((L, t, H), (-L / 2, -W / 2, H / 2), 0.08), chamfer_box((L, t, H), (-L / 2, W / 2, H / 2), 0.08),
            chamfer_box((L, W + t, t), (-L / 2, 0, H), 0.08), chamfer_box((t, W + t, H), (-L, 0, H / 2), 0.08),
            cylinder(0.3, W + 0.8, (0, 0, 0.3), axis="y", sections=10)]
save("SM_A9_Salter_Kapak", kapak())

# ------------------------------------------------------------------ panel cihazları (ön yüz -X)
def kadran():
    save("SM_A9_Kadran_Govde", [cylinder(6.0, 3.0, (1.5, 0, 0), axis="-x", sections=28),
                                ring(4.9, 6.5, 0.9, (-0.2, 0, 0), axis="x", sections=32)] +
         screws_x([(5.2 * math.cos(a), 5.2 * math.sin(a)) for a in (0.785, 2.356, 3.927, 5.498)], -0.75, 0.35, 0.3))
    save("SM_A9_Kadran_Yuz", plane_yz(9.8, 9.8, (-0.05, 0, 0)))
    save("SM_A9_Kadran_Ibre", [chamfer_box((0.15, 0.35, 3.8), (0, 0, 1.6), 0.05), cylinder(0.45, 0.3, (0, 0, 0), axis="-x", sections=12)])
kadran()

def fdai():
    save("SM_A9_FDAI_Cerceve", [chamfer_box((3, 24, 24), (1.5, 0, 0), 0.6), ring(9.2, 11.2, 1.6, (-0.8, 0, 0), axis="x", sections=40)] +
         screws_x([(y, z) for y in (-10.5, 10.5) for z in (-10.5, 10.5)], -0.3, 0.5, 0.4))
    save("SM_A9_FDAI_Top", sphere_latlong(8.8))
fdai()

def crt():
    # Ekran 34 x 26 hafif şişkin; çerçeve dış 46 x 38, derinlik 5 (arka yüz x=+2.5 panele oturur)
    save("SM_A9_CRT_Ekran", plane_yz(35, 27, (0, 0, 0), nx=12, ny=10, bulge=0.7))
    P = frame(46, 38, 33, 25, 5, (0, 0, 0), 0.7)
    P += frame(36, 28, 33, 25, 2, (-1.6, 0, 0), 0.2)                     # iç başlık
    P += [cylinder(1.1, 1.6, (-2.8, y, -16.0), axis="-x", sections=16) for y in (-14, -9, 14)]
    P += screws_x([(y, z) for y in (-21, 21) for z in (-17, 17)], -2.7, 0.55, 0.4)
    save("SM_A9_CRT_Cerceve", P)
crt()

def uyari():
    # 4 x 3 lens; kutucuk k'nın UV'si u+k kaydırılır: materyal floor(U) ile kutucuğu bulur ve
    # ACockpitAnnunciatorPanel'in Custom Primitive Data[k] değerini (yanık/sönük) okur.
    # Sıra 0-1 (k 0..7) eski yerinde; üçüncü sıra (k 8..11: ENG THRST, BUS A, BUS B, LR DATA) üstte.
    P = []
    k = 0
    for row, z in ((0, 3.5), (1, -3.5), (2, 10.5)):
        for col in range(4):
            y = -12 + col * 8
            P.append(plane_yz(7.4, 6.4, (0, y, z), uv_off=(k, 0)))
            k += 1
    save("SM_A9_Uyari_Lens", P)
    save("SM_A9_Uyari_Cerceve", frame(36, 25, 32, 21, 3, (1.2, 0, 3.5), 0.4) +
         [chamfer_box((0.6, 32, 0.6), (0.3, 0, z), 0.1) for z in (0, 7)] +
         [chamfer_box((0.6, 0.6, 21), (0.3, y, 3.5), 0.1) for y in (-8, 0, 8)])
uyari()

def alarm():
    save("SM_A9_Alarm_Govde", frame(11, 8, 8.4, 5.4, 2.4, (0.6, 0, 0), 0.3) + [chamfer_box((1.0, 11, 8), (1.6, 0, 0), 0.3)])
    save("SM_A9_Alarm_Lens", plane_yz(8.4, 5.4, (-0.2, 0, 0), nx=6, ny=4, bulge=0.5))
alarm()

# ------------------------------------------------------------------ DSKY (konsol üstüne yatık, üst yüz +Z)
def dsky():
    # Gövde 24 (X) x 21 (Y) x 5 (Z), üst yüz z=+2.5. Pilot -X tarafında: ekran uzakta (+X) = "üstte",
    # tuş takımı yakında (-X) = "altta" (gerçek DSKY düzeni).
    P = [chamfer_box((24, 21, 5), (0, 0, 0), 0.8), chamfer_box((25, 22, 1), (0, 0, -2.8), 0.4)]
    P += [chamfer_box((1.2, 11, 0.8), (x, 0, 2.9), 0.15) for x in (-0.4, 9.6)]          # ekran çerçevesi
    P += [chamfer_box((11.2, 1.2, 0.8), (4.6, y, 2.9), 0.15) for y in (-5.4, 5.4)]
    P += [chamfer_box((0.6, 20.0, 0.3), (-1.6, 0, 2.6), 0.08)]                            # ayırıcı şerit
    save("SM_A9_DSKY_Govde", P)
    save("SM_A9_DSKY_Ekran", plane_xy(9.6, 8.8, (4.6, 0, 2.55)))
    # Tek tuş: merkez (0,0,0), üst yüz +0.45 (DSKY tuş aktörünün MovingMesh'i)
    save("SM_A9_DSKY_TekTus", [chamfer_box((2.3, 2.3, 0.9), (0, 0, 0), 0.25)])
dsky()

# DSKY tuş yerleşimi (DSKY yerelinde). (etiket, satır, sütun) — satır 0 ekrana en yakın.
DSKY_KEYS = [("VERB", 0.5, 0), ("NOUN", 1.5, 0), ("+", 0, 1), ("-", 1, 1), ("0", 2, 1),
             ("7", 0, 2), ("4", 1, 2), ("1", 2, 2), ("8", 0, 3), ("5", 1, 3), ("2", 2, 3),
             ("9", 0, 4), ("6", 1, 4), ("3", 2, 4), ("CLR", 0, 5), ("PRO", 1, 5), ("KEY REL", 2, 5),
             ("ENTR", 0.5, 6), ("RSET", 1.5, 6)]
def dsky_key_local(row, col):
    return (-3.6 - row * 2.9, (col - 3) * 2.75, 2.95)

if len(sys.argv) > 2:
    import ao_bake
    AO = ao_bake.bake(PARTS, sys.argv[2], DSKY_KEYS, dsky_key_local)
else:
    AO = {}
for name, p in PARTS.items():
    col = None
    if name in AO:
        a = AO[name]
        col = np.c_[a, a, a, np.ones_like(a)]
    glbio.write_glb_vc(os.path.join(OUT, name + ".glb"), p.v, p.f, p.n, p.uv, col)
for k, v in sorted(made.items()):
    print("%-26s %6d üçgen" % (k, v))
print("TOPLAM", sum(made.values()))
