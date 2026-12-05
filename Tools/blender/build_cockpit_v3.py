# Aether9 KOKPIT v3 - dis govdenin ICINE, ayni koordinatlarla (Blender m, +X ileri, +Y sol/CDR, +Z yukari).
# Kullanim (bpy): run(blend_in, out_dir, render=False) -> dis gövde .blend'ini acar, kokpiti 11_Cockpit_Architecture
# altina kurar, sigma testi yapar, etkilesim manifestosu (JSON) yazar, .blend kaydeder, istenirse 10 render alir.
import bpy, bmesh, math, os, sys, json, random
from mathutils import Vector, Matrix, noise
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import kokpit_layout as K
random.seed(1969)

MAN = []          # etkilesim manifestosu
COLS = {}
M = {}

# ============================================================ temel yardimcilar
def col(name):
    if name in COLS: return COLS[name]
    root = bpy.data.collections.get("11_Cockpit_Architecture")
    c = bpy.data.collections.new(name); root.children.link(c); COLS[name] = c; return c

def mat(name, base, metal=0.0, rough=0.5, emit=None, emit_str=0.0, alpha=None):
    m = bpy.data.materials.get(name)
    if m: M[name] = m; return m
    m = bpy.data.materials.new(name)
    try: m.use_nodes = True
    except Exception: pass
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*base, 1); b.inputs["Metallic"].default_value = metal; b.inputs["Roughness"].default_value = rough
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1); b.inputs["Emission Strength"].default_value = emit_str
    if alpha is not None:
        b.inputs["Transmission Weight"].default_value = 1.0 - alpha; b.inputs["Roughness"].default_value = 0.03
    m.diffuse_color = (*base, 1); M[name] = m; return m

def mk(name, c, bm, m, smooth=False, bev=0.0):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces) if False else None
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); c.objects.link(o)
    mats = m if isinstance(m, (list, tuple)) else [m]
    for mm in mats: o.data.materials.append(mm)
    if smooth:
        try: me.shade_smooth()
        except Exception: pass
    if bev > 0:
        b = o.modifiers.new("Bevel", 'BEVEL'); b.width = bev; b.segments = 1; b.limit_method = 'ANGLE'
    return o

def R_of(U, V, N):  # yerel x=U, y=V, z=N
    return Matrix((U, V, N)).transposed()

def box(name, c, ctr, size, m, R=None, bev=0.0):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts)
    T = (R.to_4x4() if R is not None else Matrix.Identity(4)); T.translation = Vector(ctr)
    bmesh.ops.transform(bm, matrix=T, verts=bm.verts)
    return mk(name, c, bm, m, bev=bev)

def align_z(d):
    d = Vector(d).normalized(); z = Vector((0, 0, 1))
    if abs(d.dot(z)) > 0.9999: return Matrix.Identity(3) if d.z > 0 else Matrix.Rotation(math.pi, 3, 'X')
    return z.rotation_difference(d).to_matrix()

def cyl(name, c, p1, p2, r, m, r2=None, seg=16, smooth=True, caps=True):
    p1, p2 = Vector(p1), Vector(p2); L = max((p2-p1).length, 1e-5)
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=caps, cap_tris=False, segments=seg, radius1=r, radius2=(r if r2 is None else r2), depth=L)
    T = align_z(p2-p1).to_4x4(); T.translation = (p1+p2)/2
    bmesh.ops.transform(bm, matrix=T, verts=bm.verts)
    return mk(name, c, bm, m, smooth=smooth)

def lathe(name, c, prof, m, T=None, seg=32, smooth=True):
    bm = bmesh.new(); rings = []
    for i in range(seg):
        a = 2*math.pi*i/seg
        rings.append([bm.verts.new((r*math.cos(a), r*math.sin(a), z)) for r, z in prof])
    for i in range(seg):
        A, B = rings[i], rings[(i+1) % seg]
        for j in range(len(prof)-1):
            if prof[j][0] < 1e-7 and prof[j+1][0] < 1e-7: continue
            try: bm.faces.new([A[j], B[j], B[j+1], A[j+1]])
            except ValueError: pass
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    if T is not None: bmesh.ops.transform(bm, matrix=T, verts=bm.verts)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return mk(name, c, bm, m, smooth=smooth)

def tube(name, c, pts, r, m, res=6):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 2; cu.resolution_u = res; cu.use_fill_caps = True
    sp = cu.splines.new('BEZIER'); sp.bezier_points.add(len(pts)-1)
    for bp, p in zip(sp.bezier_points, pts): bp.co = p; bp.handle_left_type = bp.handle_right_type = 'AUTO'
    o = bpy.data.objects.new(name, cu); c.objects.link(o); o.data.materials.append(m); return o

def text(name, c, txt, size, m, T):
    cu = bpy.data.curves.new(name, 'FONT'); cu.body = txt; cu.size = size; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'
    cu.resolution_u = 2; cu.extrude = 0.0
    o = bpy.data.objects.new(name, cu); c.objects.link(o); o.matrix_world = T; o.data.materials.append(m); return o

def poly_face(name, c, pts, m, flip=False):
    bm = bmesh.new(); vs = [bm.verts.new(p) for p in pts]; f = bm.faces.new(vs[::-1] if flip else vs)
    return mk(name, c, bm, m)

def join(objs, name, c):
    """Ayni turden cok parcayi tek nesneye birlestir (cizim cagrisi tasarrufu). Depsgraph kullanmaz (guvenli)."""
    objs = [o for o in objs if o is not None]
    if not objs: return None
    bm = bmesh.new(); mats = []
    for o in objs:
        if o.type != 'MESH': continue
        tmp = bmesh.new(); tmp.from_mesh(o.data); tmp.transform(o.matrix_basis)
        remap = []
        for mm in (o.data.materials or [None]):
            if mm not in mats: mats.append(mm)
            remap.append(mats.index(mm))
        for f in tmp.faces: f.material_index = remap[min(f.material_index, len(remap)-1)]
        m2 = bpy.data.meshes.new("_t"); tmp.to_mesh(m2); tmp.free(); bm.from_mesh(m2); bpy.data.meshes.remove(m2)
    for o in objs:
        me = o.data if o.type == 'MESH' else None
        bpy.data.objects.remove(o)
        if me is not None and me.users == 0: bpy.data.meshes.remove(me)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); c.objects.link(ob)
    for mm in mats: ob.data.materials.append(mm)
    return ob

class Frame:
    """Panel yuzu koordinat cercevesi: u saga (izleyiciye gore), v yukari (yuz boyunca), w disari (izleyiciye)."""
    def __init__(self, O, U, V, N, w, h):
        self.O, self.U, self.V, self.N, self.w, self.h = Vector(O), Vector(U).normalized(), Vector(V).normalized(), Vector(N).normalized(), w, h
        self.R = R_of(self.U, self.V, self.N)
    def p(self, u, v, w=0.0): return self.O + self.U*u + self.V*v + self.N*w
    def T(self, u, v, w=0.0):
        T = self.R.to_4x4(); T.translation = self.p(u, v, w); return T

def front_frame(y0, y1, z0, z1, tilt, x_top):
    t = math.radians(tilt)
    V = Vector((math.sin(t), 0, math.cos(t))); U = Vector((0, -1, 0)); N = U.cross(V)
    h = (z1 - z0) / math.cos(t); x_bot = x_top - (z1 - z0)*math.tan(t)
    return Frame((x_bot, y1, z0), U, V, N, y1 - y0, h)

# ============================================================ malzemeler
def materials():
    mat("Ic_Panel_Gri", (0.30, 0.31, 0.32), 0.0, 0.62)
    mat("Ic_Yuz_Siyah", (0.018, 0.018, 0.02), 0.0, 0.55)
    mat("Ic_Yazi_Beyaz", (0.85, 0.85, 0.82), 0.0, 0.5)
    mat("Ic_Yapi_Alu", (0.50, 0.51, 0.52), 0.8, 0.45)
    mat("Ic_Koyu_Metal", (0.08, 0.08, 0.09), 0.85, 0.4)
    mat("Ic_Krom", (0.85, 0.85, 0.85), 1.0, 0.12)
    mat("Ic_Bakelit_Siyah", (0.02, 0.018, 0.016), 0.0, 0.45)
    mat("Ic_Bakelit_Kahve", (0.08, 0.04, 0.02), 0.0, 0.45)
    mat("Ic_Kaucuk", (0.015, 0.015, 0.015), 0.0, 0.8)
    mat("Ic_Kumas_Beta", (0.78, 0.78, 0.75), 0.0, 0.9)
    mat("Ic_Kablo_Beyaz", (0.75, 0.74, 0.70), 0.0, 0.55)
    mat("Ic_Kablo_Siyah", (0.03, 0.03, 0.03), 0.0, 0.6)
    mat("Ic_Cam", (1.0, 1.0, 1.0), 0.0, 0.0, alpha=0.0)
    mat("Ic_Lamba_Amber", (0.6, 0.35, 0.05), 0.0, 0.3, emit=(1.0, 0.55, 0.1), emit_str=2.5)
    mat("Ic_Lamba_Kirmizi", (0.5, 0.05, 0.03), 0.0, 0.3, emit=(1.0, 0.08, 0.04), emit_str=2.5)
    mat("Ic_Lamba_Beyaz", (0.7, 0.7, 0.65), 0.0, 0.3, emit=(1.0, 0.95, 0.85), emit_str=0.3)
    mat("Ic_EL_Yesil", (0.05, 0.35, 0.10), 0.0, 0.3, emit=(0.25, 1.0, 0.35), emit_str=5.0)
    mat("Ic_EL_Sonuk", (0.03, 0.06, 0.035), 0.0, 0.4)
    mat("Ic_CRT_Fosfor", (0.02, 0.08, 0.04), 0.0, 0.08, emit=(0.15, 0.9, 0.35), emit_str=5.0)
    mat("Ic_FDAI_Beyaz", (0.78, 0.78, 0.76), 0.0, 0.35)
    mat("Ic_FDAI_Siyah", (0.03, 0.03, 0.03), 0.0, 0.35)
    mat("Ic_Talkback_Cizgi", (0.85, 0.85, 0.85), 0.0, 0.4)
    mat("Ic_Uyari_Sari", (0.80, 0.60, 0.05), 0.0, 0.5)
    mat("Ic_Korumalik_Kirmizi", (0.45, 0.03, 0.02), 0.0, 0.5)

# ============================================================ KABUK (ic yuzey, pencere/kapak kuyulari)
def oct_pts(R, cz=K.CAB_C[2]):
    return [(R*math.cos(math.radians(22.5+45*k)), cz + R*math.sin(math.radians(22.5+45*k))) for k in range(8)]

def shell():
    c = col("K01_Yapi_Kabuk"); P = M["Ic_Panel_Gri"]
    RI = K.RI; xa, xb, xc = K.X_BACK, K.X_RING - 0.04, K.X_CAP
    o1 = oct_pts(RI); o2 = oct_pts(K.RI_CAP)
    bm = bmesh.new()
    rA = [bm.verts.new((xa, y, z)) for y, z in o1]; rB = [bm.verts.new((xb, y, z)) for y, z in o1]; rC = [bm.verts.new((xc, y, z)) for y, z in o2]
    for k in range(8):
        bm.faces.new([rA[k], rB[k], rB[(k+1)%8], rA[(k+1)%8]])      # ice bakan (sira ters)
        bm.faces.new([rB[k], rC[k], rC[(k+1)%8], rB[(k+1)%8]])
    bm.faces.new(rC)
    # alt bolumu kucuk yuzlere bol (boolean icin)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=3, use_grid_fill=True)
    sh = mk("Kabin_Ic_Kabuk", c, bm, P)
    # normaller iceri: merkeze dogru
    me = sh.data; bm = bmesh.new(); bm.from_mesh(me)
    ctr = Vector((0.8, 0, K.CAB_C[2]))
    for f in bm.faces:
        if f.normal.dot(f.calc_center_median() - ctr) > 0: f.normal_flip()
    bm.to_mesh(me); bm.free()
    # pencere ve kapak kuyulari: kesiciler + kuyu duvarlari
    cutters = []
    W = K.WIN
    for s, sn in ((1, "Sol_CDR"), (-1, "Sag_LMP")):
        tr_front = [Vector((1.425, s*W["y_ust"][0], W["ust_z"])), Vector((1.425, s*W["y_ust"][1], W["ust_z"])), Vector((1.425, s*W["y_alt"][1], W["alt_z"])), Vector((1.425, s*W["y_alt"][0], W["alt_z"]))]
        cen = sum(tr_front, Vector())/4
        tr_back = [Vector((1.17, *(Vector((p.y, p.z)) + (Vector((p.y, p.z)) - Vector((cen.y, cen.z))).normalized()*0.035))) for p in tr_front]
        well(f"Pencere_Kuyusu_{sn}", c, tr_front, tr_back, M["Ic_Panel_Gri"])
        cutters.append(prism_cut(f"Kesici_Pencere_{sn}", tr_front, tr_back))
        window_inner(sn, s, tr_front, tr_back)
    hf = [Vector((1.445, 0.405, 4.43)), Vector((1.445, -0.405, 4.43)), Vector((1.445, -0.405, 3.62)), Vector((1.445, 0.405, 3.62))]
    hb = [Vector((1.22, p.y*1.04, (p.z - 4.025)*1.04 + 4.025)) for p in hf]
    well("Kapak_Kuyusu", c, hf, hb, M["Ic_Panel_Gri"]); cutters.append(prism_cut("Kesici_Kapak", hf, hb))
    for ct in cutters:
        b = sh.modifiers.new(ct.name, 'BOOLEAN'); b.object = ct; b.operation = 'DIFFERENCE'; b.solver = 'EXACT'
        ct.hide_render = True; ct.display_type = 'WIRE'
    hatch_inner(c)
    # orta bolum ic kabugu (zemin ayri), gecis perdesi (dikdortgen - sekizgen)
    x0, x1, y0, z0, z1 = -0.80, K.X_BACK, 1.10, 3.45, 5.60
    faces = [[(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], [(x0, -y0, z1), (x1, -y0, z1), (x1, -y0, z0), (x0, -y0, z0)],
             [(x0, -y0, z1), (x0, y0, z1), (x1, y0, z1), (x1, -y0, z1)], [(x0, -y0, z0), (x0, -y0, z1), (x0, y0, z1), (x0, y0, z0)]]
    for i, f in enumerate(faces):
        o = poly_face(f"Orta_Bolum_Ic_{i}", c, f, P)
        me = o.data; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=4, use_grid_fill=True)
        for ff in bm.faces:
            if ff.normal.dot(ff.calc_center_median() - Vector((-0.3, 0, 4.5))) > 0: ff.normal_flip()
        bm.to_mesh(me); bm.free()
    # gecis perdesi: dikdortgen kenar -> sekizgen kenar koprusu (x=0.15)
    bm = bmesh.new(); rect = []
    for (y, z) in o1:
        ang = math.atan2(z - K.CAB_C[2], y); k = max(abs(math.cos(ang))/y0, abs(math.sin(ang))/((z1 - z0)/2))
        rect.append(bm.verts.new((x1, math.cos(ang)/k, K.CAB_C[2] + math.sin(ang)/k)))
    inner = [bm.verts.new((x1, y, z)) for y, z in o1]
    for k in range(8): bm.faces.new([rect[k], rect[(k+1)%8], inner[(k+1)%8], inner[k]])
    mk("Gecis_Perdesi", c, bm, P)
    # zemin
    zf = K.Z_FLOOR
    floor_pts = [(1.31, 0.50), (1.31, -0.50), (0.15, -0.575), (-0.80, -1.10), (-0.80, 1.10), (0.15, 0.575)]
    o = poly_face("Zemin", c, [(x, y, zf) for x, y in floor_pts][::-1], M["Ic_Yapi_Alu"])
    for x in (1.10, 0.75, 0.40, 0.05, -0.30, -0.65):   # zemin plaka derzleri + kaymaz seritler
        box(f"Zemin_Derz_{x}", c, (x, 0, zf + 0.002), (0.012, 1.0 if x > 0.1 else 2.0, 0.004), M["Ic_Koyu_Metal"])
    return sh

def well(name, c, F, B, m):
    bm = bmesh.new(); vf = [bm.verts.new(p) for p in F]; vb = [bm.verts.new(p) for p in B]
    for i in range(len(F)): bm.faces.new([vf[i], vf[(i+1) % len(F)], vb[(i+1) % len(F)], vb[i]])
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=2, use_grid_fill=True)
    ctr = (sum(F, Vector()) + sum(B, Vector())) / (2*len(F))
    for f in bm.faces:
        if f.normal.dot(f.calc_center_median() - ctr) > 0: f.normal_flip()
    return mk(name, c, bm, m)

def prism_cut(name, F, B):
    c = col("K00_Kesiciler")
    bm = bmesh.new(); vf = [bm.verts.new(p + Vector((0.08, 0, 0))) for p in F]; vb = [bm.verts.new(p - Vector((0.06, 0, 0))) for p in B]
    bm.faces.new(vf); bm.faces.new(vb[::-1])
    for i in range(len(F)): bm.faces.new([vf[i], vb[i], vb[(i+1) % len(F)], vf[(i+1) % len(F)]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = mk(name, c, bm, M["Ic_Panel_Gri"]); o.hide_render = True; o.display_type = 'WIRE'   # yalniz boolean kesici: render/disari aktarim disi
    return o

def window_inner(sn, s, F, B):
    """Ic pencere: ic cam, conta, kalin ic cerceve, civata halkasi, kilit kollari, gunes perdesi rayi."""
    c = col("K02_Pencereler")
    gl = [p + Vector((-0.06, 0, 0)) for p in F]   # ic cam (cift cam)
    poly_face(f"Pencere_Ic_Cam_{sn}", c, gl, M["Ic_Cam"])
    cen = sum(B, Vector())/4
    # ic cerceve: arka agizda kalin cerceve (iki halka arasi)
    bm = bmesh.new()
    outer = [bm.verts.new(p + (p - cen).normalized()*0.055*Vector((0, 1, 1)).length/1.414 + Vector((-0.012, 0, 0))) for p in B]
    inner = [bm.verts.new(p + Vector((-0.012, 0, 0))) for p in B]
    for i in range(4): bm.faces.new([outer[i], outer[(i+1)%4], inner[(i+1)%4], inner[i]])
    ret = bmesh.ops.extrude_face_region(bm, geom=bm.faces[:]); ev = [e for e in ret["geom"] if isinstance(e, bmesh.types.BMVert)]
    bmesh.ops.translate(bm, vec=Vector((-0.022, 0, 0)), verts=ev); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mk(f"Pencere_Ic_Cerceve_{sn}", c, bm, M["Ic_Yapi_Alu"], bev=0.003)
    # kaucuk conta (cam kenarinda)
    for i in range(4):
        a, b = F[i] + Vector((-0.05, 0, 0)), F[(i+1) % 4] + Vector((-0.05, 0, 0))
        cyl(f"Pencere_Conta_{sn}_{i}", c, a, b, 0.008, M["Ic_Kaucuk"], seg=8)
    # civatalar (cerceve boyunca)
    bolts = []
    for i in range(4):
        a, b = B[i], B[(i+1) % 4]; n = max(3, int((b - a).length/0.06))
        for j in range(n):
            p = a.lerp(b, (j+0.5)/n); p = p + (p - cen).normalized()*0.03 + Vector((-0.036, 0, 0))
            bolts.append(cyl(f"_bolt_{sn}_{i}_{j}", c, p, p + Vector((-0.006, 0, 0)), 0.0055, M["Ic_Krom"], seg=6))
    join(bolts, f"Pencere_Civatalar_{sn}", c)
    # kilit kollari (iki adet, cerceve yanlarinda, mandal + kol)
    for j, t in enumerate((0.3, 0.7)):
        a = B[1].lerp(B[2], t) + (B[1].lerp(B[2], t) - cen).normalized()*0.04 + Vector((-0.04, 0, 0))
        box(f"Pencere_Kilit_Govde_{sn}_{j}", c, a, (0.03, 0.035, 0.05), M["Ic_Koyu_Metal"], bev=0.003)
        lv = cyl(f"Pencere_Kilit_Kolu_{sn}_{j}", c, a + Vector((-0.016, 0, 0)), a + Vector((-0.016, -s*0.0, 0.07)), 0.006, M["Ic_Krom"], seg=8)
        MAN.append({"id": lv.name, "tur": "pencere_kilidi", "pivot": list(a + Vector((-0.016, 0, 0))), "eksen": [1, 0, 0], "kurgu": False})
    # kenar tutamaklari (pencere yaninda, asagi bakan)
    p = B[1] + Vector((-0.10, s*0.03, -0.10))
    tube(f"Tutamak_Pencere_{sn}", col("K10_Ayakta_Duzen"), [p, p + Vector((-0.06, 0, 0.0)), p + Vector((-0.06, 0, -0.22)), p + Vector((0, 0, -0.22))], 0.011, M["Ic_Yapi_Alu"])

def hatch_inner(c):
    """On kapak ic yuzu (kapali), kilit kolu, mentese, contalar - LM on kapagi iceri acilir."""
    x = 1.40
    box("On_Kapak_Ic_Panel", c, (x, 0, 4.025), (0.03, 0.78, 0.78), M["Ic_Panel_Gri"], bev=0.004)
    for i, zz in enumerate((3.70, 4.025, 4.35)):
        box(f"On_Kapak_Takviye_{i}", c, (x - 0.025, 0, zz), (0.02, 0.70, 0.03), M["Ic_Yapi_Alu"])
    for i, yy in enumerate((-0.30, 0.0, 0.30)):
        box(f"On_Kapak_Takviye_D_{i}", c, (x - 0.025, yy, 4.025), (0.02, 0.03, 0.70), M["Ic_Yapi_Alu"])
    lv = box("On_Kapak_Kilit_Kolu", c, (x - 0.07, 0.22, 4.10), (0.025, 0.04, 0.22), M["Ic_Koyu_Metal"], bev=0.005)
    MAN.append({"id": lv.name, "tur": "kapak_kolu", "pivot": [x - 0.07, 0.22, 4.0], "eksen": [1, 0, 0], "kurgu": False})
    cyl("On_Kapak_Kilit_Mil", c, (x - 0.02, 0.22, 4.0), (x - 0.07, 0.22, 4.0), 0.018, M["Ic_Krom"], seg=12)
    for zz in (3.75, 4.30):
        cyl(f"On_Kapak_Mentese_{zz}", c, (x - 0.03, -0.39, zz - 0.05), (x - 0.03, -0.39, zz + 0.05), 0.02, M["Ic_Koyu_Metal"], seg=12)
    box("On_Kapak_Basinc_Valfi", c, (x - 0.03, -0.20, 4.30), (0.03, 0.10, 0.06), M["Ic_Koyu_Metal"], bev=0.004)
    kb = cyl("On_Kapak_Valf_Dugmesi", c, (x - 0.045, -0.20, 4.30), (x - 0.075, -0.20, 4.30), 0.022, M["Ic_Bakelit_Siyah"], seg=16)
    MAN.append({"id": kb.name, "tur": "dondurme_dugme", "pivot": [x - 0.045, -0.20, 4.30], "eksen": [-1, 0, 0], "kurgu": False})

# ============================================================ YAPISAL CERCEVELER + KUMAS
def frames():
    c = col("K01_Yapi_Kabuk"); parts = []
    for x in (0.18, 0.72, 1.17):
        pts = oct_pts(K.RI - 0.03)
        for k in range(8):
            (y1, z1), (y2, z2) = pts[k], pts[(k+1) % 8]
            if min(z1, z2) < K.Z_FLOOR + 0.05: continue
            a, b = Vector((x, y1, z1)), Vector((x, y2, z2)); d = (b - a); n = Vector((0, -(a.y + b.y)/2, K.CAB_C[2] - (a.z + b.z)/2)).normalized()
            R = R_of(d.normalized(), n, d.normalized().cross(n))
            parts.append(box(f"_cerceve_{x}_{k}", c, (a + b)/2 + n*0.015, (d.length, 0.045, 0.04), M["Ic_Yapi_Alu"], R=R))
    for k, (y, z) in enumerate(oct_pts(K.RI - 0.025)):
        if z < K.Z_FLOOR + 0.1: continue
        parts.append(cyl(f"_boyuna_{k}", c, (0.16, y, z), (1.20, y, z), 0.018, M["Ic_Yapi_Alu"], seg=6, smooth=False))
    join(parts, "Yapisal_Cerceveler", c)

def quilt(name, c, P, m, cell=0.05, puff=0.018):
    """Kapitone beta kumas yalitim paneli (dikis izleri + sisik ortalar)."""
    P = [Vector(p) for p in P]; U = P[1] - P[0]; V = P[3] - P[0]; n = U.cross(V).normalized()
    nu, nv = max(4, int(U.length/cell)), max(4, int(V.length/cell)); q = 0.15
    bm = bmesh.new(); g = []
    for j in range(nv+1):
        row = []
        for i in range(nu+1):
            u, v = i/nu, j/nv; p = P[0] + U*u + V*v
            e = math.sin(math.pi*u)*math.sin(math.pi*v)
            qu = abs(math.sin(math.pi*(u*U.length)/q)); qv = abs(math.sin(math.pi*(v*V.length)/q))
            row.append(bm.verts.new(p + n*(puff*e**0.3*(qu*qv)**0.5 + 0.002*noise.noise(p*30))))
        g.append(row)
    for j in range(nv):
        for i in range(nu): bm.faces.new([g[j][i], g[j][i+1], g[j+1][i+1], g[j+1][i]])
    return mk(name, c, bm, m, smooth=True)

# ============================================================ ENSTRUMAN KUTUPHANESI (yerel: u saga, v yukari, w disari)
def panel_plate(name, c, F, depth, m=None, bev=0.004):
    """Panel yuzu (6 mm plaka) + cerceve + arka govde (kutu) + kose vidalari."""
    m = m or M["Ic_Panel_Gri"]
    box(f"{name}_Yuz", c, F.p(F.w/2, F.h/2, -0.003), (F.w, F.h, 0.006), m, R=F.R, bev=0.002)
    box(f"{name}_Govde", c, F.p(F.w/2, F.h/2, -0.006 - depth/2), (F.w - 0.01, F.h - 0.01, depth), M["Ic_Koyu_Metal"], R=F.R)
    fr = []
    for (u, v, w_, h_) in ((F.w/2, 0.006, F.w, 0.012), (F.w/2, F.h - 0.006, F.w, 0.012), (0.006, F.h/2, 0.012, F.h), (F.w - 0.006, F.h/2, 0.012, F.h)):
        fr.append(box(f"_{name}_cer_{u:.3f}_{v:.3f}", c, F.p(u, v, 0.004), (w_, h_, 0.008), M["Ic_Yapi_Alu"], R=F.R))
    for (u, v) in ((0.012, 0.012), (F.w - 0.012, 0.012), (0.012, F.h - 0.012), (F.w - 0.012, F.h - 0.012), (F.w/2, 0.012), (F.w/2, F.h - 0.012)):
        fr.append(cyl(f"_{name}_vida_{u:.3f}_{v:.3f}", c, F.p(u, v, 0.008), F.p(u, v, 0.011), 0.004, M["Ic_Krom"], seg=6))
    join(fr, f"{name}_Cerceve", c)

def label_strip(name, c, F, u, v, w, h=0.012, txt=None, size=0.008):
    box(name, c, F.p(u, v, 0.0005), (w, h, 0.001), M["Ic_Yuz_Siyah"], R=F.R)
    if txt: text(name + "_Yazi", c, txt, size, M["Ic_Yazi_Beyaz"], F.T(u, v, 0.0012))

def toggle(name, c, F, u, v, guard=False, up=True, parts=None):
    T = F.T(u, v)
    nut = lathe(f"_{name}_somun", c, [(0.0, 0.0), (0.0075, 0.0), (0.0075, 0.004), (0.0045, 0.004), (0.0045, 0.010), (0.0, 0.010)], M["Ic_Krom"], T=T, seg=6, smooth=False)
    (parts if parts is not None else []).append(nut)
    a = math.radians(18 if up else -18)
    tip = F.p(u, v + 0.022*math.sin(a), 0.010 + 0.022*math.cos(a))
    lev = cyl(f"{name}_Kol", c, F.p(u, v, 0.010), tip, 0.0022, M["Ic_Krom"], r2=0.0028, seg=8)
    MAN.append({"id": lev.name, "tur": "toggle", "pivot": list(F.p(u, v, 0.010)), "eksen": list(F.U), "kurgu": False})
    if guard:
        g = []
        for s in (-1, 1):
            g.append(box(f"_{name}_kor_{s}", c, F.p(u + s*0.012, v + 0.004, 0.016), (0.002, 0.030, 0.032), M["Ic_Korumalik_Kirmizi"], R=F.R))
        g.append(box(f"_{name}_kor_ust", c, F.p(u, v + 0.019, 0.030), (0.026, 0.002, 0.006), M["Ic_Korumalik_Kirmizi"], R=F.R))
        if parts is not None: parts.extend(g)
    return lev

def knob(name, c, F, u, v, r=0.012, m=None, interact=True):
    T = F.T(u, v)
    o = lathe(name, c, [(0, 0), (r*1.25, 0), (r*1.25, 0.003), (r, 0.005), (r*0.92, 0.016), (r*0.6, 0.019), (0, 0.019)], m or M["Ic_Bakelit_Kahve"], T=T, seg=24)
    box(f"_{name}_isaret", c, F.p(u, v + r*0.5, 0.0195), (0.0016, r*0.9, 0.001), M["Ic_Yazi_Beyaz"], R=F.R)
    for k in range(12):   # dugme arkasindaki ayar skalasi
        a = math.radians(-135 + 270*k/11); box(f"_{name}_sk_{k}", c, F.p(u + math.sin(a)*r*1.8, v + math.cos(a)*r*1.8, 0.0006), (0.0012, 0.004, 0.001), M["Ic_Yazi_Beyaz"], R=F.R @ Matrix.Rotation(-a, 3, 'Z'))
    if interact: MAN.append({"id": name, "tur": "dondurme_dugme", "pivot": list(F.p(u, v)), "eksen": list(F.N), "kurgu": False})
    return o

def round_meter(name, c, F, u, v, r=0.035, needle_deg=30):
    T = F.T(u, v)
    lathe(f"{name}_Cerceve", c, [(r*0.92, -0.06), (r*1.12, -0.06), (r*1.15, 0.0), (r*1.12, 0.008), (r*0.95, 0.010), (r*0.92, 0.002)], M["Ic_Koyu_Metal"], T=T, seg=32)
    box(f"{name}_Yuz", c, F.p(u, v, 0.0), (r*1.84, r*1.84, 0.002), M["Ic_Yuz_Siyah"], R=F.R) if False else lathe(f"{name}_Yuz", c, [(0, 0), (r*0.93, 0), (r*0.93, 0.001), (0, 0.001)], M["Ic_Yuz_Siyah"], T=T, seg=32)
    ticks = []
    for k in range(13):
        a = math.radians(-120 + 240*k/12); L = 0.007 if k % 3 == 0 else 0.004
        ticks.append(box(f"_{name}_t{k}", c, F.p(u + math.sin(a)*(r*0.80 - L/2), v + math.cos(a)*(r*0.80 - L/2), 0.0016), (0.0012, L, 0.0008), M["Ic_Yazi_Beyaz"], R=F.R @ Matrix.Rotation(-a, 3, 'Z')))
    join(ticks, f"{name}_Skala", c)
    a = math.radians(needle_deg)
    nd = box(f"{name}_Ibre", c, F.p(u + math.sin(a)*r*0.35, v + math.cos(a)*r*0.35, 0.004), (0.0016, r*0.75, 0.001), M["Ic_Yazi_Beyaz"], R=F.R @ Matrix.Rotation(-a, 3, 'Z'))
    MAN.append({"id": nd.name, "tur": "ibre", "pivot": list(F.p(u, v, 0.004)), "eksen": list(F.N), "kurgu": False})
    cyl(f"_{name}_gobek", c, F.p(u, v, 0.002), F.p(u, v, 0.006), 0.003, M["Ic_Koyu_Metal"], seg=8)
    lathe(f"{name}_Cam", c, [(0, 0.011), (r*0.95, 0.009), (r*0.95, 0.0085), (0, 0.0105)], M["Ic_Cam"], T=T, seg=32)

def tape_meter(name, c, F, u, v, w=0.035, h=0.16):
    box(f"{name}_Govde", c, F.p(u, v, -0.05), (w + 0.012, h + 0.02, 0.10), M["Ic_Koyu_Metal"], R=F.R, bev=0.003)
    box(f"{name}_Pencere_Cerceve", c, F.p(u, v, 0.003), (w + 0.012, h + 0.02, 0.006), M["Ic_Yuz_Siyah"], R=F.R)
    cyl(f"{name}_Serit_Tambur", c, F.p(u - w/2 + 0.004, v, -0.012), F.p(u + w/2 - 0.004, v, -0.012), 0.012, M["Ic_Yazi_Beyaz"], seg=16) if False else None
    box(f"{name}_Serit", c, F.p(u, v, -0.004), (w - 0.006, h - 0.01, 0.002), M["Ic_Yazi_Beyaz"], R=F.R)
    tk = []
    for k in range(17):
        L = 0.012 if k % 4 == 0 else 0.006
        tk.append(box(f"_{name}_tk{k}", c, F.p(u - w/2 + 0.004 + L/2, v - h/2 + 0.01 + k*(h - 0.02)/16, -0.0028), (L, 0.0012, 0.0008), M["Ic_Yuz_Siyah"], R=F.R))
    join(tk, f"{name}_Serit_Cizgi", c)
    box(f"{name}_Isaret", c, F.p(u, v, 0.0005), (w, 0.0025, 0.001), M["Ic_Lamba_Kirmizi"], R=F.R)
    box(f"{name}_Cam", c, F.p(u, v, 0.004), (w, h, 0.0015), M["Ic_Cam"], R=F.R)

def lamp(name, c, F, u, v, w=0.022, h=0.014, m=None, parts=None):
    a = box(f"_{name}_bez", c, F.p(u, v, 0.002), (w + 0.004, h + 0.004, 0.004), M["Ic_Yuz_Siyah"], R=F.R)
    b = box(name, c, F.p(u, v, 0.0045), (w, h, 0.003), m or M["Ic_Lamba_Amber"], R=F.R)
    if parts is not None: parts.append(a)
    return b

def lamp_matrix(name, c, F, u, v, cols=4, rows=3, w=0.026, h=0.016):
    box(f"{name}_Cerceve", c, F.p(u, v, 0.003), (cols*(w + 0.004) + 0.008, rows*(h + 0.004) + 0.008, 0.006), M["Ic_Koyu_Metal"], R=F.R, bev=0.002)
    mats = [M["Ic_Lamba_Amber"], M["Ic_Lamba_Kirmizi"], M["Ic_Lamba_Beyaz"]]
    ps = []; Ls = []
    for j in range(rows):
        for i in range(cols):
            uu = u - (cols - 1)*(w + 0.004)/2 + i*(w + 0.004); vv = v + (rows - 1)*(h + 0.004)/2 - j*(h + 0.004)
            Ls.append(lamp(f"{name}_L{j}{i}", c, F, uu, vv, w, h, mats[(i + j) % 3 if j == 0 else 0], parts=ps))
            MAN.append({"id": f"{name}_L{j}{i}", "tur": "uyari_lambasi", "pivot": list(F.p(uu, vv, 0.005)), "eksen": list(F.N), "kurgu": False})
    join(ps, f"{name}_Bezeller", c)

def push_light(name, c, F, u, v, s=0.032, m=None, kind="ana_alarm"):
    lathe(f"{name}_Yaka", c, [(s*0.62, 0), (s*0.78, 0), (s*0.78, 0.008), (s*0.62, 0.012)], M["Ic_Koyu_Metal"], T=F.T(u, v), seg=24)
    b = box(name, c, F.p(u, v, 0.010), (s, s, 0.012), m or M["Ic_Lamba_Kirmizi"], R=F.R, bev=0.002)
    MAN.append({"id": name, "tur": kind, "pivot": list(F.p(u, v, 0.010)), "eksen": list(F.N), "kurgu": False})
    return b

def seven_seg(name, c, F, u, v, digits, hgt=0.012, lit=None, mon=None, moff=None, parts=None):
    """7 parcali EL haneler (gercek geometri). digits: str (' ' bos, '-' eksi, '+' arti)"""
    SEG = {'0': "abcdef", '1': "bc", '2': "abged", '3': "abgcd", '4': "fgbc", '5': "afgcd", '6': "afgedc", '7': "abc", '8': "abcdefg", '9': "abfgcd", '-': "g", '+': "gp", ' ': ""}
    wdt = hgt*0.55; th = hgt*0.13
    geo = {'a': (0, hgt/2, wdt, th), 'g': (0, 0, wdt, th), 'd': (0, -hgt/2, wdt, th), 'f': (-wdt/2, hgt/4, th, hgt/2), 'b': (wdt/2, hgt/4, th, hgt/2),
           'e': (-wdt/2, -hgt/4, th, hgt/2), 'c': (wdt/2, -hgt/4, th, hgt/2), 'p': (0, 0, th, hgt*0.6)}
    on, off = [], []
    for i, ch in enumerate(digits):
        x0 = u + i*hgt*0.85
        for sname, (dx, dy, ww, hh) in geo.items():
            if sname == 'p' and ch != '+': continue
            lit_ = sname in SEG.get(ch, "")
            o = box(f"_{name}_{i}{sname}", c, F.p(x0 + dx, v + dy, 0.0062), (ww, hh, 0.0012), (mon if lit_ else moff), R=F.R)
            (on if lit_ else off).append(o)
    j1 = join(on, f"{name}_Yanik", c); j2 = join(off, f"{name}_Sonuk", c)
    return j1, j2

def fdai(name, c, F, u, v, size=0.25):
    """FDAI 8-top: kare kasa, yuvarlak acilik, iki renkli top + enlem/boylam halkalari, hata/hiz ibreleri, yuvarlanma skalasi."""
    box(f"{name}_Kasa", c, F.p(u, v, -0.09), (size, size, 0.18), M["Ic_Koyu_Metal"], R=F.R, bev=0.006)
    bm = bmesh.new()   # on bezel: kare plaka, ortasi delik (halka koprusu)
    r_o = size*0.40; outer = []; inner = []
    for k in range(32):
        a = 2*math.pi*k/32
        ca, sa = math.cos(a), math.sin(a); sc = (size/2 - 0.004)/max(abs(ca), abs(sa))
        outer.append(bm.verts.new(F.p(u + ca*sc, v + sa*sc, 0.006))); inner.append(bm.verts.new(F.p(u + ca*r_o, v + sa*r_o, 0.006)))
    for k in range(32): bm.faces.new([outer[k], outer[(k+1) % 32], inner[(k+1) % 32], inner[k]])
    mk(f"{name}_Bezel", c, bm, M["Ic_Yuz_Siyah"])
    lathe(f"{name}_Halka", c, [(r_o, 0.0), (r_o + 0.008, 0.0), (r_o + 0.008, 0.009), (r_o, 0.009)], M["Ic_Yapi_Alu"], T=F.T(u, v), seg=48)
    # top (orijini merkezde -> etkilesim/donus icin)
    rb = r_o*0.96; ctr = F.p(u, v, -rb*0.45)
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=40, v_segments=24, radius=rb)
    for f in bm.faces: f.material_index = 0 if f.calc_center_median().z > 0 else 1
    me = bpy.data.meshes.new(f"{name}_Top"); bm.to_mesh(me); bm.free()
    ball = bpy.data.objects.new(f"{name}_Top", me); c.objects.link(ball); me.materials.append(M["Ic_FDAI_Beyaz"]); me.materials.append(M["Ic_FDAI_Siyah"])
    try: me.shade_smooth()
    except Exception: pass
    ring_parts = []
    for lat in (-60, -30, 30, 60):   # enlem halkalari (yukseltilmis cizgiler)
        rr = rb*math.cos(math.radians(lat)); zz = rb*math.sin(math.radians(lat))
        t = lathe(f"_{name}_lat{lat}", c, [(rr*1.004, zz - 0.0012), (rr*1.012, zz), (rr*1.004, zz + 0.0012)], M["Ic_FDAI_Siyah"] if lat > 0 else M["Ic_FDAI_Beyaz"], seg=48)
        ring_parts.append(t)
    for lon in range(0, 180, 30):   # boylam halkalari
        t = lathe(f"_{name}_lon{lon}", c, [(rb*1.006, -0.0012), (rb*1.012, 0), (rb*1.006, 0.0012)], M["Ic_Yazi_Beyaz"], seg=48,
                  T=(Matrix.Rotation(math.radians(lon), 4, 'Z') @ Matrix.Rotation(math.pi/2, 4, 'X')))
        ring_parts.append(t)
    rj = join(ring_parts, f"_{name}_halkalar", c)
    ball_b = join([ball, rj], f"{name}_Top", c)
    # topu panel cercevesine yerlestir: yerel Z = panel V (yukari) -> top kutuplari yukari/asagi
    me = ball_b.data
    T = Matrix.Translation(ctr) @ R_of(F.U, F.N.cross(F.U).normalized() * -1, F.V).to_4x4() if False else None
    Rm = R_of(F.U, -F.N, F.V).to_4x4()   # yerel x->U, y->-N(ice), z->V(yukari)
    for vv in me.vertices: vv.co = (Rm @ vv.co.to_4d()).to_3d()
    me.update(); ball_b.location = ctr
    MAN.append({"id": ball_b.name, "tur": "fdai_top", "pivot": list(ctr), "eksen": list(F.V), "kurgu": False})
    # hata ibreleri (yuvarlanma: ust, yunuslama: sag, sapma: alt) + hiz skalalari (kenarlarda)
    ndl = []
    ndl.append(box(f"{name}_Ibre_Yuvarlanma", c, F.p(u + 0.004, v + r_o*0.55, 0.012), (0.003, r_o*0.6, 0.0015), M["Ic_Lamba_Amber"], R=F.R))
    ndl.append(box(f"{name}_Ibre_Yunuslama", c, F.p(u + r_o*0.55, v - 0.006, 0.012), (r_o*0.6, 0.003, 0.0015), M["Ic_Lamba_Amber"], R=F.R))
    ndl.append(box(f"{name}_Ibre_Sapma", c, F.p(u - 0.005, v - r_o*0.55, 0.012), (0.003, r_o*0.6, 0.0015), M["Ic_Lamba_Amber"], R=F.R))
    for n_ in ndl: MAN.append({"id": n_.name, "tur": "ibre", "pivot": list(F.p(u, v, 0.012)), "eksen": list(F.N), "kurgu": False})
    sk = []
    for k in range(37):   # yuvarlanma skalasi (her 10 derece)
        a = math.radians(k*10); L = 0.010 if k % 3 == 0 else 0.005
        sk.append(box(f"_{name}_rs{k}", c, F.p(u + math.sin(a)*(r_o + 0.016), v + math.cos(a)*(r_o + 0.016), 0.0068), (0.0013, L, 0.0008), M["Ic_Yazi_Beyaz"], R=F.R @ Matrix.Rotation(-a, 3, 'Z')))
    for side, (du, dv, ww, hh) in {"ust": (0, size/2 - 0.012, size*0.6, 0.004), "alt": (0, -size/2 + 0.012, size*0.6, 0.004), "sag": (size/2 - 0.012, 0, 0.004, size*0.6)}.items():
        sk.append(box(f"_{name}_hiz_{side}", c, F.p(u + du, v + dv, 0.0066), (ww, hh, 0.001), M["Ic_Yazi_Beyaz"], R=F.R))
        for k in range(-4, 5):
            off = k*size*0.07
            sk.append(box(f"_{name}_hiz_{side}_{k}", c, F.p(u + du + (off if hh < ww else 0), v + dv + (off if ww < hh else 0), 0.0068), (0.0015 if hh < ww else 0.008, 0.008 if hh < ww else 0.0015, 0.0008), M["Ic_Yazi_Beyaz"], R=F.R))
    join(sk, f"{name}_Skalalar", c)
    box(f"{name}_Ucak_Simgesi", c, F.p(u, v, 0.013), (r_o*0.9, 0.003, 0.0015), M["Ic_Lamba_Amber"], R=F.R)
    knob(f"{name}_Ayar_Dugmesi", c, F, u + size/2 - 0.022, v - size/2 + 0.022, r=0.009, m=M["Ic_Bakelit_Siyah"])
    box(f"{name}_Cam", c, F.p(u, v, 0.010), (r_o*2, r_o*2, 0.0015), M["Ic_Cam"], R=F.R)

def crt(name, c, F, u, v, sw=0.15, sh=0.12, depth=0.28):
    """Analog CRT osiloskop (KURGU Aether9): derin konik govde, egri ekran, graticule, siperlik, dugmeler, havalandirma."""
    bw, bh = sw + 0.06, sh + 0.075
    bm = bmesh.new()   # konik arka govde
    f_ = [F.p(u + a*bw/2, v + 0.012 + b*bh/2, -0.004) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    b_ = [F.p(u + a*bw*0.28, v + 0.012 + b*bh*0.3, -depth) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    vf = [bm.verts.new(p) for p in f_]; vb = [bm.verts.new(p) for p in b_]
    for i in range(4): bm.faces.new([vf[i], vf[(i+1) % 4], vb[(i+1) % 4], vb[i]])
    bm.faces.new(vb[::-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mk(f"{name}_Govde", c, bm, M["Ic_Koyu_Metal"], bev=0.004)
    box(f"{name}_Bezel", c, F.p(u, v + 0.012, 0.004), (bw, bh, 0.012), M["Ic_Panel_Gri"], R=F.R, bev=0.004)
    bm = bmesh.new(); nu, nv = 16, 12; g = []   # egri fosfor ekran
    for j in range(nv + 1):
        row = []
        for i in range(nu + 1):
            a, b = i/nu - 0.5, j/nv - 0.5
            row.append(bm.verts.new(F.p(u + a*sw, v + 0.02 + b*sh, 0.002 + 0.008*(1 - (2*a)**2)*(1 - (2*b)**2))))
        g.append(row)
    for j in range(nv):
        for i in range(nu): bm.faces.new([g[j][i], g[j][i+1], g[j+1][i+1], g[j+1][i]])
    scr = mk(f"{name}_Ekran", c, bm, M["Ic_CRT_Fosfor"], smooth=True)
    MAN.append({"id": scr.name, "tur": "crt_ekran", "pivot": list(F.p(u, v + 0.02, 0.006)), "eksen": list(F.N), "kurgu": True})
    gr = []
    for i in range(-5, 6): gr.append(box(f"_{name}_gx{i}", c, F.p(u + i*sw/10, v + 0.02, 0.0115), (0.0008, sh, 0.0005), M["Ic_Yuz_Siyah"], R=F.R))
    for j in range(-4, 5): gr.append(box(f"_{name}_gy{j}", c, F.p(u, v + 0.02 + j*sh/8, 0.0115), (sw, 0.0008, 0.0005), M["Ic_Yuz_Siyah"], R=F.R))
    join(gr, f"{name}_Graticule", c)
    sv = []   # siperlik (hood)
    for (du, dv, ww, hh) in ((0, sh/2 + 0.012, sw + 0.02, 0.004), (-(sw/2 + 0.008), 0, 0.004, sh + 0.02), ((sw/2 + 0.008), 0, 0.004, sh + 0.02)):
        sv.append(box(f"_{name}_sip_{du:.3f}", c, F.p(u + du, v + 0.02 + dv, 0.025), (ww, hh, 0.04) if False else (max(ww, 0.004), max(hh, 0.004), 0.035), M["Ic_Yuz_Siyah"], R=F.R))
    join(sv, f"{name}_Siperlik", c)
    for i, nm in enumerate(("Parlaklik", "Odak", "X_Konum", "Y_Konum")):
        knob(f"{name}_Dugme_{nm}", c, F, u - 0.06 + i*0.04, v - sh/2 - 0.012, r=0.0085)
    toggle(f"{name}_Guc", c, F, u + 0.10, v - sh/2 - 0.012)
    vents = []
    for k in range(6):
        for s in (-1, 1):
            vents.append(box(f"_{name}_hav_{k}_{s}", c, F.p(u + s*(bw/2*0.75), v + 0.012 - 0.03 + k*0.012, -depth*0.45), (0.006, 0.004, 0.06), M["Ic_Yuz_Siyah"], R=F.R))
    join(vents, f"{name}_Havalandirma", c)

def cb_panel(name, c, F, rows, cols, u0, v0, du=0.034, dv=0.052, row_names=None):
    """Devre kesici dizisi: her kesici gercek 3B (govde, beyaz yaka, siyah piston). Etiket seritleri sira altinda."""
    bodies, collars, plungers = [], [], []
    for j in range(rows):
        vv = v0 - j*dv
        label_strip(f"{name}_Etiket_{j}", c, F, u0 + (cols - 1)*du/2, vv - 0.020, cols*du, 0.010, (row_names[j] if row_names else None), 0.006)
        for i in range(cols):
            uu = u0 + i*du; T = F.T(uu, vv)
            bodies.append(lathe(f"_{name}_g{j}{i}", c, [(0, 0), (0.0085, 0), (0.0085, 0.003), (0.0062, 0.003), (0.0062, 0.0055), (0, 0.0055)], M["Ic_Koyu_Metal"], T=T, seg=10, smooth=False))
            pulled = random.random() < 0.06   # bazi kesiciler acik (cekilmis) -> beyaz yaka gorunur
            collars.append(lathe(f"_{name}_y{j}{i}", c, [(0.0048, 0.0055), (0.0052, 0.0055), (0.0052, 0.0055 + (0.006 if pulled else 0.0015)), (0.0048, 0.0055 + (0.006 if pulled else 0.0015))], M["Ic_Yazi_Beyaz"], T=T, seg=10, smooth=False))
            plungers.append(lathe(f"_{name}_p{j}{i}", c, [(0, 0.0055 + (0.006 if pulled else 0.0015)), (0.0047, 0.0055 + (0.006 if pulled else 0.0015)), (0.0047, 0.016 + (0.0045 if pulled else 0)), (0.0035, 0.018 + (0.0045 if pulled else 0)), (0, 0.018 + (0.0045 if pulled else 0))], M["Ic_Bakelit_Siyah"], T=T, seg=10))
            MAN.append({"id": f"{name}_K{j:02d}{i:02d}", "tur": "devre_kesici", "pivot": list(F.p(uu, vv, 0.006)), "eksen": list(F.N), "durum": "acik" if pulled else "kapali", "kurgu": False})
    join(bodies, f"{name}_Kesici_Govdeler", c); join(collars, f"{name}_Kesici_Yakalar", c); join(plungers, f"{name}_Kesici_Pistonlar", c)

def talkback(name, c, F, u, v, r=0.011, striped=True):
    lathe(f"{name}_Cerceve", c, [(r, 0), (r*1.35, 0), (r*1.35, 0.004), (r, 0.004)], M["Ic_Koyu_Metal"], T=F.T(u, v), seg=20)
    lathe(f"{name}_Zemin", c, [(0, 0.0005), (r, 0.0005), (r, 0.001), (0, 0.001)], M["Ic_Yuz_Siyah"], T=F.T(u, v), seg=20)
    if striped:   # berber diregi (capraz cizgiler)
        st = []
        for k in range(-3, 4):
            st.append(box(f"_{name}_c{k}", c, F.p(u + k*r*0.32, v, 0.0016), (r*0.14, r*1.7, 0.0006), M["Ic_Talkback_Cizgi"], R=F.R @ Matrix.Rotation(math.radians(45), 3, 'Z')))
        j = join(st, f"{name}_Cizgiler", c)
    MAN.append({"id": name, "tur": "talkback", "pivot": list(F.p(u, v, 0.002)), "eksen": list(F.N), "kurgu": False})

def drum_counter(name, c, F, u, v, digits="104235", hgt=0.018):
    w = len(digits)*hgt*0.75 + 0.02
    box(f"{name}_Govde", c, F.p(u, v, -0.03), (w, hgt + 0.02, 0.06), M["Ic_Koyu_Metal"], R=F.R, bev=0.003)
    box(f"{name}_On", c, F.p(u, v, 0.002), (w, hgt + 0.02, 0.004), M["Ic_Yuz_Siyah"], R=F.R)
    for i, d in enumerate(digits):
        uu = u - w/2 + 0.01 + hgt*0.375 + i*hgt*0.75
        cyl(f"_{name}_tambur{i}", c, F.p(uu - hgt*0.33, v, -0.006), F.p(uu + hgt*0.33, v, -0.006), hgt*0.55, M["Ic_Yuz_Siyah"], seg=12)
        text(f"{name}_Hane{i}", c, d, hgt*0.8, M["Ic_Yazi_Beyaz"], F.T(uu, v, 0.0045))
        if i in (1, 3): box(f"_{name}_ayrac{i}", c, F.p(uu + hgt*0.375, v, 0.0045), (0.0015, hgt*0.7, 0.001), M["Ic_Yazi_Beyaz"], R=F.R)
    box(f"{name}_Cam", c, F.p(u, v, 0.005), (w - 0.006, hgt + 0.012, 0.0012), M["Ic_Cam"], R=F.R)
    MAN.append({"id": name, "tur": "mekanik_sayac", "pivot": list(F.p(u, v)), "eksen": list(F.N), "kurgu": False})

def keypad(name, c, F, u0, v0, layout, kw=0.019, kh=0.017, gap=0.004, size=0.0045):
    """Tus takimi: her tus ayri nesne (basma ekseni = panel normali) + tus yazisi."""
    keys = []
    for (r_, c_, lab) in layout:
        uu = u0 + c_*(kw + gap); vv = v0 - r_*(kh + gap)
        k = box(f"{name}_Tus_{lab.replace(' ', '_').replace('+', 'Arti').replace('-', 'Eksi')}", c, F.p(uu, vv, 0.006), (kw, kh, 0.010), M["Ic_Bakelit_Siyah"], R=F.R, bev=0.0015)
        text(f"{k.name}_Yazi", c, lab, size if len(lab) > 2 else size*1.5, M["Ic_Yazi_Beyaz"], F.T(uu, vv, 0.0112))
        MAN.append({"id": k.name, "tur": "tus", "pivot": list(F.p(uu, vv, 0.006)), "eksen": list(F.N), "kurgu": False, "etiket": lab})
        keys.append(k)
    return keys

def dsky(name, c, F, u, v):
    """Block II DSKY (8x8x7 in ~ 0.203 x 0.203 x 0.178 m): durum lambalari, EL ekran, 19 tus."""
    W_, H_ = 0.203, 0.203
    box(f"{name}_Sasi", c, F.p(u, v, -0.089), (W_, H_, 0.178), M["Ic_Koyu_Metal"], R=F.R, bev=0.004)
    box(f"{name}_On_Plaka", c, F.p(u, v, 0.002), (W_, H_, 0.004), M["Ic_Panel_Gri"], R=F.R, bev=0.002)
    for (a, b) in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        cyl(f"_{name}_vida{a}{b}", c, F.p(u + a*(W_/2 - 0.008), v + b*(H_/2 - 0.008), 0.004), F.p(u + a*(W_/2 - 0.008), v + b*(H_/2 - 0.008), 0.0065), 0.0035, M["Ic_Krom"], seg=6)
    # sol ust: durum lambalari 2 sutun x 7
    ul, vt = u - W_/2 + 0.012, v + H_/2 - 0.012
    box(f"{name}_Lamba_Paneli", c, F.p(ul + 0.034, vt - 0.040, 0.004), (0.072, 0.085, 0.004), M["Ic_Yuz_Siyah"], R=F.R)
    names = ["UPLINK", "TEMP", "NO ATT", "GIMBAL", "STBY", "PROG", "KEY REL", "RESTART", "OPR ERR", "TRACKER", "", "ALT", "", "VEL"]
    ps = []
    for i in range(14):
        cc, rr = i % 2, i // 2
        uu = ul + 0.017 + cc*0.034; vv = vt - 0.006 - rr*0.0115
        mm = M["Ic_Lamba_Amber"] if names[i] in ("TEMP", "GIMBAL", "PROG", "RESTART", "TRACKER", "ALT", "VEL") else M["Ic_Lamba_Beyaz"]
        lp = lamp(f"{name}_Lamba_{i:02d}", c, F, uu, vv, 0.030, 0.0085, mm, parts=ps)
        MAN.append({"id": lp.name, "tur": "dsky_lamba", "pivot": list(F.p(uu, vv, 0.005)), "eksen": list(F.N), "kurgu": False, "etiket": names[i]})
    join(ps, f"{name}_Lamba_Bezeller", c)
    # sag ust: EL ekran (girintili pencere)
    ue = u + 0.045; ve = v + H_/2 - 0.052
    box(f"{name}_EL_Pencere", c, F.p(ue, ve, 0.0035), (0.090, 0.085, 0.003), M["Ic_EL_Sonuk"], R=F.R)
    lamp(f"{name}_COMP_ACTY", c, F, ue - 0.028, ve + 0.030, 0.020, 0.014, M["Ic_EL_Yesil"])
    for (lab, du_, dv_) in (("PROG", 0.020, 0.036), ("VERB", -0.028, 0.012), ("NOUN", 0.020, 0.012)):
        box(f"{name}_Etiket_{lab}", c, F.p(ue + du_, ve + dv_, 0.0052), (0.020, 0.0045, 0.0006), M["Ic_EL_Yesil"], R=F.R)
    on_, off_ = M["Ic_EL_Yesil"], M["Ic_EL_Sonuk"]
    seven_seg(f"{name}_PROG", c, F, ue + 0.011, ve + 0.024, "63", 0.012, mon=on_, moff=off_)
    seven_seg(f"{name}_VERB", c, F, ue - 0.037, ve + 0.000, "16", 0.012, mon=on_, moff=off_)
    seven_seg(f"{name}_NOUN", c, F, ue + 0.011, ve + 0.000, "68", 0.012, mon=on_, moff=off_)
    for r_, val in enumerate(("+00450", "-00038", "+01202")):
        box(f"_{name}_ayrac{r_}", c, F.p(ue, ve - 0.008 - r_*0.012, 0.0052), (0.080, 0.0008, 0.0006), M["Ic_EL_Yesil"], R=F.R)
        seven_seg(f"{name}_R{r_+1}", c, F, ue - 0.034, ve - 0.014 - r_*0.012, val, 0.0095, mon=on_, moff=off_)
    MAN.append({"id": f"{name}_EL_Pencere", "tur": "dsky_ekran_rt", "pivot": list(F.p(ue, ve, 0.004)), "eksen": list(F.N), "kurgu": False, "not": "mevcut CockpitDSKYDisplay render target bu yuzeye baglanacak"})
    # alt: 19 tus (VERB/NOUN | + 7 8 9 CLR / - 4 5 6 PRO / 0 1 2 3 KEY REL | ENTR/RSET)
    lay = [(0.5, 0, "VERB"), (1.5, 0, "NOUN"),
           (0, 1, "+"), (0, 2, "7"), (0, 3, "8"), (0, 4, "9"), (0, 5, "CLR"),
           (1, 1, "-"), (1, 2, "4"), (1, 3, "5"), (1, 4, "6"), (1, 5, "PRO"),
           (2, 1, "0"), (2, 2, "1"), (2, 3, "2"), (2, 4, "3"), (2, 5, "KEY REL"),
           (0.5, 6, "ENTR"), (1.5, 6, "RSET")]
    box(f"{name}_Tus_Zemini", c, F.p(u, v - 0.050, 0.004), (W_ - 0.014, 0.080, 0.003), M["Ic_Yuz_Siyah"], R=F.R)
    keypad(f"{name}", c, F, u - W_/2 + 0.022, v - 0.022, lay, kw=0.0215, kh=0.019, gap=0.0045, size=0.0042)

# ============================================================ ON PANELLER
XTOP = {"P1_CDR_Ana": 1.21, "P2_LMP_Ana": 1.21, "P1_CDR_Alt": 1.03, "P2_LMP_Alt": 1.03, "P3_Orta_Kolon": 1.30, "P4_DSKY": 1.12, "P5_CDR_Alt_Dis": 1.02, "P6_LMP_Alt_Dis": 1.02}
def front_panels():
    c = col("K03_On_Paneller"); FR = {}
    for n, (y0, y1, z0, z1, tilt, depth, ic, tur) in K.PANELS.items():
        F = front_frame(y0, y1, z0, z1, tilt, XTOP[n]); FR[n] = F
        if n != "P4_DSKY": panel_plate(n, c, F, depth)
        label_strip(f"{n}_Baslik", c, F, F.w/2, F.h - 0.022, min(0.20, F.w*0.6), 0.011, n.split("_")[0] + " " + n.split("_")[1], 0.0065)
    # --- P1 komutan ana paneli
    F = FR["P1_CDR_Ana"]; cf = col("K05_FDAI_Gostergeler"); parts = []
    fdai("FDAI_1_CDR", cf, F, 0.40, F.h/2 - 0.012, size=0.21)
    round_meter("Capraz_Gosterge_CDR", cf, F, 0.155, F.h/2 + 0.04, r=0.036, needle_deg=0)
    round_meter("Menzil_Gosterge_CDR", cf, F, 0.155, F.h/2 - 0.065, r=0.030, needle_deg=-40)
    tape_meter("Serit_Irtifa_CDR", cf, F, 0.575, F.h/2 - 0.01, 0.032, 0.17)
    tape_meter("Serit_Irtifa_Hizi_CDR", cf, F, 0.625, F.h/2 - 0.01, 0.032, 0.17)
    lamp_matrix("Uyari_Matrisi_CDR", cf, F, 0.69 if False else 0.69, F.h - 0.05, 2, 4, 0.030, 0.012) if False else lamp_matrix("Uyari_Matrisi_CDR", cf, F, 0.692, F.h/2 + 0.02, 2, 5, 0.030, 0.013)
    push_light("Ana_Alarm_CDR", cf, F, 0.040, F.h - 0.045, 0.030)
    for i in range(4): toggle(f"P1_Salter_{i}", c, F, 0.040, 0.03 + i*0.042, parts=parts)
    for i in range(7): toggle(f"P1_Alt_Salter_{i}", c, F, 0.27 + i*0.032, 0.028, guard=(i in (0, 1)), parts=parts)
    for i in range(3): talkback(f"P1_Talkback_{i}", c, F, 0.27 + i*0.035, F.h - 0.03)
    knob("P1_Durum_Secici", c, F, 0.155, F.h - 0.03, 0.010)
    round_meter("P1_Itki_Gostergesi", cf, F, 0.08, F.h/2 + 0.035, r=0.024, needle_deg=45)
    join(parts, "P1_Salter_Somunlar", c)
    # --- P2 LMP ana paneli
    F = FR["P2_LMP_Ana"]; parts = []
    fdai("FDAI_2_LMP", cf, F, F.w - 0.40, F.h/2 - 0.012, size=0.21)
    for i, (uu, vv, nd) in enumerate(((0.06, F.h/2 + 0.05, 20), (0.06, F.h/2 - 0.05, -30), (0.145, F.h/2 + 0.05, 60), (0.145, F.h/2 - 0.05, 0))):
        round_meter(f"RCS_Gosterge_{i}", cf, F, uu, vv, r=0.028, needle_deg=nd)
    tape_meter("Serit_Yakit_LMP", cf, F, 0.21, F.h/2 - 0.01, 0.030, 0.16)
    tape_meter("Serit_Oksitleyici_LMP", cf, F, 0.255, F.h/2 - 0.01, 0.030, 0.16)
    lamp_matrix("Uyari_Matrisi_LMP", cf, F, F.w - 0.10 + 0.05 if False else F.w - 0.055, F.h/2 + 0.02, 2, 5, 0.030, 0.013)
    push_light("Ana_Alarm_LMP", cf, F, F.w - 0.040 - 0.02 if False else F.w - 0.10, F.h - 0.045, 0.030)
    for i in range(4): toggle(f"P2_Salter_{i}", c, F, 0.30, 0.03 + i*0.042, parts=parts)
    for i in range(7): toggle(f"P2_Alt_Salter_{i}", c, F, 0.36 + i*0.032, 0.028, guard=(i == 6), parts=parts)
    for i in range(3): talkback(f"P2_Talkback_{i}", c, F, 0.36 + i*0.035, F.h - 0.03)
    knob("P2_Radar_Secici", c, F, 0.03, 0.04, 0.010); knob("P2_Isitici_Secici", c, F, 0.08, 0.04, 0.010)
    join(parts, "P2_Salter_Somunlar", c)
    # --- alt paneller: CRT'ler (KURGU)
    for n, nm in (("P1_CDR_Alt", "CRT_Sol"), ("P2_LMP_Alt", "CRT_Sag")):
        F = FR[n]; crt(nm, col("K06_CRT"), F, F.w/2, F.h/2 - 0.01, 0.15, 0.12, 0.26)
    # --- P3 orta kolon: gorev zamanlayici, olay zamanlayici, ABORT dugmeleri, doner seciciler
    F = FR["P3_Orta_Kolon"]; parts = []
    drum_counter("Gorev_Zamanlayici", c, F, F.w/2, F.h - 0.05, "104235", 0.016)
    drum_counter("Olay_Zamanlayici", c, F, F.w/2, F.h - 0.095, "0912", 0.016)
    for i, (lab, mm) in enumerate((("ABORT", M["Ic_Lamba_Kirmizi"]), ("ABORT STAGE", M["Ic_Lamba_Kirmizi"]))):
        uu = 0.06 + i*0.12; vv = 0.11
        b = push_light(f"Abort_{i}", c, F, uu, vv, 0.034, mm, kind="abort_dugmesi")
        lathe(f"Abort_{i}_Koruma", c, [(0.026, 0), (0.030, 0), (0.030, 0.022), (0.026, 0.022)], M["Ic_Korumalik_Kirmizi"], T=F.T(uu, vv), seg=24)
        text(f"Abort_{i}_Yazi", c, lab, 0.0055, M["Ic_Yazi_Beyaz"], F.T(uu, vv - 0.030, 0.001))
    knob("Doner_Secici_Mod", c, F, 0.06, 0.045, 0.013); knob("Doner_Secici_Radar", c, F, 0.18, 0.045, 0.013)
    for i in range(4): toggle(f"P3_Salter_{i}", c, F, 0.04 + i*0.054, F.h - 0.14, parts=parts)
    for i in range(2): talkback(f"P3_Talkback_{i}", c, F, 0.08 + i*0.08, F.h - 0.175)
    join(parts, "P3_Salter_Somunlar", c)
    # --- P4 DSKY (kaide + DSKY)
    F = FR["P4_DSKY"]; cd = col("K04_DSKY")
    box("DSKY_Kaide", cd, F.p(F.w/2, F.h/2, -0.14), (F.w + 0.03, F.h + 0.02, 0.20), M["Ic_Panel_Gri"], R=F.R, bev=0.005)
    for s in (-1, 1): box(f"DSKY_Baglanti_Braketi_{s}", cd, F.p(F.w/2 + s*(F.w/2 + 0.018), F.h/2, -0.06), (0.008, 0.10, 0.12), M["Ic_Yapi_Alu"], R=F.R, bev=0.002)
    dsky("DSKY", cd, F, F.w/2, F.h/2)
    # --- P5 aydinlatma/zaman, P6 DEDA
    F = FR["P5_CDR_Alt_Dis"]; parts = []
    for i in range(4): knob(f"P5_Reosta_{i}", c, F, 0.035 + i*0.06, 0.12, 0.011)
    for i in range(6): toggle(f"P5_Salter_{i}", c, F, 0.03 + i*0.04, 0.045, parts=parts)
    join(parts, "P5_Salter_Somunlar", c)
    F = FR["P6_LMP_Alt_Dis"]; cd2 = col("K04_DSKY")
    box("DEDA_Govde", cd2, F.p(F.w/2, F.h/2, -0.04), (0.17, 0.17, 0.08), M["Ic_Koyu_Metal"], R=F.R, bev=0.004)
    box("DEDA_Ekran", cd2, F.p(F.w/2, F.h - 0.035, 0.004), (0.12, 0.022, 0.003), M["Ic_EL_Sonuk"], R=F.R)
    seven_seg("DEDA_Hane", cd2, F, F.w/2 - 0.05, F.h - 0.035, "+12345", 0.013, mon=M["Ic_EL_Yesil"], moff=M["Ic_EL_Sonuk"])
    lay = [(r, cc, lab) for r, row in enumerate((("+", "7", "8", "9"), ("-", "4", "5", "6"), ("0", "1", "2", "3"), ("CLR", "READ", "HOLD", "ENTR"))) for cc, lab in enumerate(row)]
    keypad("DEDA", cd2, F, F.w/2 - 0.036, F.h - 0.07, lay, kw=0.020, kh=0.016, gap=0.004, size=0.004)
    return FR

# ============================================================ YAN DUVARLAR
def side_frame(side, kind, x0, x1, z0=None, z1=None, inset=0.10):
    s = 1 if side == "+Y" else -1
    if kind == "duz":
        y = s*(K.RI*math.cos(math.radians(22.5)) - inset)
        U = Vector((1, 0, 0)) if s > 0 else Vector((-1, 0, 0))   # duvara bakan izleyicinin sagi; N kabine dogru
        V = Vector((0, 0, 1)); N = U.cross(V)
        assert N.y * s < 0
        O = Vector((x0 if s > 0 else x1, y, z0))
        return Frame(O, U, V, N, x1 - x0, z1 - z0)
    # ust capraz faset: (y=1.035, z=4.98) -> (y=0.43, z=5.585) (ic kabuk koseleri)
    pts = oct_pts(K.RI); (ya, za), (yb, zb) = (pts[0], pts[1]) if s > 0 else (pts[3], pts[2])
    ya, yb = abs(ya)*s, abs(yb)*s
    A_ = Vector((0, ya, za)); B_ = Vector((0, yb, zb)); V = (B_ - A_).normalized(); n_in = Vector((0, -s, -1)).normalized()
    U = Vector((-1, 0, 0)) if s > 0 else Vector((1, 0, 0))
    N = U.cross(V)
    if N.dot(n_in) < 0: U = -U; N = U.cross(V)
    L = (B_ - A_).length
    start = A_ + V*0.06 + N*0.07
    O = Vector((x1 if U.x < 0 else x0, start.y, start.z))
    return Frame(O, U, V, N, x1 - x0, L - 0.12)

def side_walls():
    c7, c8 = col("K07_Sol_Duvar_CDR"), col("K08_Sag_Duvar_LMP")
    # P11 (CDR ust faset): 4 x 16 kesici
    F = side_frame("+Y", "ust", 0.35, 1.15); panel_plate("P11_Sigorta", c7, F, 0.06)
    cb_panel("P11", c7, F, 4, 16, 0.10, F.h/2 + 0.085, du=0.0405, dv=0.05, row_names=["ANA BARA A", "ANA BARA B", "RCS / ISITICI", "IS. / ILETISIM"])
    label_strip("P11_Baslik", c7, F, F.w/2, F.h - 0.012, 0.22, 0.010, "PANEL 11  DEVRE KESICI", 0.006)
    # P8 + kesiciler (CDR yan duz duvar)
    F = side_frame("+Y", "duz", 0.30, 1.18, 4.18, 4.95); panel_plate("P8_Yan", c7, F, 0.08)
    cb_panel("P8", c7, F, 3, 14, 0.07, F.h - 0.05, du=0.04, dv=0.05, row_names=["ACIL DURUM", "PIROTEKNIK A", "PIROTEKNIK B"])
    parts = []
    for i in range(8):
        toggle(f"P8_Piroteknik_{i}", c7, F, 0.08 + i*0.075, 0.24, guard=True, parts=parts)
        label_strip(f"P8_Pir_Etiket_{i}", c7, F, 0.08 + i*0.075, 0.205, 0.05, 0.008)
    for i in range(3):   # ses paneli: basparmak tekerlekleri
        box(f"P8_Ses_Tekerlek_Govde_{i}", c7, F.p(0.12 + i*0.09, 0.08, 0.008), (0.05, 0.035, 0.016), M["Ic_Koyu_Metal"], R=F.R, bev=0.002)
        cyl(f"P8_Ses_Tekerlek_{i}", c7, F.p(0.12 + i*0.09 - 0.008, 0.08, 0.018), F.p(0.12 + i*0.09 + 0.008, 0.08, 0.018), 0.012, M["Ic_Bakelit_Siyah"], seg=20)
        MAN.append({"id": f"P8_Ses_Tekerlek_{i}", "tur": "basparmak_tekerlegi", "pivot": list(F.p(0.12 + i*0.09, 0.08, 0.018)), "eksen": list(F.U), "kurgu": False})
    for i in range(6): toggle(f"P8_Ses_Salter_{i}", c7, F, 0.42 + i*0.065, 0.08, parts=parts)
    for i in range(8):   # ses paneli orta bolum: talkback gostergeleri + ses seviye dugmeleri (TARIHI: LM panel 8 ses kontrolu)
        talkback(f"P8_Talkback_{i}", c7, F, 0.08 + i*0.075, 0.50, striped=(i % 3 == 0))
        knob(f"P8_Ses_Duzey_{i}", c7, F, 0.08 + i*0.075, 0.41, 0.013, m=M["Ic_Bakelit_Kahve"])
        label_strip(f"P8_Ses_Etiket_{i}", c7, F, 0.08 + i*0.075, 0.355, 0.05, 0.008)
    label_strip("P8_Ses_Baslik", c7, F, F.w/2, 0.565, 0.30, 0.009, "SES  -  CDR", 0.0055)
    join(parts, "P8_Somun_Koruma", c7)
    label_strip("P8_Baslik", c7, F, F.w/2, F.h - 0.012, 0.24, 0.010, "PANEL 8  PIROTEKNIK / SES", 0.006)
    # P16 (LMP ust faset)
    F = side_frame("-Y", "ust", 0.35, 1.15); panel_plate("P16_Sigorta", c8, F, 0.06)
    cb_panel("P16", c8, F, 4, 16, 0.10, F.h/2 + 0.085, du=0.0405, dv=0.05, row_names=["ANA BARA B", "ECS", "RADAR / AGS", "ISIK / KAMERA"])
    label_strip("P16_Baslik", c8, F, F.w/2, F.h - 0.012, 0.22, 0.010, "PANEL 16  DEVRE KESICI", 0.006)
    # P14 EPS (LMP yan duz duvar)
    F = side_frame("-Y", "duz", 0.30, 1.18, 4.18, 4.95); panel_plate("P14_EPS", c8, F, 0.08)
    cb_panel("P14", c8, F, 3, 10, 0.07, F.h - 0.05, du=0.042, dv=0.05, row_names=["BATARYA 1-2", "BATARYA 3-4", "INIS / KALKIS"])
    round_meter("P14_Voltmetre_1", c8, F, 0.62, F.h - 0.08, r=0.038, needle_deg=25)
    round_meter("P14_Ampermetre_2", c8, F, 0.76, F.h - 0.08, r=0.038, needle_deg=-10)
    parts = []
    for i in range(12): toggle(f"P14_Salter_{i}", c8, F, 0.07 + (i % 6)*0.075, 0.12 if i < 6 else 0.045, parts=parts)
    for i in range(6): talkback(f"P14_Talkback_{i}", c8, F, 0.07 + i*0.075, 0.175, striped=(i % 2 == 0))
    round_meter("P14_Voltmetre_3", c8, F, 0.62, 0.47, r=0.038, needle_deg=40)
    round_meter("P14_Ampermetre_4", c8, F, 0.76, 0.47, r=0.038, needle_deg=5)
    for i in range(6):   # bara secici doner anahtarlar + gosterge isiklari
        knob(f"P14_Secici_{i}", c8, F, 0.07 + i*0.075, 0.45, 0.014, m=M["Ic_Bakelit_Siyah"])
        label_strip(f"P14_Secici_Etiket_{i}", c8, F, 0.07 + i*0.075, 0.405, 0.05, 0.008)
        talkback(f"P14_Bara_Gosterge_{i}", c8, F, 0.07 + i*0.075, 0.53, striped=(i % 2 == 1))
    label_strip("P14_Orta_Baslik", c8, F, 0.26, 0.585, 0.30, 0.009, "BARA SECIMI", 0.0055)
    join(parts, "P14_Salter_Somunlar", c8)
    label_strip("P14_Baslik", c8, F, F.w/2, F.h - 0.012, 0.22, 0.010, "PANEL 14  ELEKTRIK GUC", 0.006)
    # bos duvar bolgeleri: kapitone beta kumas yalitim (her iki yan, panel arkasi bolge x 0.16..0.29)
    for s in (1, -1):
        y = s*(K.RI*math.cos(math.radians(22.5)) - 0.012)
        P = [(0.16, y, 4.16), (0.29, y, 4.16), (0.29, y, 4.96), (0.16, y, 4.96)] if s < 0 else [(0.29, y, 4.16), (0.16, y, 4.16), (0.16, y, 4.96), (0.29, y, 4.96)]
        quilt(f"Yalitim_Yan_{'Sol' if s > 0 else 'Sag'}", c7 if s > 0 else c8, P, M["Ic_Kumas_Beta"])

# ============================================================ AYAKTA DUZEN: kumanda kollari, kol dayanaklari, kemer, ayak pedleri, tutamaklar
def standing():
    c = col("K10_Ayakta_Duzen"); zf = K.Z_FLOOR
    for n, ((x, y, z), ic, t) in K.OTHER.items():
        if n.startswith("ACA"):
            box(f"{n}_Braket", c, (x + 0.06, y, z - 0.03), (0.16, 0.06, 0.03), M["Ic_Yapi_Alu"], bev=0.004)
            lathe(f"{n}_Korukk", c, [(0.035, 0), (0.038, 0.006), (0.030, 0.012), (0.036, 0.018), (0.028, 0.024), (0.032, 0.030), (0.020, 0.036)], M["Ic_Kaucuk"], T=Matrix.Translation((x, y, z - 0.015)))
            g = box(f"{n}_Tutamak", c, (x - 0.005, y, z + 0.075), (0.038, 0.034, 0.10), M["Ic_Bakelit_Siyah"], R=Matrix.Rotation(math.radians(-12), 3, 'Y'), bev=0.012)
            box(f"{n}_Tetik", c, (x - 0.028, y, z + 0.09), (0.008, 0.012, 0.022), M["Ic_Krom"], bev=0.002)
            box(f"{n}_Ust_Dugme", c, (x - 0.002, y, z + 0.128), (0.014, 0.014, 0.008), M["Ic_Lamba_Kirmizi"], bev=0.002)
            MAN.append({"id": g.name, "tur": "aca_kumanda", "pivot": [x, y, z + 0.01], "eksen": [0, 0, 1], "kurgu": False})
        if n.startswith("TTCA"):
            box(f"{n}_Braket", c, (x + 0.06, y, z - 0.03), (0.16, 0.06, 0.03), M["Ic_Yapi_Alu"], bev=0.004)
            lathe(f"{n}_Korukk", c, [(0.030, 0), (0.033, 0.006), (0.026, 0.012), (0.031, 0.018), (0.018, 0.026)], M["Ic_Kaucuk"], T=Matrix.Translation((x, y, z - 0.015)))
            cyl(f"{n}_Mil", c, (x, y, z), (x - 0.03, y, z + 0.08), 0.008, M["Ic_Krom"], seg=10)
            g = cyl(f"{n}_T_Kol", c, (x - 0.03, y - 0.05, z + 0.085), (x - 0.03, y + 0.05, z + 0.085), 0.013, M["Ic_Bakelit_Siyah"], seg=14)
            MAN.append({"id": g.name, "tur": "ttca_kumanda", "pivot": [x, y, z], "eksen": [0, 1, 0], "kurgu": False})
    for s, nm in ((1, "CDR"), (-1, "LMP")):
        yc = s*0.40
        for dy in (-0.27, 0.27):   # kol dayanaklari (katlanir) + mentese
            box(f"Kol_Dayanagi_{nm}_{dy}", c, (0.86, yc + dy, 4.27), (0.24, 0.07, 0.022), M["Ic_Panel_Gri"], bev=0.006)
            cyl(f"Kol_Dayanagi_Mentese_{nm}_{dy}", c, (0.98, yc + dy - 0.035, 4.255), (0.98, yc + dy + 0.035, 4.255), 0.012, M["Ic_Yapi_Alu"], seg=10)
            box(f"Kol_Dayanagi_Destek_{nm}_{dy}", c, (1.02, yc + dy, 4.18), (0.03, 0.03, 0.16), M["Ic_Yapi_Alu"])
        for dy in (-0.12, 0.12):   # cirt-cirt ayak pedleri (zemin)
            box(f"Ayak_Pedi_{nm}_{dy}", c, (0.72, yc + dy, zf + 0.004), (0.32, 0.12, 0.008), M["Ic_Kumas_Beta"], bev=0.003)
        # kemer: duvar makaralari + kablolar (bel kancasina) - LM'de oturak yoktu
        reel_y = s*0.95
        for dz in (0.0,):
            cyl(f"Kemer_Makarasi_{nm}", c, (0.70, reel_y, 4.98), (0.70, reel_y - s*0.06, 4.98), 0.035, M["Ic_Koyu_Metal"], seg=16)
            tube(f"Kemer_Kablosu_{nm}", c, [Vector((0.70, reel_y - s*0.05, 4.98)), Vector((0.70, (reel_y + yc)/2, 4.55)), Vector((0.72, yc + s*0.16, 4.62))], 0.004, M["Ic_Kablo_Beyaz"])
            box(f"Kemer_Kancasi_{nm}", c, (0.72, yc + s*0.16, 4.62), (0.02, 0.03, 0.04), M["Ic_Krom"], bev=0.003)
        # zemin baglanti kablosu (ayak kemeri)
        tube(f"Zemin_Kemer_Kablosu_{nm}", c, [Vector((0.60, yc, zf + 0.01)), Vector((0.66, yc + s*0.05, zf + 0.25)), Vector((0.72, yc + s*0.12, 4.55))], 0.004, M["Ic_Kablo_Beyaz"])
        box(f"Zemin_Halkasi_{nm}", c, (0.60, yc, zf + 0.01), (0.04, 0.04, 0.02), M["Ic_Krom"], bev=0.004)
    for s in (1, -1):   # tavan tutamaklari
        tube(f"Tavan_Tutamagi_{s}", c, [Vector((0.40, s*0.30, K.Z_CEIL - 0.005)), Vector((0.40, s*0.30, K.Z_CEIL - 0.06)), Vector((0.62, s*0.30, K.Z_CEIL - 0.06)), Vector((0.62, s*0.30, K.Z_CEIL - 0.005))], 0.011, M["Ic_Yapi_Alu"])

# ============================================================ TAVAN: AOT, kenetlenme penceresi, tunel kapagi, isiklar
def overhead():
    c = col("K09_Tavan"); zc = K.Z_CEIL
    x, y, z = K.OTHER["AOT"][0]
    cyl("AOT_Govde", c, (x, y, zc), (x - 0.05, y, zc - 0.20), 0.07, M["Ic_Panel_Gri"], seg=24)
    cyl("AOT_Goz_Tupu", c, (x - 0.05, y, zc - 0.20), (x - 0.18, y, zc - 0.25), 0.028, M["Ic_Koyu_Metal"], seg=16)
    lathe("AOT_Goz_Lastigi", c, [(0.024, 0), (0.034, 0.0), (0.036, 0.03), (0.030, 0.03)], M["Ic_Kaucuk"], T=Matrix.Translation((x - 0.18, y, zc - 0.25)) @ align_z((-0.93, 0, -0.36)).to_4x4())
    for i, (dx, nm) in enumerate(((0.06, "Retikul"), (-0.02, "Detent"))):
        knob(f"AOT_Dugme_{nm}", c, Frame((x + dx, y + 0.075, zc - 0.10), (1, 0, 0), (0, 0, 1), (0, 1, 0), 0, 0), 0, 0, 0.012)
    for s in (1, -1):
        tube(f"AOT_Koruma_{s}", c, [Vector((x + 0.08, s*0.10, zc - 0.005)), Vector((x + 0.02, s*0.10, zc - 0.26)), Vector((x - 0.16, s*0.10, zc - 0.30)), Vector((x - 0.22, s*0.10, zc - 0.005))], 0.008, M["Ic_Yapi_Alu"])
    # ust kenetlenme penceresi (dis gövde: x 0.30, y 0.45) - kisa kuyu + cerceve + cam
    x, y, z = K.OTHER["Kenetlenme_Penceresi"][0]
    F_ = [Vector((x - 0.125, y - 0.085, 5.70)), Vector((x + 0.125, y - 0.085, 5.70)), Vector((x + 0.125, y + 0.085, 5.70)), Vector((x - 0.125, y + 0.085, 5.70))]
    B_ = [Vector((p.x, p.y, zc - 0.01)) for p in F_]
    well("Ust_Pencere_Kuyusu", c, F_, B_, M["Ic_Panel_Gri"])
    box("Ust_Pencere_Ic_Cerceve", c, (x, y, zc - 0.02), (0.30, 0.22, 0.02), M["Ic_Yapi_Alu"], bev=0.004)
    poly_face("Ust_Pencere_Ic_Cam", c, [p + Vector((0, 0, -0.06)) for p in F_], M["Ic_Cam"])
    box("COAS_Montaji", c, (x + 0.18, y, zc - 0.04), (0.06, 0.05, 0.06), M["Ic_Koyu_Metal"], bev=0.004)
    # tunel kapagi (orta bolum tavani)
    tx, ty, tz = K.OTHER["Tunel_Kapagi"][0]
    lathe("Tunel_Kapagi", c, [(0, 5.585), (0.38, 5.585), (0.40, 5.575), (0.40, 5.56), (0.0, 5.56)], M["Ic_Panel_Gri"], T=Matrix.Translation((tx, ty, 0)), seg=40)
    lathe("Tunel_Kapagi_Contasi", c, [(0.40, 5.59), (0.42, 5.59), (0.42, 5.575), (0.40, 5.575)], M["Ic_Kaucuk"], T=Matrix.Translation((tx, ty, 0)), seg=40)
    hk = box("Tunel_Kapagi_Kolu", c, (tx, ty + 0.10, 5.53), (0.22, 0.035, 0.03), M["Ic_Koyu_Metal"], bev=0.006)
    MAN.append({"id": hk.name, "tur": "kapak_kolu", "pivot": [tx, ty, 5.55], "eksen": [0, 0, 1], "kurgu": False})
    for k in range(6):
        a = 2*math.pi*k/6
        box(f"Tunel_Mandal_{k}", c, (tx + math.cos(a)*0.35, ty + math.sin(a)*0.35, 5.545), (0.05, 0.03, 0.025), M["Ic_Yapi_Alu"], R=Matrix.Rotation(a, 3, 'Z'))
    # tavan isik armaturleri (flood)
    for s in (1, -1):
        box(f"Isik_Armaturu_{s}", c, (0.55, s*0.25, zc - 0.03), (0.16, 0.08, 0.05), M["Ic_Koyu_Metal"], bev=0.006)
        box(f"Isik_Lensi_{s}", c, (0.55, s*0.25, zc - 0.056), (0.14, 0.06, 0.004), M["Ic_Lamba_Beyaz"])
        MAN.append({"id": f"Isik_Lensi_{s}", "tur": "tavan_isigi", "pivot": [0.55, s*0.25, zc - 0.06], "eksen": [0, 0, -1], "kurgu": False})

# ============================================================ ORTA BOLUM: motor kapagi, ECS, istif
def midsection():
    c = col("K11_Orta_Bolum"); zf = K.Z_FLOOR
    x, y, z = K.OTHER["Motor_Kapagi"][0]
    lathe("Motor_Kapagi_Govde", c, [(0.0, zf + 0.46), (0.40, zf + 0.46), (0.44, zf + 0.43), (0.52, zf + 0.06), (0.55, zf), (0.0, zf)], M["Ic_Kumas_Beta"], T=Matrix.Translation((x, y, 0)), seg=40)
    for k in range(4):
        a = 2*math.pi*k/4 + 0.4
        tube(f"Motor_Kapagi_Kayis_{k}", c, [Vector((x + math.cos(a)*0.56, y + math.sin(a)*0.56, zf + 0.005)), Vector((x + math.cos(a)*0.49, y + math.sin(a)*0.49, zf + 0.25)), Vector((x + math.cos(a)*0.38, y + math.sin(a)*0.38, zf + 0.465))], 0.006, M["Ic_Kablo_Siyah"])
    # ECS arka duvar (x=-0.79)
    xe = -0.785
    F = Frame((xe, 0.85, 4.05), (0, -1, 0), (0, 0, 1), (1, 0, 0), 1.70, 1.20)
    panel_plate("ECS_Paneli", c, F, 0.05)
    label_strip("ECS_Baslik", c, F, F.w/2, F.h - 0.015, 0.26, 0.012, "ECS  YASAM DESTEGI", 0.007)
    for i in range(2):   # LiOH kanisterleri
        cyl(f"LiOH_Kanister_{i}", c, F.p(0.25 + i*0.25, 0.85, 0.12), F.p(0.25 + i*0.25, 0.45, 0.12), 0.09, M["Ic_Yapi_Alu"], seg=24)
        lathe(f"LiOH_Kapak_{i}", c, [(0.0, 0), (0.095, 0), (0.095, 0.02), (0.0, 0.02)], M["Ic_Koyu_Metal"], T=Matrix.Translation(F.p(0.25 + i*0.25, 0.86, 0.12)) @ align_z((0, 0, 1)).to_4x4(), seg=24)
        k_ = knob(f"LiOH_Kilit_{i}", c, F, 0.25 + i*0.25, 0.30, 0.02, m=M["Ic_Bakelit_Siyah"])
    box("Su_Ayirici", c, F.p(0.80, 0.60, 0.10), (0.20, 0.28, 0.20), M["Ic_Panel_Gri"], R=F.R, bev=0.01)
    for i, (uu, vv) in enumerate(((1.05, 0.95), (1.20, 0.95), (1.35, 0.95), (1.50, 0.95))): round_meter(f"ECS_Gosterge_{i}", c, F, uu, vv, r=0.036, needle_deg=random.uniform(-60, 60))
    for i, (uu, vv) in enumerate(((1.05, 0.62), (1.25, 0.62), (1.45, 0.62), (1.05, 0.38), (1.25, 0.38), (1.45, 0.38))):
        knob(f"ECS_Valf_{i}", c, F, uu, vv, 0.03, m=M["Ic_Bakelit_Kahve"])
    parts = []
    for i in range(8): toggle(f"ECS_Salter_{i}", c, F, 1.02 + i*0.07, 0.17, parts=parts)
    join(parts, "ECS_Salter_Somunlar", c)
    # korugeli giysi hortumlari (ECS -> her astronot istasyonu)
    for s, nm in ((1, "CDR"), (-1, "LMP")):
        pts = [F.p(0.80 + s*0.0, 0.75, 0.12), Vector((-0.55, s*0.55, 4.70)), Vector((0.10, s*0.85, 4.40)), Vector((0.55, s*0.62, 4.20))]
        tube(f"Giysi_Hortumu_{nm}", c, pts, 0.028, M["Ic_Kaucuk"], res=12)
        ribs = []
        for k in range(1, 40):   # korugelik halkalari
            t = k/40; p = bezier_pt(pts, t); d = (bezier_pt(pts, min(1, t + 0.01)) - p).normalized()
            ribs.append(lathe(f"_rib_{nm}_{k}", c, [(0.027, -0.004), (0.033, 0), (0.027, 0.004)], M["Ic_Kaucuk"], T=Matrix.Translation(p) @ align_z(d).to_4x4(), seg=12))
        join(ribs, f"Giysi_Hortumu_Halkalar_{nm}", c)
        box(f"Hortum_Konnektoru_{nm}", c, pts[-1], (0.08, 0.08, 0.07), M["Ic_Krom"], bev=0.01)
    # istif dolaplari (orta bolum yan duvarlari) - mandalli kapaklar
    for s in (1, -1):
        y = s*1.06
        box(f"Istif_Dolabi_{s}", c, (-0.40, y, 4.55), (0.70, 0.08, 0.80), M["Ic_Panel_Gri"], bev=0.008)
        for k in range(2):
            box(f"Istif_Mandal_{s}_{k}", c, (-0.40 + (k - 0.5)*0.4, y - s*0.045, 4.88), (0.06, 0.012, 0.03), M["Ic_Krom"], bev=0.003)
            MAN.append({"id": f"Istif_Mandal_{s}_{k}", "tur": "mandal", "pivot": [-0.40 + (k - 0.5)*0.4, y - s*0.045, 4.88], "eksen": [1, 0, 0], "kurgu": False})
        quilt(f"Yalitim_Orta_{s}", c, [(-0.78, s*1.095, 3.70), (-0.05, s*1.095, 3.70), (-0.05, s*1.095, 4.10), (-0.78, s*1.095, 4.10)] if s < 0 else [(-0.05, s*1.095, 3.70), (-0.78, s*1.095, 3.70), (-0.78, s*1.095, 4.10), (-0.05, s*1.095, 4.10)], M["Ic_Kumas_Beta"])

def bezier_pt(pts, t):
    # yaklasik: Catmull-Rom tarzi parcali dogrusal + yumusatma
    n = len(pts) - 1; f = t*n; i = min(int(f), n - 1); u = f - i
    a, b = Vector(pts[i]), Vector(pts[i+1])
    pa = Vector(pts[i-1]) if i > 0 else a; pb = Vector(pts[i+2]) if i + 2 <= n else b
    return 0.5*((2*a) + (-pa + b)*u + (2*pa - 5*a + 4*b - pb)*u*u + (-pa + 3*a - 3*b + pb)*u*u*u)

# ============================================================ KABLOLAMA (demetler, kanallar, konnektorler)
def wiring(FR):
    c = col("K12_Kablolama"); parts = []
    for s in (1, -1):   # yan duvar boyunca kablo kanali + demet
        y = s*(K.RI*math.cos(math.radians(22.5)) - 0.03)
        box(f"Kablo_Kanali_{s}", c, (0.70, y, 4.15), (1.0, 0.04, 0.03), M["Ic_Yapi_Alu"])
        for k, col_ in enumerate((M["Ic_Kablo_Beyaz"], M["Ic_Kablo_Beyaz"], M["Ic_Kablo_Siyah"])):
            tube(f"Demet_Yan_{s}_{k}", c, [Vector((0.18, y - s*0.012, 4.16 + k*0.012)), Vector((0.70, y - s*0.014, 4.17 + k*0.012)), Vector((1.18, y - s*0.01, 4.16 + k*0.012))], 0.006, col_)
        for x in np.linspace(0.25, 1.15, 7) if False else [0.25 + i*0.15 for i in range(7)]:
            parts.append(cyl(f"_kel_{s}_{x:.2f}", c, (x - 0.01, y - s*0.01, 4.175), (x + 0.01, y - s*0.01, 4.175), 0.025, M["Ic_Koyu_Metal"], seg=10))
        # ust faset kenari demet (tavan kosesi)
        tube(f"Demet_Tavan_{s}", c, [Vector((0.18, s*0.98, 5.05)), Vector((0.70, s*0.96, 5.07)), Vector((1.15, s*0.95, 5.05))], 0.009, M["Ic_Kablo_Beyaz"])
    # panel arkalarindan duvara inen demetler + yuvarlak konnektorler (cannon)
    for n, F in FR.items():
        p0 = F.p(F.w*0.5, 0.0, -0.05); p1 = p0 + Vector((0.10, 0, -0.15))
        tube(f"Demet_{n}", c, [p0, (p0 + p1)/2 + Vector((0.03, 0, 0)), p1], 0.010, M["Ic_Kablo_Beyaz"])
        for k in range(2):
            q = F.p(0.03 + k*0.05, 0.02, -0.004)
            lathe(f"Konnektor_{n}_{k}", c, [(0, 0), (0.014, 0), (0.014, 0.010), (0.016, 0.012), (0.016, 0.022), (0.011, 0.024), (0, 0.024)], M["Ic_Krom"], T=Matrix.Translation(q) @ align_z(-F.N).to_4x4(), seg=12)
    join(parts, "Kablo_Kelepceleri", c)

# ============================================================ SIGMA TESTI (ic parcalar dis kabugun icinde mi?)
def inside_hull(p, margin=0.0):
    x, y, z = p.x, p.y, p.z
    # kabin sekizgen prizma (x 0.15..1.25) + pah (1.25..1.45, yaricap 1.17 -> 0.936)
    def oct_ok(R):
        yy, zz = abs(y), abs(z - K.CAB_C[2])
        return yy <= R*math.cos(math.radians(22.5)) and zz <= R*math.cos(math.radians(22.5)) and (yy + zz) <= R*(math.cos(math.radians(22.5)) + math.sin(math.radians(22.5)))
    if 0.15 - 1e-3 <= x <= 1.25 and oct_ok(K.CAB_R - margin): return True
    if 1.25 <= x <= 1.45 - margin:
        R = K.CAB_R - (x - 1.25)/0.20*(K.CAB_R*0.2)
        if oct_ok(R - margin): return True
    if -0.90 <= x <= 0.20 and abs(y) <= 1.15 - margin and 3.376 <= z <= 5.65 - margin: return True
    return False

def fit_test():
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); bad = {}; n = 0
    allow = ("Pencere_Kuyusu", "Pencere_Ic_Cam", "Pencere_Ic_Cerceve", "Pencere_Civatalar", "Ust_Pencere_Ic_Cerceve", "Kapak_Kuyusu", "Kesici_", "Ust_Pencere_Kuyusu", "Pencere_Conta", "On_Kapak_Ic_Panel", "Ust_Pencere_Ic_Cam", "Tunel_Kapagi")
    for c in COLS.values():
        for o in c.all_objects:
            if o.type not in ('MESH', 'CURVE', 'FONT') or o.name.startswith(allow): continue
            me = o.evaluated_get(dg).to_mesh()
            if me is None: continue
            mw = o.evaluated_get(dg).matrix_world
            out = sum(1 for v in me.vertices if not inside_hull(mw @ v.co, 0.0))
            n += len(me.vertices)
            if out: bad[o.name] = out
            o.evaluated_get(dg).to_mesh_clear()
    return {"kontrol_edilen_kose": n, "disari_tasan_nesne": len(bad), "ornekler": dict(list(sorted(bad.items(), key=lambda kv: -kv[1]))[:25])}

# ============================================================ KAMERALAR + RENDER
CAMS = [
 ("K01_Giris", (-0.65, 0.0, 4.95), (1.2, 0.0, 4.65), 16),
 ("K02_On_Panel", (0.45, 0.0, 4.95), (1.25, 0.0, 4.55), 15),
 ("K03_Sol_Kesici", (0.72, -0.15, 4.78), (0.74, 1.10, 4.88), 16),
 ("K04_Sag_Kesici", (0.72, 0.15, 4.78), (0.74, -1.10, 4.88), 16),
 ("K05_DSKY", (0.86, 0.0, 4.80), (1.06, 0.0, 4.57), 35),
 ("K06_FDAI", (0.85, 0.40, 4.80), (1.15, 0.40, 4.56), 32),
 ("K07_CRT", (0.70, 0.62, 4.50), (1.00, 0.61, 4.27), 32),
 ("K08_Pencere", (0.95, 0.40, 5.12), (1.45, 0.42, 4.90), 20),
 ("K09_Ilk_Sahis_CDR", K.EYE_CDR, (K.EYE_CDR[0] + 1.0, K.EYE_CDR[1] - 0.05, K.EYE_CDR[2] - 0.25), 18),
 ("K10_Kesit_Uc_Ceyrek", (2.6, -3.2, 6.4), (0.55, 0.0, 4.55), 32),
]
def cameras():
    c = col("K14_Kameralar"); out = []
    for n, p, t, lens in CAMS:
        cd = bpy.data.cameras.new(n); cd.lens = lens; cd.clip_start = 0.02; cd.clip_end = 300
        o = bpy.data.objects.new("Kamera_" + n, cd); c.objects.link(o); o.location = p
        o.rotation_euler = (Vector(t) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); out.append(o)
    return out

def interior_lights():
    c = col("K14_Kameralar"); L = []
    for s in (1, -1):
        ld = bpy.data.lights.new(f"Kabin_Isigi_{s}", 'AREA'); ld.energy = 12; ld.size = 0.25; ld.color = (1.0, 0.92, 0.80)
        o = bpy.data.objects.new(f"Kabin_Isigi_{s}", ld); c.objects.link(o); o.location = (0.55, s*0.25, K.Z_CEIL - 0.07); L.append(o)
    ld = bpy.data.lights.new("Panel_Dolgu", 'AREA'); ld.energy = 9; ld.size = 0.8; ld.color = (0.85, 0.9, 1.0)
    o = bpy.data.objects.new("Panel_Dolgu", ld); c.objects.link(o); o.location = (0.40, 0, 5.15); o.rotation_euler = (Vector((1.2, 0, 4.5)) - o.location).to_track_quat('-Z', 'Y').to_euler(); L.append(o)
    for s in (1, -1):
        ld = bpy.data.lights.new(f"Yan_Dolgu_{s}", 'AREA'); ld.energy = 14; ld.size = 0.6
        o = bpy.data.objects.new(f"Yan_Dolgu_{s}", ld); c.objects.link(o); o.location = (0.55, -s*0.30, 4.80)
        o.rotation_euler = (Vector((0.75, s*1.0, 4.85)) - o.location).to_track_quat('-Z', 'Y').to_euler(); L.append(o)
    return L

def render(out, cams, only=None, spp=48, w=1280, h=720):
    sc = bpy.context.scene; r = sc.render; r.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = spp; sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 4; sc.cycles.transmission_bounces = 2; sc.cycles.glossy_bounces = 2; sc.cycles.diffuse_bounces = 2; sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False
    sc.render.use_persistent_data = True; sc.cycles.use_adaptive_sampling = True
    try: sc.cycles.denoiser = 'OPENIMAGEDENOISE'
    except Exception: pass
    r.resolution_x, r.resolution_y = w, h
    sc.view_settings.exposure = -0.8
    for gm in (bpy.data.materials.get('Pencere_Cami_Kaplamali'), bpy.data.materials.get('Ic_Cam')):
        if gm:
            b_ = gm.node_tree.nodes['Principled BSDF']; b_.inputs['Transmission Weight'].default_value = 1.0; b_.inputs['Roughness'].default_value = 0.0; b_.inputs['Base Color'].default_value = (1, 1, 1, 1)
    try: sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
    except Exception: pass
    for o in bpy.data.objects:   # sahne: ay ortami, studyo kapali
        if o.name in ("Studyo_Zemin", "Studyo_Anahtar", "Studyo_Dolgu", "Studyo_Arka"): o.hide_render = True
    if sc.world is None: sc.world = bpy.data.worlds.new("W")
    try: sc.world.use_nodes = True
    except Exception: pass
    bg = sc.world.node_tree.nodes.get("Background")
    if bg: bg.inputs["Color"].default_value = (0, 0, 0, 1); bg.inputs["Strength"].default_value = 0
    ext = [o for o in bpy.data.objects if o.users_collection and o.users_collection[0].name in
           ("01_Main_Structure", "02_Ascent_Stage", "03_Descent_Stage", "04_Exterior_Panels", "05_Landing_Gear", "06_Footpads", "07_Mechanical_Assemblies", "08_Thermal_Protection", "09_External_Equipment", "10_Cables_And_Connectors")]
    res = []
    for cam in cams:
        n = cam.name.replace("Kamera_", "")
        if only and only not in n: continue
        cut = n.startswith("K10")
        for o in ext:   # kesit gorunumu: dis kabugu ve -Y yan ic kabugu gizle
            o.hide_render = cut and (o.users_collection[0].name in ("02_Ascent_Stage", "04_Exterior_Panels", "08_Thermal_Protection", "09_External_Equipment", "10_Cables_And_Connectors") and o.location.z > -1 and (o.matrix_world.translation.z > 3.3 or True))
        for o in bpy.data.objects:
            if o.name.startswith(("Kabin_Ic_Kabuk", "Orta_Bolum_Ic_0", "Orta_Bolum_Ic_2", "Yapisal_Cerceveler", "Kalkis_Tank_Cikintisi_Sag", "Orta_Bolum", "Kabin_Basinc_Govdesi")) and o.users_collection and o.users_collection[0].name in ("K01_Yapi_Kabuk", "02_Ascent_Stage"):
                o.hide_render = cut
        for o in bpy.data.objects:   # ic kameralar: kabini saran dis kalkis kati kabugu kameraya gorunmez (golge birakir)
            if o.users_collection and o.users_collection[0].name == "02_Ascent_Stage":
                o.visible_camera = cut
        sc.camera = cam; r.filepath = os.path.join(out, f"A9_Kokpit_{n}.png")
        bpy.ops.render.render(write_still=True); res.append(r.filepath); print("RENDER", r.filepath, flush=True)
    for o in bpy.data.objects:
        if o.users_collection and o.users_collection[0].name not in ("12_Materials", "K00_Kesiciler") and not o.name.startswith(("Footpad_", "Studyo")): pass
    return res

def tri_count():
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); t = 0; per = {}
    for cn, c in COLS.items():
        n = 0
        for o in c.all_objects:
            if o.type not in ('MESH', 'CURVE', 'FONT') or o.hide_render: continue
            me = o.evaluated_get(dg).to_mesh()
            if me is None: continue
            me.calc_loop_triangles(); n += len(me.loop_triangles); o.evaluated_get(dg).to_mesh_clear()
        per[cn] = n; t += n
    return t, per

# ============================================================ CALISTIR
def run(blend_in, out, render_=False, only=None, spp=48):
    os.makedirs(out, exist_ok=True)
    bpy.ops.wm.open_mainfile(filepath=blend_in)
    root = bpy.data.collections.get("11_Cockpit_Architecture")
    for o in list(root.all_objects):   # eski goz referansi vb. temizle (yalnizca bu koleksiyon)
        if o.name.startswith("Kokpit_Goz"): continue
    MAN.clear(); COLS.clear(); M.clear()
    materials()
    shell(); frames()
    FR = front_panels(); side_walls(); standing(); overhead(); midsection(); wiring(FR)
    for o in bpy.data.objects:   # dis gövde ic gozu referansini yeni goze tasi
        if o.name == "Kokpit_Goz_Noktasi_Ref": o.location = K.EYE_CDR
    fit = fit_test(); tris, per = tri_count()
    cams = cameras(); lights = interior_lights()
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, "Aether9_Kokpit_v3.blend"), compress=True)
    rep = {"ucgen_toplam": tris, "koleksiyon_ucgen": per, "sigma_testi": fit, "etkilesim_sayisi": len(MAN),
           "etkilesim_turleri": {t: sum(1 for m in MAN if m["tur"] == t) for t in sorted(set(m["tur"] for m in MAN))},
           "goz_CDR_m": K.EYE_CDR, "zemin_z": K.Z_FLOOR, "tavan_z": round(K.Z_CEIL, 3)}
    json.dump(MAN, open(os.path.join(out, "kokpit_etkilesim_manifestosu.json"), "w"), indent=1, ensure_ascii=False, default=list)
    json.dump(rep, open(os.path.join(out, "kokpit_rapor.json"), "w"), indent=1, ensure_ascii=False, default=list)
    print("KOKPIT_RAPOR", json.dumps(rep, ensure_ascii=False, default=list)[:3000], flush=True)
    if render_: render(out, cams, only, spp)
    return rep
