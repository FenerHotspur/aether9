# Aether-9 aşama 2: Apollo LM düzeninde modüler kokpit kabuğu (prosedürel, numpy + shapely + trimesh).
# Birimler UE cm, araç yereli: X ileri (pencere), Y sağ, Z yukarı. Tüm meshlerin kökü = araç kökü (0,0,0),
# böylece UE'de aracın konum/dönüşüyle tek adımda yerleştirilir. Enstrüman konumları adım 12 yerleşim
# dökümünden (KokpitYerlesim.json) alınmıştır; hiçbir enstrüman taşınmaz.
#
#   SM_A9_Cockpit_Shell   : içe katlı ön bölme (orta dikme + iki yan faset, 8° geriye eğik), ikiz yamuk pencere,
#                           derin pencere çerçeveleri + cıvatalar, alt bölme, pencere eşiği, tavan, açılı yan duvarlar
#   SM_A9_Center_Console  : ana panel çevresinde derin kasa (yan yanaklar, üst güneşlik, alt eşik), enstrüman yuva
#                           kapları, ikiz kavisli uçuş kolu (ACA) ve ortada gaz kolu kaidesi (TTCA)
#   SM_A9_Side_Panels     : yan duvar kaburgaları, kapitone kumaş astar, duvar devre kesici panelleri,
#                           korumalı şalter sıraları, tavan devre kesici bloğu, perçin şeritleri
#   SM_A9_Cables_Hoses    : köşe ve sol duvar boyunca örgülü kablo demetleri + kelepçeler, kıvrımlı O2 hortumları
#
# Materyal yuvaları (glTF materyal sırası = UE yuva sırası):
#   0 M_A9_PaintedAluminum   1 M_A9_DarkSteel_Bakelite   2 M_A9_Cables_Fabrics
import os, sys, math, json, struct
import numpy as np, trimesh
from shapely.geometry import Polygon, box as sbox
from shapely.ops import unary_union

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "out_kabuk")
os.makedirs(OUT, exist_ok=True)
src = open(os.path.join(HERE, "kokpit_meshleri.py"), encoding="utf-8").read()
head = src.split("# ------------------------------------------------------------------ kabuk ve konsollar")[0]
_argv = sys.argv; sys.argv = [sys.argv[0], os.path.join(OUT, "_yardimci")]
exec(compile(head, "kokpit_meshleri_yardimci", "exec"))
sys.argv = _argv
import glbio

ALU, STEEL, FAB = 0, 1, 2
SLOT_NAMES = ["M_A9_PaintedAluminum", "M_A9_DarkSteel_Bakelite", "M_A9_Cables_Fabrics"]

def rotm(p, y, r):
    """UE FRotationMatrix (sütunlar X, Y, Z eksenleri)."""
    P, Y, R = map(math.radians, (p, y, r))
    SP, CP, SY, CY, SR, CR = math.sin(P), math.cos(P), math.sin(Y), math.cos(Y), math.sin(R), math.cos(R)
    X = [CP * CY, CP * SY, SP]
    Yx = [SR * SP * CY - CR * SY, SR * SP * SY + CR * CY, -SR * CP]
    Z = [-(CR * SP * CY + SR * SY), CY * SR - CR * SP * SY, CR * CP]
    return np.array([X, Yx, Z], float).T

def xform(p, R, t):
    return Part(p.v @ R.T + np.asarray(t, float), p.f, p.n @ R.T, p.uv)

def plate_poly(poly, thick, origin, U, V, uv_scale=0.01):
    """2B shapely çokgeni (u,v) -> 3B levha. N = U x V yönünde 'thick' kalınlık; w=0 yüzü iç yüz."""
    tm = trimesh.creation.extrude_polygon(poly, thick)
    U, V = np.asarray(U, float), np.asarray(V, float)
    U /= np.linalg.norm(U); V = V - U * np.dot(U, V); V /= np.linalg.norm(V)
    N = np.cross(U, V)
    B = np.c_[U, V, N]
    tm.vertices = tm.vertices @ B.T + np.asarray(origin, float)
    p = from_trimesh(tm)
    return p

def bolts_on(points_uv, origin, U, V, r=0.6, h=0.6, sections=6):
    U, V = np.asarray(U, float) / np.linalg.norm(U), np.asarray(V, float)
    V = V - U * np.dot(U, V); V /= np.linalg.norm(V); N = np.cross(U, V)
    out = []
    for u, v in points_uv:
        c = cylinder(r, h, (0, 0, -h / 2), sections=sections, smooth=False)
        B = np.c_[U, V, N]
        out.append(Part(c.v @ B.T + np.asarray(origin) + U * u + V * v, c.f, c.n @ B.T, c.uv))
    return out


def stud(center, axis_dir, r=0.4, h=0.45):
    """Ucuz perçin başı: 4 üçgenli piramit (taban yüzeye gömülü)."""
    a = np.asarray(axis_dir, float); a /= np.linalg.norm(a)
    t1 = np.cross(a, [0, 0, 1.0]) if abs(a[2]) < 0.9 else np.cross(a, [1.0, 0, 0]); t1 /= np.linalg.norm(t1); t2 = np.cross(a, t1)
    c = np.asarray(center, float)
    base = [c + (t1 * math.cos(k * math.pi / 2) + t2 * math.sin(k * math.pi / 2)) * r for k in range(4)]
    tip = c + a * h
    V, N, F, UV = [], [], [], []
    for k in range(4):
        p0, p1 = base[k], base[(k + 1) % 4]
        n = np.cross(p1 - p0, tip - p0); n /= np.linalg.norm(n)
        if np.dot(n, (p0 + p1) / 2 - c) < 0: n = -n
        i = len(V); V += [p0, p1, tip]; N += [n, n, n]; F.append([i, i + 1, i + 2]); UV += [[0, 0], [0.01, 0], [0.005, 0.01]]
    return Part(V, F, N, UV)
def knob(center, axis_dir, r=0.75, h=1.6, sections=6):
    """Devre kesici başlığı: altıgen prizma, arka kapak yok (yüzeye gömülü)."""
    a = np.asarray(axis_dir, float); a /= np.linalg.norm(a)
    t1 = np.cross(a, [0, 0, 1.0]) if abs(a[2]) < 0.9 else np.cross(a, [1.0, 0, 0]); t1 /= np.linalg.norm(t1); t2 = np.cross(a, t1)
    c = np.asarray(center, float); V, N, F, UV = [], [], [], []
    ring_ = [(t1 * math.cos(2 * math.pi * k / sections) + t2 * math.sin(2 * math.pi * k / sections)) for k in range(sections)]
    for k in range(sections):
        d0, d1 = ring_[k], ring_[(k + 1) % sections]; n = (d0 + d1); n /= np.linalg.norm(n)
        i = len(V); V += [c + d0 * r, c + d1 * r, c + d0 * r * 0.85 + a * h, c + d1 * r * 0.85 + a * h]; N += [n] * 4
        F += [[i, i + 1, i + 2], [i + 1, i + 3, i + 2]]; UV += [[0, 0], [0.01, 0], [0, 0.01], [0.01, 0.01]]
    i = len(V); V.append(c + a * h); N.append(a); UV.append([0, 0])
    for k in range(sections):
        V.append(c + ring_[k] * r * 0.85 + a * h); N.append(a); UV.append([0.005, 0.005])
    for k in range(sections):
        F.append([i, i + 1 + k, i + 1 + (k + 1) % sections])
    return Part(V, F, N, UV)

MESHES = {}
def add(mesh, slot, parts):
    MESHES.setdefault(mesh, {}).setdefault(slot, []).extend(parts if isinstance(parts, list) else [parts])

# ================================================================== yerleşim sabitleri (KokpitYerlesim.json)
PANEL_LOC, PANEL_ROT = np.array([80.0, 0.0, 38.0]), rotm(-40, 0, 0)     # ana panel, ön yüz yerel x=-4
def P2W(x, y, z): return PANEL_LOC + PANEL_ROT @ np.array([x, y, z], float)
def W2P(v): return PANEL_ROT.T @ (np.asarray(v, float) - PANEL_LOC)
INSTR = {"CRT_Sol": (76.47, -45.0, 43.91, 23, 19), "CRT_Sag": (76.47, 45.0, 43.91, 23, 19),
         "FDAI": (74.64, 0.0, 42.5, 12.5, 12.5), "Uyari": (88.37, 0.0, 58.39, 18, 12.5)}   # dünya merkez + yarı boyut (y,z panelde)
EYE = np.array([4.0, 0.0, 96.0])            # tahmini; aşama 1 ölçümüyle doğrulanır (SightCheck)

# ================================================================== 1. SM_A9_Cockpit_Shell
TILT = math.radians(8.0)        # ön bölme üstü pilota doğru eğik
YAWF = math.radians(14.0)       # yan fasetler dışa doğru pilota katlanır
BX, BZ = 163.0, 52.0            # bölmenin iç yüz taban çizgisi (x) ve pencere bölgesinin başladığı yükseklik
Vt = np.array([-math.sin(TILT), 0, math.cos(TILT)])
HF = 136.0                      # faset eğik yüksekliği (tavanın üstüne taşar, tavan kapatır)
MUL = 7.0                       # orta dikme yarı genişliği
# Pencere (sağ faset yerelinde u: dikmeden dışa, v: eğim boyunca yukarı). LM'deki gibi iç kenar uzun, dış kenar
# kısa ve alt kenar dışa doğru yükselen yamuk.
WIN = [(6.0, 10.0), (60.0, 10.0), (51.0, 88.0), (15.0, 88.0)]   # ikizkenar yamuk: alt 54, üst 36 cm (eğik boy 78)
FRAME_W, FRAME_D = 5.5, 13.0

def facet_basis(side):
    if side == 0:
        return np.array([BX, 0.0, BZ]), np.array([0.0, 1.0, 0.0]), Vt
    s = 1.0 if side > 0 else -1.0
    U = np.array([-math.sin(YAWF), s * math.cos(YAWF), 0.0])
    O = np.array([BX - MUL * 0 , s * MUL, BZ])
    if s < 0:   # sağ el tabanı: U x V dışarı (+X yönünde) baksın
        return O, U, Vt
    return O, U, Vt

def shell():
    # orta dikme
    O, U, V = facet_basis(0)
    add("SM_A9_Cockpit_Shell", ALU, plate_poly(Polygon([(-MUL - 0.5, 0), (MUL + 0.5, 0), (MUL + 0.5, HF), (-MUL - 0.5, HF)]), 4.0, O, U, V))
    for s in (1, -1):
        O, U, V = facet_basis(s)
        win = Polygon([(u, v) for u, v in WIN]) if s > 0 else Polygon([(-u, v) for u, v in WIN])
        face = Polygon([(0, 0), (114 * s, 0), (114 * s, HF), (0, HF)]) if s > 0 else Polygon([(-114, 0), (0, 0), (0, HF), (-114, HF)])
        if s < 0:  # sol fasette u ekseni dışa (-Y) doğru: tabanı aynala ama elliği koru
            U2 = np.array([math.sin(YAWF), math.cos(YAWF), 0.0])        # +Y'ye doğru (iç), u negatif dışa
            O2 = np.array([BX, -MUL, BZ])
            # U2 ile u negatifken dışa ve pilota katlanma için: x = BX + u*sin -> u<0 => x küçülür
            U, O = U2, O2
        add("SM_A9_Cockpit_Shell", ALU, plate_poly(face.difference(win), 4.0, O, U, V))
        # derin pencere çerçevesi: pencere halkası (dış tampon - pencere), pilota doğru FRAME_D derin
        ring = win.buffer(FRAME_W, join_style=2).difference(win)
        Nin = -np.cross(U / np.linalg.norm(U), V)      # içeri (pilota) normal
        fr = plate_poly(ring, FRAME_D, O + Nin * FRAME_D * 0 , U, V)
        # plate_poly dışa doğru uzatır; çerçeveyi pilot tarafına almak için -Nin*... kaydır
        fr.v = fr.v + (-np.cross(U / np.linalg.norm(U), (V - U * np.dot(U, V)) / np.linalg.norm(V - U * np.dot(U, V)))) * FRAME_D
        add("SM_A9_Cockpit_Shell", ALU, fr)
        # iç dudak (koyu çelik, camı tutan) ve çerçeve cıvataları
        lip = win.buffer(1.2, join_style=2).difference(win)
        lp = plate_poly(lip, 1.0, O, U, V)
        lp.v = lp.v + (-np.cross(U / np.linalg.norm(U), (V - U * np.dot(U, V)) / np.linalg.norm(V - U * np.dot(U, V)))) * (FRAME_D + 1.0)
        add("SM_A9_Cockpit_Shell", STEEL, lp)
        ext = list(win.buffer(FRAME_W * 0.55, join_style=2).exterior.coords)[:-1]
        pts = []
        for i in range(len(ext)):
            a, b = np.array(ext[i]), np.array(ext[(i + 1) % len(ext)])
            n = max(2, int(np.linalg.norm(b - a) / 11))
            pts += [tuple(a + (b - a) * k / n) for k in range(n)]
        Vn = (V - U * np.dot(U, V)); Vn /= np.linalg.norm(Vn); Un = U / np.linalg.norm(U)
        Nn = np.cross(Un, Vn)
        add("SM_A9_Cockpit_Shell", STEEL, [stud(O - Nn * FRAME_D + Un * u + Vn * v, -Nn, 0.6, 0.5) for u, v in pts])
    # alt bölme (panelin arkası) + pencere eşiği (fasetlerin altındaki üçgen boşluğu kapatır)
    add("SM_A9_Cockpit_Shell", ALU, chamfer_box((5, 236, 66), (BX + 2.5, 0, BZ - 33 + 1), 0.6))
    for s in (1, -1):
        sill = Polygon([(BX + 5, s * MUL), (BX + 5, s * 118), (BX - 114 * math.sin(YAWF), s * 118), (BX, s * MUL)])
        tm = trimesh.creation.extrude_polygon(sill, 3.0); tm.vertices[:, 2] += BZ - 3.0
        add("SM_A9_Cockpit_Shell", ALU, from_trimesh(tm))
    # güneşlik (panel üstü, pencerelerin altında) - görüş hattını kesmeyecek kadar geride ve alçakta
    add("SM_A9_Cockpit_Shell", ALU, chamfer_box((26, 200, 2.0), (118, 0, 70.5), 0.4))
    add("SM_A9_Cockpit_Shell", STEEL, chamfer_box((1.6, 200, 3.0), (105.2, 0, 70.0), 0.3))
    # tavan
    add("SM_A9_Cockpit_Shell", ALU, chamfer_box((270, 236, 4), (37, 0, 185), 0.5))
    # açılı yan duvarlar: tabanda iç yüz y=±114, tavanda ±104 (LM'nin daralan kabini)
    for s in (1, -1):
        lean = math.atan2(10, 195)
        poly = Polygon([(-97, -12), (168, -12), (168, 187), (-97, 187)])
        U = np.array([1.0, 0, 0]); V = np.array([0, -s * math.sin(lean), math.cos(lean)])
        O = np.array([0, s * 114.0, 0])
        if s > 0:
            p = plate_poly(poly, 4.0, O, U, V)       # N = U x V -> +Y (dışa)
        else:
            p = plate_poly(poly, 4.0, O, -U, V)      # sol: U'yu ters çevir -> N dışa (-Y)
            p.v[:, 0] *= 1  # (u ters: x = -u)
        add("SM_A9_Cockpit_Shell", ALU, p)
shell()

# ================================================================== 2. SM_A9_Center_Console
def to_world_parts(parts):
    return [xform(p, PANEL_ROT, PANEL_LOC) for p in parts]
def console():
    P = []
    # derin kasa: yan yanaklar, üst güneşlik dudağı, alt eşik (panel yereli, ön yüz x=-4, pilot -X)
    for s in (1, -1):
        P.append(chamfer_box((16, 5, 66), (-10, s * 97.5, 0), 0.8))
    for yc, w in ((-60.0, 76.0), (60.0, 76.0)):        # üst dudak, uyarı matrisinin üstünde boşluk (y ±22)
        P.append(chamfer_box((16, w, 3.5), (-10, yc, 32.75), 0.8))
    P.append(chamfer_box((12, 200, 3.0), (-8, 0, -32.5), 0.8))
    # enstrüman yuva kapları (2.5 cm derin halka) - mevcut çerçevelerin dışında, açıklık enstrümandan geniş
    for k, (x, y, z, hy, hz) in INSTR.items():
        c = W2P((x, y, z))
        inner = sbox(c[1] - hy - 1.2, c[2] - hz - 1.2, c[1] + hy + 1.2, c[2] + hz + 1.2)
        ring = inner.buffer(2.6, join_style=2).difference(inner)
        tm = trimesh.creation.extrude_polygon(ring, 2.5)
        # 2B (y,z) -> panel yereli: x = -4.2 - w
        v = tm.vertices.copy(); tm.vertices = np.c_[-4.2 - v[:, 2], v[:, 0], v[:, 1]]
        tm.invert() if np.linalg.det(np.array([[0, 0, -1], [1, 0, 0], [0, 1, 0]], float)) < 0 else None
        P.append(from_trimesh(tm))
    add("SM_A9_Center_Console", ALU, to_world_parts(P))
    # gaz kolu kaidesi (TTCA) - orta, koltuk önü
    ped = [chamfer_box((22, 18, 28), (30, 0, 4.5), 1.2), chamfer_box((20, 16, 1.5), (30, 0, 19.2), 0.4)]
    add("SM_A9_Center_Console", ALU, ped)
    gate = [chamfer_box((14, 2.2, 1.6), (30, y, 20.4), 0.3) for y in (-2.2, 2.2)]
    add("SM_A9_Center_Console", STEEL, gate)
    # kavisli gaz kolu: pivot (24,0,20), ileri eğik boru + T tutamak
    path = [(24 + 10 * math.sin(t) , 0, 20 + 14 * (1 - math.cos(t)) + 6 * t) for t in np.linspace(0, 0.9, 10)]
    add("SM_A9_Center_Console", STEEL, [tube(path, 0.9, 8), cylinder(1.4, 9, (path[-1][0], 0, path[-1][2] + 0.6), axis="y", sections=10)])
    # ikiz uçuş kolu (ACA): zeminden sütun + körük + öne kıvrık tutamak
    for s in (1, -1):
        y = s * 40.0
        add("SM_A9_Center_Console", ALU, [chamfer_box((14, 14, 6), (26, y, -6.5), 1.0), cylinder(2.6, 24, (26, y, 8), sections=10)])
        boot = [cylinder(3.6 - 0.25 * k, 0.9, (26, y, 20.4 + k * 0.85), sections=10) for k in range(5)]
        grip_path = [(26 - 6 * math.sin(t), y, 24 + 14 * math.sin(t * 1.2) + 2 * t) for t in np.linspace(0, 1.1, 12)]
        add("SM_A9_Center_Console", STEEL, boot + [tube(grip_path, 1.5, 10), cylinder(1.25, 2.2, (grip_path[-1][0], y, grip_path[-1][2] + 1.0), sections=10),
                                                    chamfer_box((1.2, 2.4, 3.0), (grip_path[-1][0] + 1.6, y, grip_path[-1][2] - 2.0), 0.3)])

def tube(path, r, sections=8):
    P = np.asarray(path, float)
    T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    up = np.array([0, 0, 1.0]) if abs(T[0][2]) < 0.9 else np.array([0, 1.0, 0])
    Nv = np.cross(T[0], up); Nv /= np.linalg.norm(Nv)
    V, Nn, UV = [], [], []; acc = 0.0
    for i, (p, t) in enumerate(zip(P, T)):
        if i > 0:
            Nv = Nv - t * np.dot(Nv, t); Nv /= np.linalg.norm(Nv); acc += np.linalg.norm(P[i] - P[i - 1])
        B = np.cross(t, Nv)
        for k in range(sections + 1):
            a = 2 * np.pi * k / sections; d = np.cos(a) * Nv + np.sin(a) * B
            V.append(p + d * r); Nn.append(d); UV.append([acc * 0.03, k / sections * 0.3])
    F = []; S = sections + 1
    for i in range(len(P) - 1):
        for k in range(sections):
            a = i * S + k; b = a + 1; c = a + S; d = c + 1
            F += [[a, c, b], [b, c, d]]
    return Part(V, F, Nn, UV)
console()

# ================================================================== 3. SM_A9_Side_Panels
def wall_y(z, s):   # açılı duvarın iç yüzü
    return s * (114.0 - 10.0 * (z + 12) / 199.0)
def breaker_panel(x0, x1, z0, z1, s, rows, cols, mesh="SM_A9_Side_Panels"):
    """Duvara paralel devre kesici paneli (iç yüzden 1.5 cm içeride)."""
    zc, xc = (z0 + z1) / 2, (x0 + x1) / 2
    y = wall_y(zc, s) - s * 1.6
    plate = chamfer_box((x1 - x0, 1.6, z1 - z0), (xc, y, zc), 0.4)
    add(mesh, ALU, plate)
    heads, strips = [], []
    for r in range(rows):
        z = z0 + (z1 - z0) * (r + 0.6) / (rows + 0.2)
        strips.append(chamfer_box((x1 - x0 - 4, 0.3, 1.3), (xc, y - s * 0.95, z - 2.4), 0.08))
        for c in range(cols):
            x = x0 + 2.5 + (x1 - x0 - 5) * (c + 0.5) / cols
            heads.append(knob((x, y - s * 0.8, z), (0, -s, 0)))
    add(mesh, ALU, strips); add(mesh, STEEL, heads)
def guarded_switches(x0, x1, z, s, n):
    y = wall_y(z, s) - s * 1.6
    add("SM_A9_Side_Panels", ALU, chamfer_box((x1 - x0, 1.6, 12), ((x0 + x1) / 2, y, z), 0.4))
    parts, guards = [], []
    for k in range(n):
        x = x0 + 4 + (x1 - x0 - 8) * (k + 0.5) / n
        parts.append(cylinder(0.7, 0.6, (x, y - s * 1.1, z), axis="y", sections=6, smooth=False))
        lever = cylinder(0.28, 3.4, (0, 0, 0), sections=6, r_top=0.2)
        R = rotm(0, 0, 0) @ np.array([[1, 0, 0], [0, 0, -s * 1.0], [0, s * 1.0, 0]], float)   # z -> -s*y (duvardan dışarı)
        lever = Part(lever.v @ R.T + np.array([x, y - s * 3.0, z + 0.8]), lever.f, lever.n @ R.T, lever.uv)
        parts.append(lever)
        for dx in (-2.6, 2.6):
            guards.append(chamfer_box((0.4, 4.2, 3.2), (x + dx, y - s * 2.6, z + 0.2), 0.0))
        guards.append(cylinder(0.25, 5.6, (x, y - s * 4.5, z + 1.6), axis="x", sections=6))
    add("SM_A9_Side_Panels", STEEL, parts); add("SM_A9_Side_Panels", ALU, guards)
def side_panels():
    for s in (1, -1):
        # yapısal kaburgalar (dikey) + iki yatay kiriş, perçin şeritli
        ribs = []
        for x in (-60.0, 0.0, 62.0, 124.0):
            for z0, z1 in ((-10, 90), (90, 183)):
                zc = (z0 + z1) / 2
                ribs.append(chamfer_box((4.0, 3.0, z1 - z0), (x, wall_y(zc, s) - s * 1.5, zc), 0.5))
        for z in (62.0, 132.0):
            ribs.append(chamfer_box((260, 2.6, 4.5), (35, wall_y(z, s) - s * 1.3, z), 0.5))
        add("SM_A9_Side_Panels", ALU, ribs)
        riv = []
        for z in (60.0, 64.0, 130.0, 134.0):
            for x in np.arange(-90, 160, 8.0):
                riv.append(stud((x, wall_y(z, s) - s * 2.6, z), (0, -s, 0)))
        add("SM_A9_Side_Panels", STEEL, riv)
        # kapitone kumaş astar (arka bölüm, konsolun gerisi)
        quilt = []
        for x0 in (-90.0, -56.0):
            for z0 in (68.0, 98.0):
                quilt.append(chamfer_box((30, 2.4, 26), (x0 + 15, wall_y(z0 + 13, s) - s * 1.2, z0 + 13), 3.0))
        add("SM_A9_Side_Panels", FAB, quilt)
        # devre kesici panelleri: konsolun üstünde iki blok
        breaker_panel(4.0, 58.0, 72.0, 124.0, s, 4, 12)
        breaker_panel(66.0, 120.0, 72.0, 124.0, s, 4, 12)
        # korumalı şalter sırası (kaburgalar arası, üst kirişin üstünde)
        guarded_switches(6.0, 116.0, 146.0, s, 10)
    # tavan devre kesici bloğu (pilotun üstü, öne doğru)
    add("SM_A9_Side_Panels", ALU, [chamfer_box((90, 70, 9), (40, 0, 178.5), 0.8)])
    heads = []
    for side in (-1, 1):
        for r in range(3):
            for c in range(12):
                heads.append(knob((2 + c * 6.6, side * (10 + r * 7.5), 174.0), (0, 0, -1)))
    add("SM_A9_Side_Panels", STEEL, heads)
    add("SM_A9_Side_Panels", ALU, [chamfer_box((84, 1.0, 0.4), (40, side * (6.5 + r * 7.5), 173.8), 0.1) for side in (-1, 1) for r in range(3)])
side_panels()

# ================================================================== 4. SM_A9_Cables_Hoses
def harness(path_pts, n_wires=5, r_core=0.55, seed=1):
    rng = np.random.default_rng(seed)
    P = np.asarray(path_pts, float)
    # yumuşat (Catmull-Rom benzeri yeniden örnekleme)
    t = np.linspace(0, 1, len(P)); tt = np.linspace(0, 1, max(14, len(P) * 4))
    P = np.c_[[np.interp(tt, t, P[:, k]) for k in range(3)]].T
    for _ in range(3):
        P[1:-1] = (P[:-2] + 2 * P[1:-1] + P[2:]) / 4
    T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    up = np.array([0, 0, 1.0]); Nv = np.cross(T[0], up)
    if np.linalg.norm(Nv) < 1e-3: Nv = np.cross(T[0], [0, 1.0, 0])
    Nv /= np.linalg.norm(Nv)
    frames = []
    for i, tv in enumerate(T):
        Nv = Nv - tv * np.dot(Nv, tv); Nv /= np.linalg.norm(Nv); frames.append((Nv.copy(), np.cross(tv, Nv)))
    wires = []
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    for k in range(n_wires):
        a0 = 2 * np.pi * k / n_wires; rr = 0.0 if k == 0 else 1.05
        pts = []
        for i, p in enumerate(P):
            a = a0 + L[i] / 45.0
            N1, B1 = frames[i]
            pts.append(p + (np.cos(a) * N1 + np.sin(a) * B1) * rr)
        wires.append(tube(pts, r_core * (1.25 if k == 0 else rng.uniform(0.75, 0.95)), 5))
    clamps = []
    for d in np.arange(10, L[-1] - 5, 28.0):
        i = int(np.searchsorted(L, d)); p = P[i]; tv = T[i]
        ring = ring_along(p, tv, 2.1, 2.5, 1.4)
        clamps.append(ring)
    return wires, clamps
def ring_along(p, tv, r_in, r_out, h):
    rg = ring(r_in, r_out, h, (0, 0, 0), axis="z", sections=8)
    z = np.array([0, 0, 1.0]); tv = tv / np.linalg.norm(tv)
    ax = np.cross(z, tv); s = np.linalg.norm(ax); c = np.dot(z, tv)
    if s < 1e-6:
        R = np.eye(3) if c > 0 else np.diag([1, -1, -1])
    else:
        ax /= s; K = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]])
        R = np.eye(3) + K * s + K @ K * (1 - c)
    return Part(rg.v @ R.T + p, rg.f, rg.n @ R.T, rg.uv)
def hose(path_pts, r=1.4, ribs=1):
    """Kıvrımlı (körüklü) oksijen hortumu: yarıçap boyunca dalgalı boru."""
    P = np.asarray(path_pts, float)
    t = np.linspace(0, 1, len(P)); tt = np.linspace(0, 1, 40)
    P = np.c_[[np.interp(tt, t, P[:, k]) for k in range(3)]].T
    for _ in range(4):
        P[1:-1] = (P[:-2] + 2 * P[1:-1] + P[2:]) / 4
    p = tube(P, r, 7)
    # körük: yarıçapı uzunluk boyunca dalgalandır
    S = 8; n = len(P)
    for i in range(n):
        f = 1.0 + 0.12 * math.sin(i * 2.2)
        c = P[i]
        for k in range(S):
            idx = i * S + k
            p.v[idx] = c + (p.v[idx] - c) * f
    return p
def cables():
    W, C = [], []
    for seed, (pts, n) in enumerate([
        # sol duvar boyunca: arkadan öne, kaburgalar üstünden, panel köşesine iner
        ([(-90, -108, 140), (-20, -107, 141), (40, -107, 139), (100, -107, 141), (140, -104, 128), (150, -98, 100), (148, -92, 72)], 5),
        # sol alt köşe (zemin-duvar birleşimi)
        ([(-90, -110, -4), (0, -111, -3), (80, -112, -2), (150, -110, 0), (160, -100, 20)], 4),
        # sağ üst köşe (tavan-duvar)
        ([(-90, 102, 176), (0, 102, 177), (80, 102, 176), (140, 100, 172), (150, 92, 160)], 4),
        # panel arkasından sağ konsola
        ([(150, 60, 40), (130, 85, 30), (100, 104, 25), (60, 108, 20)], 4)]):
        w, c = harness(pts, n, 0.5, seed)
        W += w; C += c
    add("SM_A9_Cables_Hoses", FAB, W)
    add("SM_A9_Cables_Hoses", STEEL, C)
    # O2 hortumları: sol duvardaki dağıtım kutusundan koltuğa sarkan iki körüklü hortum
    add("SM_A9_Cables_Hoses", ALU, [chamfer_box((14, 6, 12), (-30, -108, 64), 1.0)])
    hs = [hose([(-30, -105, 60), (-26, -96, 48), (-18, -80, 36), (-14, -62, 40), (-16, -48, 50)], 1.5),
          hose([(-36, -105, 60), (-36, -98, 44), (-30, -84, 30), (-24, -66, 28), (-22, -52, 36)], 1.5)]
    add("SM_A9_Cables_Hoses", FAB, hs)
    add("SM_A9_Cables_Hoses", STEEL, [cylinder(2.0, 3.0, (-16, -48, 50), axis="y", sections=8), cylinder(2.0, 3.0, (-22, -52, 36), axis="y", sections=8)])
cables()

# ================================================================== yazım: çok materyalli GLB (her yuva ayrı primitive)
def write_multi(path, slots, ao=0.4):
    import json as _j
    chunks, views, accs, prims = [], [], [], []
    def addacc(arr, comp, typ, target=None, minmax=False):
        data = np.ascontiguousarray(arr).tobytes(); off = sum(len(c) for c in chunks)
        chunks.append(data + b"\0" * ((4 - len(data) % 4) % 4))
        v = {"buffer": 0, "byteOffset": off, "byteLength": len(data)}
        if target: v["target"] = target
        views.append(v)
        a = {"bufferView": len(views) - 1, "componentType": comp, "count": int(arr.shape[0]), "type": typ}
        if minmax: a["min"] = arr.min(axis=0).tolist(); a["max"] = arr.max(axis=0).tolist()
        accs.append(a); return len(accs) - 1
    M = glbio.M
    mats = []
    tris = 0
    for slot in sorted(slots):
        p = fix_winding(merge(slots[slot]))
        tris += len(p.f)
        v = ((p.v @ M.T) / 100.0).astype(np.float32)
        n = p.n @ M.T; n = (n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)).astype(np.float32)
        uv = p.uv.copy(); uv[:, 1] = 1.0 - uv[:, 1]; uv = uv.astype(np.float32)
        f = p.f.astype(np.uint32)
        if np.linalg.det(M) < 0: f = f[:, ::-1].copy()
        col = np.tile(np.array([[ao, ao, ao, 1.0]], np.float32), (len(v), 1))
        attrs = {"POSITION": addacc(v, 5126, "VEC3", 34962, True), "NORMAL": addacc(n, 5126, "VEC3", 34962),
                 "TEXCOORD_0": addacc(uv, 5126, "VEC2", 34962), "COLOR_0": addacc(col, 5126, "VEC4", 34962)}
        idx = addacc(f.reshape(-1), 5125, "SCALAR", 34963)
        prims.append({"attributes": attrs, "indices": idx, "material": len(mats), "mode": 4})
        mats.append({"name": SLOT_NAMES[slot], "pbrMetallicRoughness": {"baseColorFactor": [0.6, 0.6, 0.6, 1], "metallicFactor": 0.0, "roughnessFactor": 0.6}})
    blob = b"".join(chunks); name = os.path.splitext(os.path.basename(path))[0]
    g = {"asset": {"version": "2.0", "generator": "Aether9 kabuk_lm"}, "scene": 0, "scenes": [{"nodes": [0]}],
         "nodes": [{"mesh": 0, "name": name}], "meshes": [{"name": name, "primitives": prims}], "materials": mats,
         "buffers": [{"byteLength": len(blob)}], "bufferViews": views, "accessors": accs}
    js = _j.dumps(g, separators=(",", ":")).encode(); js += b" " * ((4 - len(js) % 4) % 4)
    with open(path, "wb") as fh:
        fh.write(struct.pack("<III", 0x46546C67, 2, 12 + 8 + len(js) + 8 + len(blob)))
        fh.write(struct.pack("<II", len(js), 0x4E4F534A)); fh.write(js)
        fh.write(struct.pack("<II", len(blob), 0x004E4942)); fh.write(blob)
    return tris, [SLOT_NAMES[s] for s in sorted(slots)]

report = {}
for name, slots in MESHES.items():
    t, sl = write_multi(os.path.join(OUT, name + ".glb"), slots, 0.32 if "Cables" in name else 0.4)
    report[name] = {"ucgen": t, "yuvalar": sl}
    print("%-22s %6d üçgen  %s" % (name, t, sl))
print("TOPLAM", sum(r["ucgen"] for r in report.values()))
json.dump(report, open(os.path.join(OUT, "rapor.json"), "w"), ensure_ascii=False, indent=1)
