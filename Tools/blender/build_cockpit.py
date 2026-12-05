# Aether-9: Apollo LM kokpit kabuğu — GERÇEK sahne ölçümünden Blender (bpy) ile tek parça model.
# blender --background --factory-startup --python build_cockpit.py -- <cockpit_real_measurements.json> <cikti.fbx>
#
# Sabit/tahmini konum yoktur: tüm duvarlar, pencere boşlukları, gömme yuvalar, kollar ve paneller
# cockpit_real_measurements.json'daki (UE Play ölçümü) göz noktası ve enstrüman yönlü sınır kutularından hesaplanır.
# Hesap UE araç yerelinde (cm, X ileri, Y sağ, Z yukarı) yapılır; dışa aktarımda metre + Y aynası (UE <-> Blender).
# Görünürlük denetimi: gözden tüm enstrüman yüzeylerine ve pencerelerden dışarıya ışın atılır (BVH). Kabuğun
# herhangi bir parçası bir enstrümanı örterse o parça küçültülür/alçaltılır ve model yeniden kurulur.
# Tek nesne SM_A9_LM_Cockpit, yuvalar: 0 M_A9_PaintedAluminum, 1 M_A9_DarkSteel_Bakelite, 2 M_A9_Cables_Fabrics
import bpy, bmesh, math, sys, json, os
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
JSON_IN = argv[0]
OUT_FBX = argv[1]
OUT_JSON = os.path.splitext(OUT_FBX)[0] + "_rapor.json"
OUT_BLEND = os.path.splitext(OUT_FBX)[0] + ".blend"
OUT_PNG = os.path.splitext(OUT_FBX)[0] + "_onizleme.png"
ALU, STEEL, FAB = 0, 1, 2
SLOTS = ["M_A9_PaintedAluminum", "M_A9_DarkSteel_Bakelite", "M_A9_Cables_Fabrics"]
J = json.load(open(JSON_IN, encoding="utf-8"))
G = J["gruplar"]
EYE = Vector(J["goz"]["konum"])

def grp_corners(name, only=None):
    out = []
    for c in G.get(name, {}).get("bilesenler", []):
        if only and not any(o in c["aktor"] for o in only): continue
        out += [Vector(p) for p in c["obb_kose"]]
    return out
def aabb(pts):
    return Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts))), Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))

# ------------------------------------------------------------------ ölçümden türetilen çerçeveler
pc = G["AnaPanel"]["bilesenler"][0]
PX, PY, PZ = [Vector(pc[k]).normalized() for k in ("eksen_x", "eksen_y", "eksen_z")]
PO = Vector(pc["konum"]); PS = Vector(pc["olcek"])
PANEL = Matrix(((PX.x, PY.x, PZ.x, PO.x), (PX.y, PY.y, PZ.y, PO.y), (PX.z, PY.z, PZ.z, PO.z), (0, 0, 0, 1)))
PINV = PANEL.inverted()
PMIN = Vector([a * s for a, s in zip(pc["yerel_min"], PS)]); PMAX = Vector([a * s for a, s in zip(pc["yerel_max"], PS)])
FACE_X = PMIN.x                                                     # panel ön yüzü (pilot tarafı, yerel -X)

ALL_INSTR = [p for g in ("DSKY", "UyariMatrisi", "FDAI", "CRT_Sol", "CRT_Sag", "AnaPanel", "AnaAlarm", "Kadranlar", "SalterRafi") for p in grp_corners(g)]
FRONT_MAX_X = max(p.x for p in ALL_INSTR)
CONS = grp_corners("SolKonsol") + grp_corners("SagKonsol")
cmin, cmax = aabb(CONS)
SEAT_MIN, SEAT_MAX = aabb(grp_corners("Koltuk"))
DSKY_BODY = grp_corners("DSKY", only=["K3D_DSKY_Govde", "K3D_DSKY_Ekran", "DSKY_"])
DMIN, DMAX = aabb(DSKY_BODY)
RAF_MIN, RAF_MAX = aabb(grp_corners("SalterRafi"))

# Görüş hattı: gözün önündeki (orta bölge) en yüksek engel açısı -> pencere alt kenarı
front_pts = [p for p in ALL_INSTR if p.x > EYE.x + 10 and abs(p.y - EYE.y) < 75]
TH = max(math.atan2(p.z - EYE.z, p.x - EYE.x) for p in front_pts) + math.radians(1.5)
def sight_z(x): return EYE.z + math.tan(TH) * (x - EYE.x)

P = {"BX": FRONT_MAX_X + 50.0, "tilt": 8.0, "yawf": 14.0, "mul": 7.0, "win_h": 78.0, "win_b": 54.0, "win_t": 36.0,
     "fr_w": 5.5, "fr_d": 13.0, "hood_crt": 6.0, "lip_d": 16.0, "cup_margin": 0.8, "cup_w": 2.6,
     "stick_h": 1.0, "thr_h": 1.0, "shield": 1.0}

# ================================================================== geometri yardımcıları
class Acc:
    def __init__(self): self.V, self.F, self.M, self.TAG = [], [], [], []
A = Acc()
def emit_bm(bm, mat, tag, M=None):
    if M is not None: bmesh.ops.transform(bm, matrix=M, verts=bm.verts)
    base = len(A.V); bm.verts.index_update()
    A.V.extend([tuple(v.co) for v in bm.verts])
    for f in bm.faces:
        A.F.append([base + v.index for v in f.verts]); A.M.append(mat); A.TAG.append(tag)
    bm.free()
def box(size, center, mat, tag, bevel=0.4, M=None):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0); bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts)
    b = min(bevel, min(size) * 0.45)
    if b > 0.01: bmesh.ops.bevel(bm, geom=list(bm.edges), offset=b, segments=1, affect='EDGES', profile=0.5)
    bmesh.ops.translate(bm, vec=Vector(center), verts=bm.verts); emit_bm(bm, mat, tag, M)
def cyl(r, h, center, mat, tag, axis="z", seg=8, r2=None, M=None):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=seg, radius1=r, radius2=(r if r2 is None else r2), depth=h)
    R = {"z": Matrix.Identity(4), "x": Matrix.Rotation(math.radians(90), 4, "Y"), "y": Matrix.Rotation(math.radians(-90), 4, "X"),
         "-y": Matrix.Rotation(math.radians(90), 4, "X")}[axis]
    bmesh.ops.transform(bm, matrix=Matrix.Translation(Vector(center)) @ R, verts=bm.verts); emit_bm(bm, mat, tag, M)
def frame_of(axis):
    a = Vector(axis).normalized(); t1 = a.cross(Vector((0, 0, 1))) if abs(a.z) < 0.9 else a.cross(Vector((1, 0, 0)))
    t1.normalize(); return a, t1, a.cross(t1)
def stud(center, axis, tag, r=0.42, h=0.45):
    a, t1, t2 = frame_of(axis); c = Vector(center)
    base = [c + (t1 * math.cos(k * math.pi / 2) + t2 * math.sin(k * math.pi / 2)) * r for k in range(4)]
    i0 = len(A.V); A.V.extend([tuple(p) for p in base] + [tuple(c + a * h)])
    for k in range(4): A.F.append([i0 + k, i0 + (k + 1) % 4, i0 + 4]); A.M.append(STEEL); A.TAG.append(tag)
def knob(center, axis, tag, r=0.75, h=1.6, seg=8, mat=STEEL):
    a, t1, t2 = frame_of(axis); c = Vector(center)
    ring = [(t1 * math.cos(2 * math.pi * k / seg) + t2 * math.sin(2 * math.pi * k / seg)) for k in range(seg)]
    i0 = len(A.V); A.V.extend([tuple(c + d * r) for d in ring] + [tuple(c + d * r * 0.85 + a * h) for d in ring])
    for k in range(seg): A.F.append([i0 + k, i0 + (k + 1) % seg, i0 + seg + (k + 1) % seg, i0 + seg + k]); A.M.append(mat); A.TAG.append(tag)
    A.F.append([i0 + seg + k for k in range(seg)]); A.M.append(mat); A.TAG.append(tag)
def slab(outer, holes, thick, O, U, V, mat, tag):
    U, V = Vector(U).normalized(), Vector(V); V = (V - U * U.dot(V)).normalized(); N = U.cross(V); O = Vector(O)
    bm = bmesh.new(); edges = []
    for loop in [outer] + holes:
        vs = [bm.verts.new(O + U * u + V * v) for u, v in loop]
        for i in range(len(vs)): edges.append(bm.edges.new((vs[i], vs[(i + 1) % len(vs)])))
    bmesh.ops.triangle_fill(bm, use_beauty=True, use_dissolve=False, edges=edges, normal=N)
    faces = list(bm.faces)
    for f in faces:
        if f.normal.dot(N) > 0: f.normal_flip()
    ext = bmesh.ops.extrude_face_region(bm, geom=faces)
    bmesh.ops.translate(bm, vec=N * thick, verts=[e for e in ext["geom"] if isinstance(e, bmesh.types.BMVert)])
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces)); emit_bm(bm, mat, tag)
def offset_poly(pts, d):
    n = len(pts); cx = sum(p[0] for p in pts) / n; cy = sum(p[1] for p in pts) / n; lines = []
    for i in range(n):
        a, b = Vector(pts[i]), Vector(pts[(i + 1) % n]); e = (b - a).normalized(); nr = Vector((e.y, -e.x))
        if nr.dot(((a + b) / 2) - Vector((cx, cy))) < 0: nr = -nr
        lines.append((a + nr * d, e))
    out = []
    for i in range(n):
        (p1, d1), (p2, d2) = lines[i - 1], lines[i]; den = d1.x * d2.y - d1.y * d2.x
        t = ((p2.x - p1.x) * d2.y - (p2.y - p1.y) * d2.x) / den; q = p1 + d1 * t; out.append((q.x, q.y))
    return out
def curve_tube(points, radius, mat, tag, res=4, bevel_res=1):
    cu = bpy.data.curves.new("c", "CURVE"); cu.dimensions = "3D"; cu.resolution_u = res
    cu.bevel_depth = radius; cu.bevel_resolution = bevel_res; cu.use_fill_caps = True
    sp = cu.splines.new("BEZIER"); sp.bezier_points.add(len(points) - 1)
    for bp, p in zip(sp.bezier_points, points):
        bp.co = p; bp.handle_left_type = bp.handle_right_type = "AUTO"
    ob = bpy.data.objects.new("c", cu); bpy.context.scene.collection.objects.link(ob)
    dg = bpy.context.evaluated_depsgraph_get(); me = ob.evaluated_get(dg).to_mesh()
    bm = bmesh.new(); bm.from_mesh(me); ob.evaluated_get(dg).to_mesh_clear()
    bpy.data.objects.remove(ob, do_unlink=True); bpy.data.curves.remove(cu); emit_bm(bm, mat, tag)
def path_samples(points, n):
    Pp = [Vector(p) for p in points]; seg = [(Pp[i], Pp[i + 1]) for i in range(len(Pp) - 1)]
    L = [(b - a).length for a, b in seg]; tot = sum(L); out = []
    for k in range(n):
        d = tot * k / max(n - 1, 1); acc = 0
        for (a, b), l in zip(seg, L):
            if acc + l >= d - 1e-6:
                t = (d - acc) / l if l else 0; out.append((a.lerp(b, t), (b - a).normalized())); break
            acc += l
    return out, tot
def torus_at(p, tang, R, r, mat, tag, maj=8, mn=4):
    bm = bmesh.new(); vs = []
    for i in range(maj):
        a = 2 * math.pi * i / maj
        for j in range(mn):
            b = 2 * math.pi * j / mn
            vs.append(bm.verts.new(((R + r * math.cos(b)) * math.cos(a), (R + r * math.cos(b)) * math.sin(a), r * math.sin(b))))
    for i in range(maj):
        for j in range(mn):
            bm.faces.new((vs[i * mn + j], vs[((i + 1) % maj) * mn + j], vs[((i + 1) % maj) * mn + (j + 1) % mn], vs[i * mn + (j + 1) % mn]))
    rot = Vector((0, 0, 1)).rotation_difference(Vector(tang)).to_matrix().to_4x4()
    emit_bm(bm, mat, tag, Matrix.Translation(Vector(p)) @ rot)

# ================================================================== kurulum (parametrik)
def build():
    global A
    A = Acc()
    BX = P["BX"]; TILT = math.radians(P["tilt"]); YAWF = math.radians(P["yawf"]); MUL = P["mul"]
    Vt = Vector((-math.sin(TILT), 0, math.cos(TILT)))
    win_bottom_z = sight_z(BX) + 0.5                       # gözden enstrümanların üstünden geçen hattın bölmeye değdiği yer
    BZ = win_bottom_z - 10.0 * math.cos(TILT)
    floor_z = min(SEAT_MIN.z, cmin.z, RAF_MIN.z) - 1.0
    win_top_z = BZ + (10.0 + P["win_h"]) * math.cos(TILT)
    ceil_z = max(win_top_z + 14.0, EYE.z + 70.0)
    back_x = SEAT_MIN.x - 12.0
    wall0 = max(abs(cmin.y), abs(cmax.y)) - 1.0            # konsollar duvara 1 cm gömülür
    dsk = max(abs(DMIN.y), abs(DMAX.y)) + 3.0              # DSKY gövdesi duvardan en az 3 cm içeride kalır
    lean_total = 10.0
    def wall_y(z, s):
        y = wall0 - lean_total * (z - floor_z) / (ceil_z - floor_z)
        if s < 0 and DMIN.z - 4 < z < DMAX.z + 4: y = max(y, dsk)
        return s * y
    W2 = (54.0 + 36.0) / 2
    hb, ht, hgt = P["win_b"] / 2, P["win_t"] / 2, P["win_h"]
    uc = MUL + 6.0 + hb                                     # pencere merkezi (faset yerelinde u)
    WIN = [(uc - hb, 10.0), (uc + hb, 10.0), (uc + ht, 10.0 + hgt), (uc - ht, 10.0 + hgt)]   # ikizkenar yamuk
    HF = (ceil_z + 3 - BZ) / math.cos(TILT)
    face_w = (wall0 + 4 - MUL) / math.cos(YAWF)
    # --- ön bölme: orta dikme + iki yan faset + pencere çerçeveleri
    slab([(-MUL - 0.5, 0), (MUL + 0.5, 0), (MUL + 0.5, HF), (-MUL - 0.5, HF)], [], 4.0, (BX, EYE.y, BZ), (0, 1, 0), Vt, ALU, "bolme")
    for s in (1, -1):
        O = Vector((BX, EYE.y + s * MUL, BZ)); U = Vector((-math.sin(YAWF), s * math.cos(YAWF), 0))
        if s > 0: Ub, win, outer = U, WIN, [(0, 0), (face_w, 0), (face_w, HF), (0, HF)]
        else: Ub, win, outer = -U, [(-u, v) for u, v in WIN][::-1], [(-face_w, 0), (0, 0), (0, HF), (-face_w, HF)]
        Vb = (Vt - Ub.normalized() * Ub.normalized().dot(Vt)).normalized(); N = Ub.normalized().cross(Vb)
        slab(outer, [win], 4.0, O, Ub, Vt, ALU, "bolme")
        slab(offset_poly(win, P["fr_w"]), [win], P["fr_d"], O - N * P["fr_d"], Ub, Vt, ALU, "pencere_cerceve")
        slab(offset_poly(win, 1.2), [win], 1.0, O - N * (P["fr_d"] + 1.0), Ub, Vt, STEEL, "pencere_cerceve")
        rb = offset_poly(win, P["fr_w"] * 0.55)
        for i in range(len(rb)):
            a, b = Vector(rb[i]), Vector(rb[(i + 1) % len(rb)]); k = max(2, int((b - a).length / 11))
            for j in range(k):
                q = a.lerp(b, j / k); stud(O + Ub.normalized() * q.x + Vb * q.y - N * P["fr_d"], -N, "pencere_cerceve", 0.55, 0.5)
        pts = [(BX + 5, EYE.y + s * MUL), (BX + 5, s * (wall0 + 4)), (BX - face_w * math.sin(YAWF), s * (wall0 + 4)), (BX, EYE.y + s * MUL)]
        slab(pts if s > 0 else pts[::-1], [], 3.0, (0, 0, BZ - 3.0), (1, 0, 0), (0, 1, 0), ALU, "bolme")
    box((5, 2 * wall0 + 8, BZ - floor_z), (BX + 2.5, 0, (BZ + floor_z) / 2), ALU, "bolme", 0.6)
    # güneşlik: panel arkasıyla bölme arasında, görüş hattının 1.5 cm altında
    xs0 = max(p.x for p in grp_corners("AnaPanel")) + 1.0; xs1 = BX - 1.0
    if P["shield"] > 0 and xs1 - xs0 > 4:
        zt = min(sight_z(xs0), sight_z(xs1)) - 1.5
        box((xs1 - xs0, 2 * wall0 - 20, 2.0), ((xs0 + xs1) / 2, 0, zt - 1.0), ALU, "guneslik", 0.4)
    box((BX - back_x + 8, 2 * wall0 + 10, 4), ((BX + back_x) / 2, 0, ceil_z + 2), ALU, "tavan", 0.5)
    box((BX - back_x + 6, 2 * wall0 + 6, 4), ((BX + back_x) / 2, 0, floor_z - 2), STEEL, "zemin", 0.4)
    for x in range(int(back_x) + 20, int(BX) - 5, 20): box((1.2, 2 * wall0 - 20, 0.6), (x, 0, floor_z + 0.3), STEEL, "zemin", 0.1)
    box((5, 2 * wall0 + 8, ceil_z - floor_z + 4), (back_x - 2.5, 0, (ceil_z + floor_z) / 2), ALU, "arka", 0.6)
    for s in (1, -1):                                       # yan duvarlar (DSKY bölgesinde dışa bombeli)
        zs = sorted(set([floor_z, DMIN.z - 4, DMAX.z + 4, ceil_z + 2]))
        for z0, z1 in zip(zs[:-1], zs[1:]):
            y0, y1 = abs(wall_y(z0 + 0.01, s)), abs(wall_y(z1 - 0.01, s))
            V = Vector((0, s * (y1 - y0), z1 - z0))
            if s > 0: slab([(back_x - 4, 0), (BX + 6, 0), (BX + 6, V.length), (back_x - 4, V.length)], [], 4.0, (0, y0, z0), (1, 0, 0), V, ALU, "duvar")
            else:     slab([(-(back_x - 4), 0), (-(BX + 6), 0), (-(BX + 6), V.length), (-(back_x - 4), V.length)][::-1], [], 4.0, (0, -y0, z0), (-1, 0, 0), V, ALU, "duvar")
        for zb in zs[1:-1]:                                  # DSKY bombesi basamakları: yatay kapatma (boşluk kalmasın)
            ya, yb = abs(wall_y(zb - 0.01, s)), abs(wall_y(zb + 0.01, s))
            if abs(ya - yb) > 0.5:
                box((BX - back_x + 10, abs(ya - yb) + 4.0, 3.0), ((BX + back_x) / 2, s * (ya + yb) / 2, zb), ALU, "duvar", 0.4)
    # --- ana panel derin kasası + gömme yuvalar (panel yereli)
    py0, py1, pz0, pz1 = PMIN.y, PMAX.y, PMIN.z, PMAX.z
    for s, yy in ((1, py1), (-1, py0)): box((P["lip_d"], 5, pz1 - pz0 + 4), (FACE_X - P["lip_d"] / 2, yy + s * 2.5, (pz0 + pz1) / 2), ALU, "panel_kasa", 0.8, PANEL)
    um = [PINV @ p for p in grp_corners("UyariMatrisi")]
    gap0, gap1 = min(p.y for p in um) - 4.0, max(p.y for p in um) + 4.0
    for a0, a1 in ((py0 - 5, gap0), (gap1, py1 + 5)):
        box((P["lip_d"], a1 - a0, 3.5), (FACE_X - P["lip_d"] / 2, (a0 + a1) / 2, pz1 + 1.75), ALU, "panel_kasa", 0.8, PANEL)
    box((12, py1 - py0 + 10, 3.0), (FACE_X - 6, (py0 + py1) / 2, pz0 - 1.5), ALU, "panel_kasa", 0.8, PANEL)
    pU = PANEL.to_3x3() @ Vector((0, 1, 0)); pV = PANEL.to_3x3() @ Vector((0, 0, 1))
    for g in ("CRT_Sol", "CRT_Sag", "FDAI", "UyariMatrisi", "AnaAlarm"):
        loc = [PINV @ p for p in grp_corners(g, only=None if g != "AnaAlarm" else ["Govde"])]
        if not loc: continue
        y0, y1 = min(p.y for p in loc) - P["cup_margin"], max(p.y for p in loc) + P["cup_margin"]
        z0, z1 = min(p.z for p in loc) - P["cup_margin"], max(p.z for p in loc) + P["cup_margin"]
        xfront = min(p.x for p in loc)                     # enstrümanın pilota en yakın düzlemi
        pro = min(FACE_X - xfront - 0.2, P.setdefault("pro_" + g, 6.0))   # panelden taşma: enstrüman ön yüzünün gerisinde, görünürlükle kısalır
        depth = max(1.5, pro + 3.0)                  # 3 cm panele gömülü (boşluk kalmaz)
        inner = [(y0, z0), (y1, z0), (y1, z1), (y0, z1)]
        slab(offset_poly(inner, P["cup_w"]), [inner], depth, PANEL @ Vector((FACE_X - pro, 0, 0)), pU, pV, STEEL if g != "UyariMatrisi" else ALU, "yuva_" + g)
        if g.startswith("CRT") and P["hood_crt"] > 0:        # güneş siperi (6 cm), görünürlük denetimiyle kısalır
            box((P["hood_crt"], y1 - y0 + 2 * P["cup_w"], 1.2), (FACE_X - pro - P["hood_crt"] / 2, (y0 + y1) / 2, z1 + P["cup_w"] - 0.6), STEEL, "siper_" + g, 0.3, PANEL)
    # --- gaz kolu kaidesi + ikiz uçuş kolu (koltuk önü; yükseklik görünürlük denetimiyle)
    tx = SEAT_MAX.x + 8.0
    th = (RAF_MIN.z - floor_z) * 0.9 * P["thr_h"] + 6
    box((22, 18, th), (tx, EYE.y, floor_z + th / 2), ALU, "gaz", 1.2)
    box((20, 16, 1.5), (tx, EYE.y, floor_z + th + 0.6), ALU, "gaz", 0.4)
    for dy in (-2.2, 2.2): box((14, 2.2, 1.6), (tx, EYE.y + dy, floor_z + th + 1.6), STEEL, "gaz", 0.3)
    zt = floor_z + th + 1.5; lv = 17 * P["thr_h"]
    curve_tube([(tx - 6, EYE.y, zt), (tx - 3, EYE.y, zt + lv * 0.45), (tx + 1, EYE.y, zt + lv * 0.8), (tx + 3, EYE.y, zt + lv)], 0.9, STEEL, "gaz")
    cyl(1.4, 9, (tx + 3, EYE.y, zt + lv + 1), STEEL, "gaz", axis="y", seg=10)
    sy = (SEAT_MAX.y - SEAT_MIN.y) / 2 + 12.0
    for s in (1, -1):
        y = EYE.y + s * sy; sh = (RAF_MIN.z - floor_z + 18) * P["stick_h"]
        box((14, 14, 6), (tx - 4, y, floor_z + 3), ALU, "kol", 1.0)
        cyl(2.6, sh, (tx - 4, y, floor_z + 6 + sh / 2), ALU, "kol", seg=10)
        b0 = floor_z + 6 + sh
        for k in range(5): cyl(3.6 - 0.25 * k, 0.9, (tx - 4, y, b0 + 0.4 + k * 0.85), STEEL, "kol", seg=10)
        g0 = b0 + 3.0; gh = 16 * P["stick_h"]
        curve_tube([(tx - 4, y, g0), (tx - 5, y, g0 + gh * 0.45), (tx - 9, y, g0 + gh * 0.85), (tx - 11, y, g0 + gh)], 1.5, STEEL, "kol")
        cyl(1.25, 2.2, (tx - 11, y, g0 + gh + 1.5), STEEL, "kol", seg=10)
        box((1.2, 2.4, 3.0), (tx - 9.4, y, g0 + gh - 2.0), STEEL, "kol", 0.3)
    # --- yan duvarlar: kaburga, perçin, kumaş astar, devre kesiciler, korumalı şalterler
    ctop = cmax.z
    bz0, bz1 = ctop + 13.0, min(ctop + 66.0, ceil_z - 45.0)
    gz = min(bz1 + 22.0, ceil_z - 16.0)
    xa, xb = EYE.x, BX - 40.0; xm = (xa + xb) / 2
    def breaker_panel(x0, x1, z0, z1, s, rows, cols, tag):
        zc, xc = (z0 + z1) / 2, (x0 + x1) / 2; y = wall_y(zc, s) - s * 1.6
        box((x1 - x0, 1.6, z1 - z0), (xc, y, zc), ALU, tag, 0.4)
        for r in range(rows):
            z = z0 + (z1 - z0) * (r + 0.6) / (rows + 0.2)
            box((x1 - x0 - 4, 0.3, 1.3), (xc, y - s * 0.95, z - 2.4), ALU, tag, 0.08)
            for c in range(cols): knob((x0 + 2.5 + (x1 - x0 - 5) * (c + 0.5) / cols, y - s * 0.8, z), (0, -s, 0), tag)
    for s in (1, -1):
        for x in (back_x + 37, EYE.x - 4, (EYE.x + BX) / 2 - 6, BX - 39):
            for z0, z1 in ((floor_z + 2, (floor_z + ceil_z) / 2), ((floor_z + ceil_z) / 2, ceil_z - 2)):
                zc = (z0 + z1) / 2; box((4.0, 3.0, z1 - z0), (x, wall_y(zc, s) - s * 1.5, zc), ALU, "kaburga", 0.5)
        for z in (bz0 - 10.0, gz + 8.0):
            box((BX - back_x, 2.6, 4.5), ((BX + back_x) / 2, wall_y(z, s) - s * 1.3, z), ALU, "kaburga", 0.5)
            for zz in (z - 2.0, z + 2.0):
                x = back_x + 8
                while x < BX - 6: stud((x, wall_y(zz, s) - s * 2.6, zz), (0, -s, 0), "percin"); x += 8
        for k, x0 in enumerate((back_x + 6, back_x + 40)):
            if x0 + 30 > EYE.x - 20: continue
            for z0 in (ctop + 10, ctop + 40):
                box((30, 2.4, 26), (x0 + 15, wall_y(z0 + 13, s) - s * 1.2, z0 + 13), FAB, "astar", 3.0)
        zz0, zz1 = bz0, bz1
        if s < 0 and not (DMAX.z + 4 < zz0 or DMIN.z - 4 > zz1):   # sol duvarda DSKY'nin arkasında kalmasın
            zz0 = DMAX.z + 6
        if zz1 - zz0 > 24:
            rows = max(2, int((zz1 - zz0) / 13))
            breaker_panel(xa + 2, xm - 4, zz0, zz1, s, rows, 20, "sigorta")
            breaker_panel(xm + 4, xb - 2, zz0, zz1, s, rows, 20, "sigorta")
        y = wall_y(gz, s) - s * 1.6
        box((xb - xa, 1.6, 12), ((xa + xb) / 2, y, gz), ALU, "salter_sira", 0.4)
        n = 12
        for k in range(n):
            x = xa + 4 + (xb - xa - 8) * (k + 0.5) / n
            knob((x, y - s * 0.8, gz), (0, -s, 0), "salter_sira", 0.8, 0.6)
            cyl(0.28, 3.4, (x, y - s * 2.6, gz + 0.8), STEEL, "salter_sira", axis=("-y" if s > 0 else "y"), seg=6, r2=0.2)
            for dx in (-2.6, 2.6): box((0.4, 4.2, 3.2), (x + dx, y - s * 2.6, gz + 0.2), ALU, "salter_sira", 0.0)
            cyl(0.25, 5.6, (x, y - s * 4.5, gz + 1.6), ALU, "salter_sira", axis="x", seg=6)
    # tavan devre kesici bloğu (gözün üstü ve önü)
    cx = EYE.x + 36.0; cz = ceil_z - 6.5
    box((90, 70, 9), (cx, EYE.y, cz), ALU, "tavan_sigorta", 0.8)
    for sd in (-1, 1):
        for r in range(4):
            box((84, 1.0, 0.4), (cx, EYE.y + sd * (5.0 + r * 7.5), cz - 4.7), ALU, "tavan_sigorta", 0.1)
            for c in range(14): knob((cx - 39 + c * 6.0, EYE.y + sd * (8.5 + r * 7.5), cz - 4.5), (0, 0, -1), "tavan_sigorta")
    # --- kablo demetleri (sol duvar, köşeler) + O2 hortumları
    hz = (bz1 + gz) / 2 if gz - bz1 > 10 else gz - 10
    yl = abs(wall_y(hz, -1)) - 4.0
    HARN = [([(back_x + 6, -yl, hz), (EYE.x, -yl, hz + 1), ((EYE.x + BX) / 2, -yl, hz - 1), (BX - 22, -yl + 3, hz - 12), (BX - 14, -yl + 9, (hz + ctop) / 2), (BX - 16, -yl + 15, ctop + 10)], 7),
            ([(back_x + 6, -(wall0 - 4), floor_z + 6), (EYE.x, -(wall0 - 3), floor_z + 7), (BX - 12, -(wall0 - 5), floor_z + 8), (BX - 4, -(wall0 - 15), floor_z + 24)], 6),
            ([(back_x + 6, abs(wall_y(hz, 1)) - 4, hz), (EYE.x, abs(wall_y(hz, 1)) - 4, hz + 1), ((EYE.x + BX) / 2, abs(wall_y(hz, 1)) - 4, hz - 1), (BX - 22, abs(wall_y(hz, 1)) - 7, hz - 12), (BX - 14, abs(wall_y(hz, 1)) - 13, (hz + ctop) / 2), (BX - 16, abs(wall_y(hz, 1)) - 19, ctop + 10)], 5)]
    for pts, n in HARN:
        smp, L = path_samples(pts, 40)
        for wi in range(n):
            a0 = 2 * math.pi * wi / n; rr = 0.0 if wi == 0 else 1.05; offs = []
            for i, (p, t) in enumerate(smp):
                up = Vector((0, 0, 1)) if abs(t.z) < 0.9 else Vector((0, 1, 0)); n1 = t.cross(up).normalized(); b1 = t.cross(n1)
                a = a0 + i * 0.35; offs.append(tuple(p + (n1 * math.cos(a) + b1 * math.sin(a)) * rr))
            curve_tube(offs[::3] + [offs[-1]], 0.62 if wi == 0 else 0.45, FAB, "kablo", res=3, bevel_res=1)
        for p, t in path_samples(pts, max(3, int(L / 28)))[0]: torus_at(p, t, 2.2, 0.4, STEEL, "kelepce")
    ox = EYE.x - 30.0; oz = ctop + 6.0; oy = abs(wall_y(oz, -1)) - 3.0
    box((14, 6, 12), (ox, -oy, oz), ALU, "o2", 1.0)
    for k, dx in enumerate((0.0, -6.0)):
        hp = [(ox + dx, -oy + 3, oz - 4), (ox + dx + 4, -oy + 12, oz - 16), (ox + dx + 12, -oy + 28, oz - 24),
              (ox + dx + 16, EYE.y - 40 + k * 4, oz - 20), (ox + dx + 14, EYE.y - 26 - k * 4, oz - 10 - k * 14)]
        curve_tube(hp, 1.3, FAB, "o2", res=4, bevel_res=1)
        for p, t in path_samples(hp, 16)[0][1:-1]: torus_at(p, t, 1.35, 0.32, FAB, "o2", 8, 3)
        cyl(2.0, 3.0, hp[-1], STEEL, "o2", axis="y", seg=8)

    # ================= v2 yoğunluk: konsol iç yüzleri, tavan kenarı, korumalı şalterler, kademeli çerçeveler, ek kablolar
    def frame_M(center, U, N, V):
        N, V = Vector(N).normalized(), Vector(V).normalized()
        U = N.cross(V).normalized()                                   # sağ elli taban (ayna yok -> yüz normalleri doğru)
        return Matrix(((U.x, N.x, V.x, center[0]), (U.y, N.y, V.y, center[1]), (U.z, N.z, V.z, center[2]), (0, 0, 0, 1)))
    def wpt(M, x, y, z): return tuple(M @ Vector((x, y, z)))
    def stepped_frame(M, w, h, tag, d1=1.0, b1=1.4, d2=0.5, b2=0.8):
        # dış kasa + içe basamak (iki kademeli çerçeve), yerel y = kabine doğru
        for (cx, cz, sx, sz) in ((0, h / 2 - b1 / 2, w, b1), (0, -h / 2 + b1 / 2, w, b1), (w / 2 - b1 / 2, 0, b1, h - 2 * b1), (-w / 2 + b1 / 2, 0, b1, h - 2 * b1)):
            box((sx, d1, sz), (cx, d1 / 2, cz), ALU, tag, 0.25, M)
        wi, hi = w - 2 * b1, h - 2 * b1
        for (cx, cz, sx, sz) in ((0, hi / 2 - b2 / 2, wi, b2), (0, -hi / 2 + b2 / 2, wi, b2)):
            box((sx, d2, sz), (cx, d2 / 2, cz), STEEL, tag, 0.0, M)
    def guarded_toggle(M, x, z, tag, guard=True):
        knob(wpt(M, x, 0.05, z), M.to_3x3() @ Vector((0, 1, 0)), tag, 0.75, 0.7, 6)
        a = M.to_3x3() @ Vector((0, 1, 0)); up = M.to_3x3() @ Vector((0, 0, 1))
        p0 = Vector(wpt(M, x, 0.8, z)); p1 = p0 + a * 2.6 + up * 0.9
        curve_tube([tuple(p0), tuple(p0.lerp(p1, 0.5)), tuple(p1)], 0.26, STEEL, tag, res=1, bevel_res=0)
        if guard:                                                     # tel koruma barı (U)
            g = [wpt(M, x - 1.9, 0.1, z - 1.2), wpt(M, x - 1.9, 3.4, z - 0.6), wpt(M, x, 3.9, z), wpt(M, x + 1.9, 3.4, z - 0.6), wpt(M, x + 1.9, 0.1, z - 1.2)]
            curve_tube(g, 0.24, STEEL, tag, res=2, bevel_res=0)
    def opanel(M, w, h, rows, cols, tag, toggles=0, seg=6):
        box((w, 1.2, h), (0, -0.6, 0), ALU, tag, 0.3, M)
        stepped_frame(M, w, h, tag)
        rh = (h - 4.0) / max(rows + (1 if toggles else 0), 1)
        for r in range(rows):
            z = -h / 2 + 2.0 + rh * (r + 0.62)
            box((w - 5, 0.25, 1.0), (0, 0.12, z - rh * 0.36), STEEL, tag, 0.0, M)      # etiket şeridi
            for c in range(cols):
                x = -w / 2 + 3.0 + (w - 6.0) * (c + 0.5) / cols
                knob(wpt(M, x, 0.0, z), M.to_3x3() @ Vector((0, 1, 0)), tag, 0.62, 1.2, seg)
        if toggles:
            z = -h / 2 + 2.0 + rh * (rows + 0.5)
            box((w - 5, 0.25, 1.0), (0, 0.12, z - rh * 0.4), STEEL, tag, 0.0, M)
            for k in range(toggles):
                guarded_toggle(M, -w / 2 + 4.0 + (w - 8.0) * (k + 0.5) / toggles, z, tag, guard=(k % 2 == 0))
    # A) konsol iç yüzleri (pilota bakan dikey yüz, ölçülen konsol iç sınırı ±74 cm)
    for s, nm in ((1, "SagKonsol"), (-1, "SolKonsol")):
        lo, hi = aabb(grp_corners(nm)); yi = (lo.y if s > 0 else hi.y)
        x0, x1 = lo.x + 6.0, hi.x - 4.0                             # kollar y=±42 cm'de, panel ±74 cm yüzeyinde: çakışmaz
        for gp in ALL_INSTR:                                          # konsol üstündeki kadranların (Gosterge_6/7) gerisinde kal
            if s * gp.y > abs(yi) - 15 and gp.z > lo.z: x1 = min(x1, gp.x - 6.0)
        z0, z1 = lo.z + 10.0, hi.z - 6.0
        if x1 - x0 > 20 and z1 - z0 > 16:
            M = frame_M(((x0 + x1) / 2, yi - s * 0.2, (z0 + z1) / 2), (s * 1, 0, 0), (0, -s, 0), (0, 0, 1))
            opanel(M, x1 - x0, z1 - z0, 4, int((x1 - x0) / 4.0), "konsol_ic", toggles=5)
    # B) tavan kenarı: duvar-tavan birleşiminde 45° eğik devre kesici şeritleri
    for s in (1, -1):
        zc = ceil_z - 9.0; yw = abs(wall_y(zc, s))
        c = Vector((0, s * (yw - 9.0), zc)); N = Vector((0, -s * 0.7071, -0.7071)); V = Vector((0, s * 0.7071, -0.7071 * -1))
        x0, x1 = EYE.x - 30.0, BX - 48.0
        M = frame_M(((x0 + x1) / 2, c.y, c.z), (1, 0, 0), N, V)
        opanel(M, x1 - x0, 20.0, 3, int((x1 - x0) / 4.4), "tavan_kenar")
        box((x1 - x0 + 6, 2.0, 2.0), ((x0 + x1) / 2, s * (yw - 1.0), ceil_z - 1.0), ALU, "tavan_kenar", 0.3)   # üst bağlantı profili
    # C) yan duvar şalter sırasına tel koruma barları (her 3 şalterden biri kritik)
    for s in (1, -1):
        y = wall_y(gz, s) - s * 1.6; n = 12
        for k in range(0, n, 3):
            x = xa + 4 + (xb - xa - 8) * (k + 0.5) / n
            g = [(x - 2.9, y - s * 0.2, gz - 4.6), (x - 2.9, y - s * 6.2, gz - 3.0), (x, y - s * 7.0, gz - 2.2), (x + 2.9, y - s * 6.2, gz - 3.0), (x + 2.9, y - s * 0.2, gz - 4.6)]
            curve_tube(g, 0.28, STEEL, "koruma", res=2, bevel_res=0)
        box((xb - xa - 4, 0.3, 1.2), ((xa + xb) / 2, y - s * 0.95, gz - 5.0), STEEL, "etiket", 0.0)
    # D) duvar sigorta panellerine kademeli çerçeve
    for s in (1, -1):
        zz0, zz1 = bz0, bz1
        if s < 0 and not (DMAX.z + 4 < zz0 or DMIN.z - 4 > zz1): zz0 = DMAX.z + 6
        if zz1 - zz0 > 24:
            for (x0, x1) in ((xa + 2, xm - 4), (xm + 4, xb - 2)):
                zc = (zz0 + zz1) / 2; y = wall_y(zc, s) - s * 1.6
                M = frame_M(((x0 + x1) / 2, y - s * 0.8, zc), (s, 0, 0), (0, -s, 0), (0, 0, 1))
                stepped_frame(M, x1 - x0 + 2.0, zz1 - zz0 + 2.0, "sigorta_cerceve", 1.2, 1.2, 0.6, 0.7)
    # F) ek kablo demeti: sağ alt köşe (zemin-duvar) + konsol arası hortum
    yr = wall0 - 4
    for pts, n in (([(back_x + 6, yr, floor_z + 6), (EYE.x, yr - 1, floor_z + 7), (BX - 12, yr - 2, floor_z + 8), (BX - 4, yr - 12, floor_z + 24)], 4),):
        smp, L = path_samples(pts, 36)
        for wi in range(n):
            a0 = 2 * math.pi * wi / n; rr = 0.0 if wi == 0 else 1.0; offs = []
            for i, (p, t) in enumerate(smp):
                upv = Vector((0, 0, 1)) if abs(t.z) < 0.9 else Vector((0, 1, 0)); n1 = t.cross(upv).normalized(); b1 = t.cross(n1)
                a = a0 + i * 0.35; offs.append(tuple(p + (n1 * math.cos(a) + b1 * math.sin(a)) * rr))
            curve_tube(offs[::3] + [offs[-1]], 0.6 if wi == 0 else 0.44, FAB, "kablo2", res=3, bevel_res=1)
        for p, t in path_samples(pts, max(3, int(L / 30)))[0]: torus_at(p, t, 2.1, 0.4, STEEL, "kelepce", 8, 3)
    return {"BX": BX, "BZ": BZ, "win_bottom_z": win_bottom_z, "win_top_z": win_top_z, "ceil_z": ceil_z, "floor_z": floor_z, "back_x": back_x,
            "wall0": wall0, "WIN": WIN, "TILT": TILT, "YAWF": YAWF, "MUL": MUL}

# ================================================================== görünürlük denetimi
def targets():
    """Gözden görülmesi gereken noktalar: her ekran/lens/tuş bileşeninin göze dönük yüzü (merkez + %80 köşeler)."""
    T = []
    keys = [("CRT_Sol", ["K3D_CRT_Sol"]), ("CRT_Sag", ["K3D_CRT_Sag"]), ("UyariMatrisi", ["K3D_UyariPanel"]), ("FDAI", ["K3D_FDAI"]),
            ("DSKY", ["K3D_DSKY_Ekran", "DSKY_"]), ("Kadranlar", ["K3D_Gosterge_"]), ("AnaAlarm", ["K3D_AnaAlarmPanel"])]
    for g, only in keys:
        for c in G.get(g, {}).get("bilesenler", []):
            if not any(c["aktor"].startswith(o) or c["aktor"] == o for o in only): continue
            if "Cerceve" in c["aktor"]: continue
            pts = [Vector(p) for p in c["obb_kose"]]; ctr = sum(pts, Vector()) / 8
            near = sorted(pts, key=lambda p: (p - EYE).length)[:4]
            T += [(g, c["aktor"], ctr)] + [(g, c["aktor"], ctr.lerp(p, k)) for p in near for k in (0.75, 0.95)]
    return T
# baş eğilince göz noktası kayar: dinlenme konumu + ±6 cm yukarı/aşağı/ileri örnekleri
EYES = [EYE, EYE + Vector((0, 0, 6)), EYE + Vector((0, 0, -6)), EYE + Vector((6, 0, -4)), EYE + Vector((-4, 0, 4))]
def visibility(geom):
    bvh = BVHTree.FromPolygons([Vector(v) for v in A.V], A.F, all_triangles=False, epsilon=0.0)
    blocked = []; total = 0
    for g, act, p in targets():
        for e in EYES:
            d = p - e; L = d.length; total += 1
            hit = bvh.ray_cast(e, d.normalized(), L - 0.6)
            if hit[0] is not None: blocked.append((g, act, A.TAG[hit[2]]))
    # pencereler: gözden her pencerenin içine (merkez ve alt köşelere yakın) ışın -> kabuğa çarpmamalı
    wblock = 0; wtot = 0
    BX, BZ, TILT, YAWF, MUL = geom["BX"], geom["BZ"], geom["TILT"], geom["YAWF"], geom["MUL"]
    Vt = Vector((-math.sin(TILT), 0, math.cos(TILT)))
    for s in (1, -1):
        O = Vector((BX, EYE.y + s * MUL, BZ)); U = Vector((-math.sin(YAWF), s * math.cos(YAWF), 0)).normalized()
        V = (Vt - U * U.dot(Vt)).normalized()
        W = geom["WIN"]; cu = sum(u for u, v in W) / 4; cv = sum(v for u, v in W) / 4
        for u, v in [(cu, cv)] + [(cu + (wu - cu) * 0.7, cv + (wv - cv) * 0.7) for wu, wv in W]:
            q = O + U * u + V * v; d = q - EYE; wtot += 1
            hit = bvh.ray_cast(EYE, d.normalized(), d.length + 30.0)
            if hit[0] is not None: wblock += 1; blocked.append(("PENCERE", "sag" if s > 0 else "sol", A.TAG[hit[2]]))
    return blocked, total, wblock, wtot

SHRINK = {"siper_CRT_Sol": ("hood_crt", 0.5), "siper_CRT_Sag": ("hood_crt", 0.5), "panel_kasa": ("lip_d", 0.7), "guneslik": ("shield", 0.0),
          "kol": ("stick_h", 0.8), "gaz": ("thr_h", 0.8), "pencere_cerceve": ("fr_d", 0.7)}
log = []
for it in range(12):
    geom = build()
    blocked, total, wblock, wtot = visibility(geom)
    log.append({"tur": it + 1, "ucgen_yaklasik": sum(len(f) - 2 for f in A.F), "ortulen": len(blocked), "hedef": total + wtot,
                "ortuculer": sorted(set(b[2] for b in blocked))})
    if not blocked: break
    changed = False
    for tag in set(b[2] for b in blocked):
        key = next((k for k in SHRINK if tag.startswith(k)), None)
        if key:
            pk, f = SHRINK[key]; P[pk] *= f; changed = True
        elif tag.startswith("yuva_"):
            P["pro_" + tag[5:]] = P.get("pro_" + tag[5:], 6.0) * 0.6; changed = True
    if not changed: break

# ================================================================== tek nesne, UV, materyal, dışa aktarım
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
me = bpy.data.meshes.new("SM_A9_LM_Cockpit")
me.from_pydata([(x * 0.01, -y * 0.01, z * 0.01) for x, y, z in A.V], [], [list(reversed(f)) for f in A.F]); me.update(calc_edges=True)
for i, f in enumerate(me.polygons): f.material_index = A.M[i]
ob = bpy.data.objects.new("SM_A9_LM_Cockpit", me); bpy.context.scene.collection.objects.link(ob)
PREV = {"M_A9_PaintedAluminum": (0.075, 0.078, 0.083, 0.6, 0.45), "M_A9_DarkSteel_Bakelite": (0.025, 0.025, 0.027, 0.5, 0.35), "M_A9_Cables_Fabrics": (0.05, 0.05, 0.043, 0.0, 0.8)}
for name in SLOTS:
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name); mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF"); c = PREV[name]
    bsdf.inputs["Base Color"].default_value = (c[0], c[1], c[2], 1); bsdf.inputs["Metallic"].default_value = c[3]; bsdf.inputs["Roughness"].default_value = c[4]
    ob.data.materials.append(mat)
bpy.context.view_layer.objects.active = ob; ob.select_set(True)
bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.mesh.remove_doubles(threshold=0.00005)
bpy.ops.uv.smart_project(angle_limit=math.radians(66.0), island_margin=0.002, area_weight=0.0, scale_to_bounds=False)
bpy.ops.object.mode_set(mode="OBJECT")
me.calc_loop_triangles(); tris = len(me.loop_triangles)
per = {n: 0 for n in SLOTS}
for lt in me.loop_triangles: per[SLOTS[me.polygons[lt.polygon_index].material_index]] += 1
os.makedirs(os.path.dirname(OUT_FBX), exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
bpy.ops.export_scene.fbx(filepath=OUT_FBX, use_selection=True, apply_unit_scale=True, apply_scale_options="FBX_SCALE_NONE",
                         mesh_smooth_type="FACE", add_leaf_bones=False, bake_anim=False, axis_forward="-Z", axis_up="Y")
geom_out = {k: (round(v, 2) if isinstance(v, float) else v) for k, v in geom.items() if k not in ("WIN",)}
VX = [v[0] for v in A.V]; VY = [v[1] for v in A.V]; VZ = [v[2] for v in A.V]
rep = {"sinir_ue_cm": [[round(min(VX), 2), round(min(VY), 2), round(min(VZ), 2)], [round(max(VX), 2), round(max(VY), 2), round(max(VZ), 2)]], "fbx": OUT_FBX, "blend": OUT_BLEND, "ucgen": tris, "yuva_ucgen": per, "blender": bpy.app.version_string,
       "olcum_dosyasi": JSON_IN, "goz": [round(c, 2) for c in EYE], "gorus_acisi_derece": round(math.degrees(TH), 2),
       "turetilen": geom_out, "pencere_yamuk_uv": geom["WIN"], "parametreler": P, "gorunurluk": log}
json.dump(rep, open(OUT_JSON, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("A9_RAPOR", json.dumps({k: rep[k] for k in ("ucgen", "yuva_ucgen", "gorunurluk")}))

# ================================================================== EEVEE önizleme (kullanıcı ayarları: AgX, Medium High Contrast, 3 ışık)
try:
    def ue(v): return Vector((v[0] * 0.01, -v[1] * 0.01, v[2] * 0.01))
    for g, col, em in (("CRT_Sol", (0.1, 1.0, 0.25), 6.0), ("CRT_Sag", (0.1, 1.0, 0.25), 6.0), ("UyariMatrisi", (1.0, 0.6, 0.15), 2.0),
                       ("FDAI", (0.85, 0.85, 0.8), 0.6), ("DSKY", (0.2, 0.9, 0.3), 1.5), ("AnaPanel", (0.02, 0.02, 0.02), 0.0)):
        for c in G.get(g, {}).get("bilesenler", []):
            if "Yazi" in c["aktor"] or "Kaide" in c["aktor"]: continue
            bm = bmesh.new(); vs = [bm.verts.new(ue(p)) for p in c["obb_kose"]]
            for f in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)):
                try: bm.faces.new([vs[i] for i in f])
                except ValueError: pass
            m2 = bpy.data.meshes.new("p"); bm.to_mesh(m2); bm.free(); o2 = bpy.data.objects.new("p_" + c["aktor"], m2)
            bpy.context.scene.collection.objects.link(o2); mt = bpy.data.materials.new("p"); mt.use_nodes = True
            b = mt.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*col, 1)
            b.inputs["Emission Color"].default_value = (*col, 1); b.inputs["Emission Strength"].default_value = em; o2.data.materials.append(mt)
    bpy.ops.mesh.primitive_plane_add(size=80, location=ue((geom["BX"] + 400, 0, geom["floor_z"] - 300)))
    gm = bpy.data.materials.new("ay"); gm.use_nodes = True; gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.45, 0.45, 0.43, 1)
    bpy.context.object.data.materials.append(gm)
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items.keys() else "BLENDER_EEVEE"
    sc.view_settings.view_transform = "AgX"
    try: sc.view_settings.look = "AgX - Medium High Contrast"
    except Exception: sc.view_settings.look = "Medium High Contrast"
    sc.world = sc.world or bpy.data.worlds.new("w"); sc.world.use_nodes = True
    sc.world.node_tree.nodes["Background"].inputs["Color"].default_value = (0, 0, 0, 1)
    sun = bpy.data.objects.new("Gunes", bpy.data.lights.new("Gunes", "SUN")); sun.data.energy = 3.5; sun.data.color = (0.957, 0.969, 1.0)
    sun.data.angle = math.radians(0.5); sun.rotation_euler = (math.radians(78), 0, math.radians(125)); sc.collection.objects.link(sun)
    ar = bpy.data.objects.new("AyYansima", bpy.data.lights.new("AyYansima", "AREA")); ar.data.energy = 1.2 * 1000; ar.data.size = 2.0
    ar.data.color = (0.784, 0.8, 0.831); ar.location = ue((geom["BX"] + 30, 0, geom["win_bottom_z"] - 20)); sc.collection.objects.link(ar)
    ar.rotation_euler = (Vector((-1, 0, 0.6)).to_track_quat("-Z", "Y")).to_euler()
    pt = bpy.data.objects.new("Enstruman", bpy.data.lights.new("Enstruman", "POINT")); pt.data.energy = 0.15 * 100; pt.data.color = (0.9, 0.85, 0.5)
    pt.location = ue((EYE.x + 40, EYE.y, EYE.z - 25)); sc.collection.objects.link(pt)
    cam = bpy.data.objects.new("PilotGozu", bpy.data.cameras.new("PilotGozu")); sc.collection.objects.link(cam); sc.camera = cam
    cam.data.angle = math.radians(J["goz"].get("fov", 90.0))
    look = Vector(J["goz"]["bakis"]); look = Vector((look.x, -look.y, look.z))
    cam.location = ue(EYE); cam.rotation_euler = look.to_track_quat("-Z", "Y").to_euler()
    sc.render.resolution_x, sc.render.resolution_y = 1920, 1080; sc.render.filepath = OUT_PNG
    bpy.ops.render.render(write_still=True)
    print("A9_ONIZLEME", OUT_PNG)
except Exception as e:
    print("A9_ONIZLEME_HATA", e)
