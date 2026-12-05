# Aether9 dis govde - Apollo LM (1969) tabanli, asamali bpy uretici.
# Kullanim: blender -b --factory-startup --python build_exterior.py -- <faz 1..6> <cikis_klasoru> [render]
# Birim: metre. Blender +X = LM +Z (ileri, merdivenli bacak), +Z yukari, zemin z=0 (bacaklar acik, strok yok).
# BELGELI olculer kaynakli; TAHMIN olanlar ad/ozellikte "TAHMIN" ile isaretli (bkz. OLCULER).
import bpy, bmesh, math, sys, os, json, random
from mathutils import Vector, Matrix, noise

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
FAZ = int(argv[0]) if argv else 6
OUT = argv[1] if len(argv) > 1 else "/tmp/a9ext"
RENDER = len(argv) > 2 and argv[2] == "render"
os.makedirs(OUT, exist_ok=True)
random.seed(1969)

IN = 0.0254; FT = 0.3048
OLCULER = {
  # --- BELGELI ---
  "toplam_yukseklik": (7.00, "BELGELI", "22 ft 11 in-23 ft 1 in (Wikipedia/ALSJ)"),
  "ped_ped_capraz_dis": (9.40, "BELGELI", "31 ft (Wikipedia)"),
  "inis_kati_en_genis": (14.083*FT, "BELGELI", "SP-4029"),
  "inis_kati_yukseklik_takimla": (10.583*FT, "BELGELI", "SP-4029"),
  "kalkis_kati_yukseklik": (12.333*FT, "BELGELI", "SP-4029"),
  "ped_merkez_yaricap": (167.57*IN, "BELGELI", "TN D-6850 s.6"),
  "ped_cap": (3.083*FT, "BELGELI", "SP-4029 (TN D-6850: ~3 ft)"),
  "ana_dikme_strok": (32*IN, "BELGELI", "TN D-6850 s.19"),
  "ikincil_strok_bas": (12*IN, "BELGELI", "TN D-6850 sek.9"),
  "ikincil_strok_cek": (16*IN, "BELGELI", "TN D-6850 sek.9"),
  "motor_etegi_zemin": (19*IN, "BELGELI", "TN D-6850 s.20"),
  "prob_boy": (5.667*FT, "BELGELI", "SP-4029 (TN: 5.6 ft); +Z bacakta yok"),
  # --- TAHMIN ---
  "inis_govde_alt_z": (1.55, "TAHMIN", "fotograf oranlari"),
  "inis_duz_kenar_yari": (2.00, "TAHMIN", "sekizgen; kose yaricapi 4.29/2'ye oturtuldu"),
  "kabin_cap": (2.34, "TAHMIN", "~92 in, belge dogrulanmadi"),
  "nozul_cikis_cap": (1.52, "TAHMIN", "fotograf orani"),
  "dikme_cap_dis": (0.17, "TAHMIN", ""),
  "dikme_cap_ic": (0.11, "TAHMIN", ""),
  "ped_kalinlik": (0.30, "TAHMIN", "mafsal dahil"),
  "outrigger_baglanti": ((2.30, 2.95), "TAHMIN", "r,z"),
  "ikincil_baglanti_t": (0.56, "TAHMIN", "ana dikme ustunden oran"),
}
V = lambda k: OLCULER[k][0]
Z_TOP = V("inis_kati_yukseklik_takimla")            # 3.226
Z_BOT = V("inis_govde_alt_z")
R_PAD = V("ped_merkez_yaricap")                      # 4.256
A = V("inis_duz_kenar_yari")
RV = V("inis_kati_en_genis") / 2                     # 2.146 kose yaricapi
C = math.sqrt(RV*RV - A*A)                           # pah ucu

# ---------------------------------------------------------------- sahne
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
for c in list(bpy.data.collections): bpy.data.collections.remove(c)
sc = bpy.context.scene
sc.unit_settings.system = 'METRIC'; sc.unit_settings.length_unit = 'METERS'
ROOT = bpy.data.collections.new("AETHER9"); sc.collection.children.link(ROOT)
CN = ["01_Main_Structure","02_Ascent_Stage","03_Descent_Stage","04_Exterior_Panels","05_Landing_Gear",
      "06_Footpads","07_Mechanical_Assemblies","08_Thermal_Protection","09_External_Equipment",
      "10_Cables_And_Connectors","11_Cockpit_Architecture","12_Materials","13_Lighting_And_Cameras"]
COL = {}
for n in CN:
    c = bpy.data.collections.new(n); ROOT.children.link(c); COL[n[:2]] = c
BLK = bpy.data.collections.new("00_Blockout"); ROOT.children.link(BLK)

# ---------------------------------------------------------------- malzemeler
MATS = {}
def mat(name, col=(0.6,0.6,0.6), metal=0.0, rough=0.5):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    try: m.use_nodes = True
    except Exception: pass
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    m.diffuse_color = (*col, 1)
    MATS[name] = m; return m
CLAY = mat("Kil_Gri", (0.55,0.55,0.55), 0, 0.6)
M = {k: CLAY for k in ["alu","koyu","altin","gumus","siyahmli","bakelit","siyahboya","krom","nozul","cam","boya_b","regolit","kablo"]}

# ---------------------------------------------------------------- yardimcilar
def link(o, col): col.objects.link(o); return o
def finish(bm, name, col, m, hard=True, bev=0.006, smooth=True):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); link(o, col)
    o.data.materials.append(m)
    if smooth and (not hard or FAZ >= 2):
        try: me.shade_smooth()
        except Exception:
            for p in me.polygons: p.use_smooth = True
    if hard and FAZ >= 2:
        b = o.modifiers.new("Bevel", 'BEVEL'); b.width = bev; b.segments = 2
        b.limit_method = 'ANGLE'; b.angle_limit = math.radians(35); b.harden_normals = True
        o.modifiers.new("WNormal", 'WEIGHTED_NORMAL').keep_sharp = True
    return o

def box(name, col, c, s, m, rot=None, bev=0.006):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector(s), verts=bm.verts)
    if rot: bmesh.ops.transform(bm, matrix=rot.to_4x4() if rot.__class__ is not Matrix or len(rot)==3 else rot, verts=bm.verts)
    bmesh.ops.translate(bm, vec=Vector(c), verts=bm.verts)
    return finish(bm, name, col, m, bev=bev)

def align_z(d):
    d = Vector(d).normalized(); z = Vector((0,0,1))
    if abs(d.dot(z)) > 0.9999: return Matrix.Identity(3) if d.z > 0 else Matrix.Rotation(math.pi,3,'X')
    return z.rotation_difference(d).to_matrix()

def cyl(name, col, p1, p2, r, m, r2=None, seg=16, bev=0.003, hard=True):
    p1, p2 = Vector(p1), Vector(p2); L = (p2-p1).length
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=seg, radius1=r, radius2=(r if r2 is None else r2), depth=L)
    R = align_z(p2-p1).to_4x4(); R.translation = (p1+p2)/2
    bmesh.ops.transform(bm, matrix=R, verts=bm.verts)
    return finish(bm, name, col, m, hard=hard, bev=bev)

def sphere(name, col, c, r, m, scale=(1,1,1), seg=24):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg//2, radius=r)
    bmesh.ops.scale(bm, vec=Vector(scale), verts=bm.verts); bmesh.ops.translate(bm, vec=Vector(c), verts=bm.verts)
    return finish(bm, name, col, m, hard=False)

def lathe(name, col, prof, m, c=(0,0,0), seg=40, rot=None):
    bm = bmesh.new(); rings = []
    for i in range(seg):
        a = 2*math.pi*i/seg; ring = []
        for (r, z) in prof: ring.append(bm.verts.new((r*math.cos(a), r*math.sin(a), z)))
        rings.append(ring)
    for i in range(seg):
        A_, B_ = rings[i], rings[(i+1) % seg]
        for j in range(len(prof)-1):
            if prof[j][0] < 1e-6 and prof[j+1][0] < 1e-6: continue
            vs = [A_[j], B_[j], B_[j+1], A_[j+1]]
            try: bm.faces.new(vs)
            except ValueError: pass
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    T = (rot.to_4x4() if rot else Matrix.Identity(4)); T.translation = Vector(c)
    bmesh.ops.transform(bm, matrix=T, verts=bm.verts)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return finish(bm, name, col, m, hard=False)

def prism(name, col, poly, z0, z1, m, bev=0.01):
    bm = bmesh.new()
    bot = [bm.verts.new((x, y, z0)) for x, y in poly]; top = [bm.verts.new((x, y, z1)) for x, y in poly]
    n = len(poly); bm.faces.new(bot[::-1]); bm.faces.new(top)
    for i in range(n): bm.faces.new([bot[i], bot[(i+1)%n], top[(i+1)%n], top[i]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return finish(bm, name, col, m, bev=bev)

def tube(name, col, pts, r, m, res=6):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'
    cu.bevel_depth = r; cu.bevel_resolution = 2; cu.resolution_u = res; cu.use_fill_caps = True
    sp = cu.splines.new('BEZIER'); sp.bezier_points.add(len(pts)-1)
    for bp, p in zip(sp.bezier_points, pts):
        bp.co = p; bp.handle_left_type = bp.handle_right_type = 'AUTO'
    o = bpy.data.objects.new(name, cu); link(o, col); o.data.materials.append(m); return o

def array_row(name, col, start, step, count, r, m, normal=(1,0,0), h=0.006):
    """Perçin/civata sirasi: tek parca + Array modifier (sabit ofset)."""
    o = cyl(name, col, (0,0,0), Vector(normal)*h, r, m, seg=6, hard=False)
    o.location = Vector(start)
    a = o.modifiers.new("Array", 'ARRAY'); a.use_relative_offset = False; a.use_constant_offset = True
    a.constant_offset_displace = Vector(step); a.count = count
    return o

def setp(o, **kw):
    for k, v in kw.items(): o[k] = v
    return o

OCT = [( A,  C), ( C,  A), (-C,  A), (-A,  C), (-A, -C), (-C, -A), ( C, -A), ( A, -C)]

# ================================================================ FAZ 1 - BLOCKOUT
def blockout():
    b = BLK
    prism("BO_Inis_Kati", b, OCT, Z_BOT, Z_TOP, CLAY)
    cyl("BO_Inis_Motoru", b, (0,0,V("motor_etegi_zemin")), (0,0,Z_BOT), V("nozul_cikis_cap")/2, CLAY, r2=0.35, seg=24)
    box("BO_Kalkis_Kabin", b, (0.7,0,4.55), (1.3,2.34,2.34), CLAY)
    box("BO_Kalkis_Orta", b, (-0.35,0,4.5), (1.1,2.34,2.3), CLAY)
    box("BO_Kalkis_Arka", b, (-1.4,0,4.65), (1.1,2.0,1.4), CLAY)
    cyl("BO_Tunel", b, (-0.3,0,5.65), (-0.3,0,6.35), 0.42, CLAY)
    cyl("BO_Anten_Ust", b, (-1.4,0.6,5.35), (-1.4,0.6,7.0), 0.03, CLAY)
    for i, ang in enumerate([0, 90, 180, 270]):
        Rz = Matrix.Rotation(math.radians(ang), 3, 'Z')
        top = Rz @ Vector((2.30,0,2.95)); pad = Rz @ Vector((R_PAD,0,0.30))
        cyl(f"BO_Bacak_{i}", b, top, pad, 0.08, CLAY)
        cyl(f"BO_Ped_{i}", b, Rz @ Vector((R_PAD,0,0)), Rz @ Vector((R_PAD,0,0.2)), V("ped_cap")/2, CLAY, seg=24)
    for o in b.objects: setp(o, Faz=1)

# ================================================================ FAZ 2 - INIS KATI
def wrinkle_panel(name, col, p00, p10, p11, p01, m, nu=24, nv=12, puff=0.035, wr=0.010, seed=0):
    """MLI battaniye: kenarlari sabit, ortasi sisik, kirisik (geometrik) panel."""
    bm = bmesh.new(); P = [Vector(p) for p in (p00, p10, p11, p01)]
    n = (P[1]-P[0]).cross(P[3]-P[0]).normalized()
    grid = []
    for j in range(nv+1):
        row = []
        for i in range(nu+1):
            u, v = i/nu, j/nv
            p = P[0].lerp(P[1], u).lerp(P[3].lerp(P[2], u), v)
            e = math.sin(math.pi*u)*math.sin(math.pi*v)
            w = noise.noise(p*7.0 + Vector((seed,0,0)))*0.6 + noise.noise(p*19.0)*0.4
            row.append(bm.verts.new(p + n*(puff*e**0.6 + wr*w*e**0.3)))
        grid.append(row)
    for j in range(nv):
        for i in range(nu):
            bm.faces.new([grid[j][i], grid[j][i+1], grid[j+1][i+1], grid[j+1][i]])
    return finish(bm, name, col, m, hard=False)

def descent_stage():
    c3, c1, c4, c8 = COL["03"], COL["01"], COL["04"], COL["08"]
    # cekirdek govde (yapisal kutu, MLI altinda)
    core = prism("Inis_Govde_Cekirdek", c3, [(x*0.985, y*0.985) for x, y in OCT], Z_BOT+0.02, Z_TOP-0.04, M["koyu"])
    setp(core, Kaynak="SP-4029 4.29 m / 3.23 m", Sekizgen_oran="TAHMIN")
    # ust guverte + alt isi kalkani
    prism("Inis_Ust_Guverte", c3, [(x*0.99, y*0.99) for x, y in OCT], Z_TOP-0.04, Z_TOP, M["alu"])
    prism("Inis_Alt_Isi_Kalkani", c8, [(x*0.97, y*0.97) for x, y in OCT], Z_BOT-0.03, Z_BOT+0.02, M["siyahmli"])
    # cerceve kirisleri (ust/alt kusak + dikey kose dikmeleri)
    for k in range(8):
        a, b = OCT[k], OCT[(k+1) % 8]
        for z, tag in ((Z_TOP-0.02, "Ust"), (Z_BOT+0.03, "Alt")):
            cyl(f"Cerceve_{tag}_{k}", c1, (a[0]*1.005, a[1]*1.005, z), (b[0]*1.005, b[1]*1.005, z), 0.028, M["koyu"], seg=4)
        cyl(f"Cerceve_Kose_{k}", c1, (a[0]*1.01, a[1]*1.01, Z_BOT+0.03), (a[0]*1.01, a[1]*1.01, Z_TOP-0.02), 0.03, M["koyu"], seg=4)
    # MLI paneller - her yuz 2 bant (ust altin, alt siyah H-film)
    zmid = Z_BOT + 0.30
    for k in range(8):
        a, b = OCT[k], OCT[(k+1) % 8]; s = 1.012
        A3 = lambda p, z: (p[0]*s, p[1]*s, z)
        main_m = M["altin"] if k % 2 == 0 else (M["gumus"] if k in (3,) else M["altin"])
        wrinkle_panel(f"MLI_Yuz_{k}_Ust", c8, A3(a,zmid), A3(b,zmid), A3(b,Z_TOP-0.05), A3(a,Z_TOP-0.05), main_m, seed=k)
        wrinkle_panel(f"MLI_Yuz_{k}_Alt", c8, A3(a,Z_BOT+0.04), A3(b,Z_BOT+0.04), A3(b,zmid), A3(a,zmid), M["siyahmli"], nu=16, nv=4, puff=0.02, seed=k+10)
    # MESA kapagi: ileri capraz yuz (+X,-Y), merdivenin solunda (ondan bakinca) - ALSJ
    a, b = Vector((*OCT[6], 0)), Vector((*OCT[7], 0)); mid = (a+b)/2; t = (b-a).normalized(); nrm = Vector((t.y, -t.x, 0))
    if nrm.dot(mid) < 0: nrm = -nrm
    ang = math.atan2(t.y, t.x)
    box("MESA_Kapak", c4, mid + nrm*0.075 + Vector((0,0,2.35)), (1.3, 0.025, 1.05), M["alu"], rot=Matrix.Rotation(ang,3,'Z'))
    cyl("MESA_Mentese", COL["07"], a + (b-a)*0.12 + nrm*0.09 + Vector((0,0,1.80)), b - (b-a)*0.12 + nrm*0.09 + Vector((0,0,1.80)), 0.018, M["koyu"], seg=8)
    for i, f in enumerate((0.25, 0.75)):
        box(f"MESA_Kilit_{i}", COL["07"], a + (b-a)*f + nrm*0.095 + Vector((0,0,2.86)), (0.08,0.03,0.05), M["bakelit"], rot=Matrix.Rotation(ang,3,'Z'))
    # inis motoru (DPS) - nozul, gimbal halkasi
    zN = V("motor_etegi_zemin"); rN = V("nozul_cikis_cap")/2
    prof = [(rN, zN), (rN*0.90, zN+0.22), (rN*0.74, zN+0.52), (0.50, zN+0.86), (0.40, Z_BOT+0.05), (0.38, Z_BOT+0.25)]
    prof_in = [(r-0.012, z) for r, z in reversed(prof)]
    noz = lathe("DPS_Nozul", COL["09"], prof + prof_in + [prof[0]], M["nozul"], seg=48)
    setp(noz, Etek_zemin_m=zN, Kaynak="TN D-6850 19 in", Cap="TAHMIN")
    lathe("DPS_Gimbal_Halka", COL["07"], [(0.47,Z_BOT-0.06),(0.52,Z_BOT-0.06),(0.52,Z_BOT+0.02),(0.47,Z_BOT+0.02),(0.47,Z_BOT-0.06)], M["koyu"], seg=32)
    lathe("DPS_Etek_MLI", c8, [(0.56,Z_BOT-0.03),(0.80,Z_BOT-0.01),(0.80,Z_BOT+0.01),(0.56,Z_BOT+0.0)], M["siyahmli"], seg=32)
    # kalkis/inis ara baglanti fittingleri (4) + RCS plume deflektorleri (4)
    for i, (x, y) in enumerate([(0.95,1.0),(0.95,-1.0),(-1.25,1.0),(-1.25,-1.0)]):
        box(f"Ara_Kat_Fitting_{i}", COL["07"], (x, y, Z_TOP+0.06), (0.16,0.16,0.12), M["koyu"])
        box(f"Ara_Kat_Patlayici_Civata_{i}", COL["07"], (x, y, Z_TOP+0.15), (0.06,0.06,0.06), M["krom"])
    for i, (x, y) in enumerate([(0.45,1.62),(0.45,-1.62),(-1.40,1.62),(-1.40,-1.62)]):
        R = Matrix.Rotation(math.radians(35 if y > 0 else -35), 3, 'X')
        box(f"RCS_Deflektor_{i}", COL["08"], (x, y*0.93, Z_TOP+0.12), (0.55,0.32,0.012), M["gumus"], rot=R)
        cyl(f"RCS_Deflektor_Ayak_{i}", COL["07"], (x, y*0.80, Z_TOP-0.02), (x, y*0.88, Z_TOP+0.10), 0.012, M["koyu"], seg=6)
    # paneller: kose dikmeleri boyunca civata sirasi (Array)
    for k in range(8):
        a = OCT[k]; p = Vector((a[0]*1.03, a[1]*1.03, Z_BOT+0.12))
        nrm = Vector((a[0], a[1], 0)).normalized()
        array_row(f"Civata_Kose_{k}", c4, p, (0,0,0.16), 10, 0.009, M["krom"], normal=nrm)

# ================================================================ FAZ 3 - INIS TAKIMI
def leg(idx, ang, ladder=False, probe=True):
    """Tum parcalar yerel cercevede (+X radyal) kurulur, sonunda Rz ile dondurulur."""
    before = set(bpy.data.objects.keys())
    Rz = Matrix.Rotation(math.radians(ang), 4, 'Z')
    g5, g6, g7, g8, g10 = COL["05"], COL["06"], COL["07"], COL["08"], COL["10"]
    tag = ["+X_ileri", "+Y_sol", "-X_arka", "-Y_sag"][idx]
    rT, zT = OLCULER["outrigger_baglanti"][0]
    P_top = Vector((rT, 0, zT)); P_pad = Vector((R_PAD, 0, 0.30))
    v = P_pad - P_top; L = v.length; d = v.normalized()
    # outrigger + clevis + pim + destekler
    box(f"Outrigger_{tag}", g7, (A+0.17, 0, zT+0.02), (0.34,0.30,0.30), M["koyu"])
    for s in (-1, 1):
        box(f"Outrigger_Clevis_{tag}_{'L' if s<0 else 'R'}", g7, (rT, s*0.085, zT), (0.16,0.025,0.16), M["alu"])
        cyl(f"Outrigger_Destek_{tag}_{'L' if s<0 else 'R'}", g7, (A+0.30, s*0.12, zT-0.10), (A+0.02, s*0.62, 2.30), 0.022, M["koyu"], seg=6)
    cyl(f"Outrigger_Pim_{tag}", g7, (rT,-0.11,zT), (rT,0.11,zT), 0.022, M["krom"], seg=12)
    # ana dikme
    t_out = 0.58
    od = cyl(f"Ana_Dikme_Dis_{tag}", g5, P_top + d*0.10, P_top + d*(L*t_out), V("dikme_cap_dis")/2, M["alu"], seg=24)
    setp(od, Strok_m=V("ana_dikme_strok"), Kaynak="TN D-6850 32 in strok", Cap="TAHMIN", Ic="honeycomb kartus", Boy_m=round(L,3))
    cyl(f"Ana_Dikme_Ust_Mafsal_{tag}", g5, P_top, P_top + d*0.12, 0.06, M["koyu"], seg=16)
    cyl(f"Ana_Dikme_Rakor_{tag}", g5, P_top + d*(L*t_out-0.04), P_top + d*(L*t_out+0.03), V("dikme_cap_dis")/2+0.012, M["koyu"], seg=24)
    ic = cyl(f"Ana_Dikme_Ic_{tag}", g5, P_top + d*(L*t_out-0.5), P_pad - d*0.08, V("dikme_cap_ic")/2, M["krom"], seg=24)
    setp(ic, Not="0.81 m strok icin acik krom bolge")
    cyl(f"Ana_Dikme_Alt_Catal_{tag}", g5, P_pad - d*0.22, P_pad - d*0.04, 0.07, M["koyu"], r2=0.05, seg=16)
    cyl(f"Dikme_Termal_Sargi_{tag}", g8, P_top + d*0.14, P_top + d*(L*0.40), V("dikme_cap_dis")/2+0.008, M["altin"], seg=24, hard=False)
    # ikincil dikmeler + acma kafesi + downlock
    S = P_top + d*(L*V("ikincil_baglanti_t"))
    o = box(f"Ikincil_Baglanti_Fitting_{tag}", g7, (0,0,0), (0.14,0.20,0.12), M["koyu"])
    o.matrix_world = Matrix.Translation(S) @ align_z(d).to_4x4()
    for s, sn in ((-1, "L"), (1, "R")):
        B = Vector((A-0.02, s*1.30, Z_BOT+0.07)); vs = S - B; Ls = vs.length; ds = vs.normalized()
        box(f"Ikincil_Govde_Fitting_{tag}_{sn}", g7, B, (0.12,0.12,0.12), M["koyu"])
        o = cyl(f"Ikincil_Dikme_Dis_{tag}_{sn}", g5, B + ds*0.06, B + ds*(Ls*0.55), 0.045, M["alu"], seg=16)
        setp(o, Strok_bas_m=V("ikincil_strok_bas"), Strok_cek_m=V("ikincil_strok_cek"), Kaynak="TN D-6850 sek.9", Boy_m=round(Ls,3))
        cyl(f"Ikincil_Dikme_Ic_{tag}_{sn}", g5, B + ds*(Ls*0.50), S - ds*0.06, 0.030, M["krom"], seg=16)
        cyl(f"Ikincil_Cekme_Cubugu_{tag}_{sn}", g5, B + ds*0.08 + Vector((0,0,0.06)), S - ds*0.10 + Vector((0,0,0.06)), 0.010, M["koyu"], seg=8)
        cyl(f"Ikincil_Uc_Mafsal_{tag}_{sn}", g5, S - ds*0.08, S, 0.035, M["koyu"], seg=12)
        Dt = Vector((A-0.02, s*0.45, Z_BOT+0.05)); M_ = B + ds*(Ls*0.62)
        cyl(f"Acma_Kafesi_{tag}_{sn}", g7, Dt, M_, 0.026, M["koyu"], seg=8)
        box(f"Downlock_{tag}_{sn}", g7, M_, (0.09,0.07,0.07), M["koyu"])
        cyl(f"Downlock_Yay_{tag}_{sn}", g7, M_ + Vector((0,0,0.05)), (Dt+M_)/2 + Vector((0,0,0.05)), 0.012, M["krom"], seg=8)
    cyl(f"Acma_Kafesi_Capraz_{tag}", g7, (A-0.02,-0.45,Z_BOT+0.05), (A-0.02,0.45,Z_BOT+0.05), 0.022, M["koyu"], seg=8)
    box(f"Uplock_{tag}", g7, (A+0.06, 0, 2.20), (0.12,0.16,0.18), M["koyu"])
    cyl(f"Uplock_Kanca_{tag}", g7, (A+0.12,0,2.20), (A+0.30,0,2.32), 0.015, M["krom"], seg=8)
    # footpad
    rp = V("ped_cap")/2
    pad_prof = [(0.0,0.0),(0.30,0.0),(0.40,0.025),(rp,0.075),(rp,0.15),(rp-0.02,0.17),(rp-0.06,0.16),(0.30,0.17),(0.16,0.21),(0.10,0.24),(0.0,0.24)]
    pad = lathe(f"Footpad_{tag}", g6, pad_prof, M["alu"], c=(R_PAD,0,0), seg=48)
    setp(pad, Cap_m=V("ped_cap"), Kaynak="SP-4029 3.083 ft; TN D-6850 167.57 in yaricap", Kalinlik="TAHMIN")
    lathe(f"Footpad_Kenar_Halka_{tag}", g6, [(rp+0.002,0.10),(rp+0.018,0.10),(rp+0.018,0.155),(rp+0.002,0.155),(rp+0.002,0.10)], M["koyu"], c=(R_PAD,0,0), seg=48)
    for k in range(8):
        a2 = math.radians(22.5 + 45*k); dv = Vector((math.cos(a2), math.sin(a2), 0))
        p0 = Vector((R_PAD,0,0)) + dv*0.13 + Vector((0,0,0.215)); p1 = Vector((R_PAD,0,0)) + dv*(rp-0.06) + Vector((0,0,0.175))
        cyl(f"Footpad_Kaburga_{tag}_{k}", g6, p0, p1, 0.012, M["alu"], seg=4)
    sphere(f"Footpad_Rotil_{tag}", g6, P_pad, 0.075, M["krom"])
    lathe(f"Footpad_Rotil_Yuva_{tag}", g6, [(0.09,0.20),(0.11,0.22),(0.10,0.30),(0.08,0.30)], M["koyu"], c=(R_PAD,0,0), seg=24)
    # prob (inis sonrasi bukulmus)
    if probe:
        Lp = V("prob_boy"); base = Vector((R_PAD - 0.25, 0, 0.03)); k1 = base + Vector((0.10, 0, -0.02))
        dirg = Vector((math.cos(math.radians(25)), math.sin(math.radians(25)), 0)); tip = k1 + dirg*(Lp - 0.12)
        pr = tube(f"Prob_{tag}", g6, [base + Vector((0,0,0.02)), k1 + Vector((0,0,0.012)), k1 + dirg*0.4 + Vector((0,0,0.012)), tip + Vector((0,0,0.012))], 0.012, M["alu"])
        setp(pr, Boy_m=Lp, Durum="inis sonrasi bukulmus", Kaynak="SP-4029 5.667 ft; +X bacakta yok (LM-5+)")
        box(f"Prob_Mentese_{tag}", g6, base + Vector((0,0,0.04)), (0.06,0.08,0.05), M["koyu"])
        pts = [P_top + d*(L*t) + Vector((0,0.11,0)) for t in (0.15, 0.45, 0.75, 0.93)] + [base + Vector((0,0.06,0.10))]
        tube(f"Prob_Kablosu_{tag}", g10, pts, 0.007, M["kablo"])
        for t in (0.30, 0.60, 0.85):
            cyl(f"Kablo_Kelepce_{tag}_{int(t*100)}", g10, P_top + d*(L*t) + Vector((0,0.06,0)), P_top + d*(L*t) + Vector((0,0.12,0)), 0.012, M["bakelit"], seg=8)
        box(f"Prob_Sinyal_Kutusu_{tag}", g10, (A+0.08, 0.30, 2.62), (0.10,0.12,0.14), M["bakelit"])
    if ladder:
        off = Vector((0.12, 0, 0))
        for s in (-1, 1):
            sn = 'L' if s < 0 else 'R'
            cyl(f"Merdiven_Ray_{sn}", COL["09"], P_top + d*0.20 + off + Vector((0,s*0.24,0)), P_top + d*(L*0.80) + off + Vector((0,s*0.24,0)), 0.016, M["alu"], seg=8)
            for t in (0.25, 0.55, 0.80):
                cyl(f"Merdiven_Baglanti_{sn}_{int(t*100)}", COL["07"], P_top + d*(L*t) + Vector((0,s*0.06,0)), P_top + d*(L*t) + off + Vector((0,s*0.24,0)), 0.010, M["koyu"], seg=6)
        n_r = 9; r_start = P_top + d*0.20 + off; r_end = P_top + d*(L*0.80) + off
        rung = cyl("Merdiven_Basamak", COL["09"], r_start + Vector((0,-0.24,0)), r_start + Vector((0,0.24,0)), 0.014, M["alu"], seg=8)
        a_ = rung.modifiers.new("Array", 'ARRAY'); a_.use_relative_offset = False; a_.use_constant_offset = True
        a_.constant_offset_displace = (r_end - r_start) / (n_r - 1); a_.count = n_r
        setp(rung, Basamak=9, Kaynak="LM merdiveni 9 basamak (ALSJ)", Aralik="TAHMIN")
        box("Porch_Platform", COL["09"], (1.85, 0, Z_TOP+0.02), (1.0, 0.90, 0.04), M["alu"])
        array_row("Porch_Kaymaz_Serit", COL["04"], (1.42, -0.40, Z_TOP+0.045), (0.09, 0, 0), 10, 0.006, M["koyu"], normal=(0,0,1), h=0.004)
        for s in (-1, 1):
            cyl(f"Porch_Korkuluk_Dikey_{s}_a", COL["09"], (1.45, s*0.43, Z_TOP+0.04), (1.45, s*0.43, Z_TOP+0.80), 0.014, M["alu"], seg=8)
            cyl(f"Porch_Korkuluk_Dikey_{s}_b", COL["09"], (2.25, s*0.43, Z_TOP+0.04), (2.25, s*0.43, Z_TOP+0.55), 0.014, M["alu"], seg=8)
            tube(f"Porch_Korkuluk_{s}", COL["09"], [(1.45, s*0.43, Z_TOP+0.80), (1.90, s*0.43, Z_TOP+0.72), (2.25, s*0.43, Z_TOP+0.55), (2.40, s*0.40, Z_TOP+0.10)], 0.014, M["alu"])
            box(f"Porch_Tutamak_{s}", COL["09"], (1.70, s*0.43, Z_TOP+0.77), (0.14, 0.035, 0.035), M["bakelit"])
        box("Porch_Destek", COL["07"], (2.25, 0, Z_TOP-0.08), (0.10, 0.70, 0.12), M["koyu"])
    for n in set(bpy.data.objects.keys()) - before:
        o = bpy.data.objects[n]
        if o.name.startswith(("Porch_",)): continue
        o.matrix_world = Rz @ o.matrix_world
        if o.name.startswith("Merdiven_Basamak"):
            o.modifiers["Array"].constant_offset_displace = o.modifiers["Array"].constant_offset_displace  # yerel eksende kalir

def landing_gear():
    for i, ang in enumerate([0, 90, 180, 270]):
        leg(i, ang, ladder=(i == 0), probe=(i != 0))
    # crossover kafesi: komsu outriggerlar arasi govde kosesi boyunca (TAHMIN konum)
    for k in range(4):
        a = Matrix.Rotation(math.radians(90*k), 3, 'Z') @ Vector((A+0.05, 0.20, 2.90))
        b = Matrix.Rotation(math.radians(90*(k+1)), 3, 'Z') @ Vector((A+0.05, -0.20, 2.90))
        mid = Matrix.Rotation(math.radians(90*k+45), 3, 'Z') @ Vector((RV*0.93+0.06, 0, 2.90))
        o = tube(f"Crossover_Kafes_{k}", COL["07"], [a, mid, b], 0.018, M["koyu"], res=4)
        setp(o, Not="TAHMIN konum - belgelerde olcu yok")

# ================================================================ FAZ 4 - KALKIS KATI + DIS EKIPMAN
ZA = Z_TOP + 0.15        # kalkis kati tabani
CAB_C = Vector((0.75, 0, 4.55)); CAB_R = V("kabin_cap")/2

def ascent_stage():
    c2, c4, c9, c11 = COL["02"], COL["04"], COL["09"], COL["11"]
    # kabin: X ekseninde sekizgen prizma + fasetli burun
    oct_yz = [(CAB_R*math.cos(math.radians(22.5+45*k)), CAB_R*math.sin(math.radians(22.5+45*k))) for k in range(8)]
    bm = bmesh.new()
    def ring(x, s): return [bm.verts.new((x, y*s, z*s)) for y, z in oct_yz]
    r0, r1, r2 = ring(0.15, 1.0), ring(1.25, 1.0), ring(1.45, 0.80)
    bm.faces.new(r0[::-1])
    for R1, R2 in ((r0, r1), (r1, r2)):
        for k in range(8): bm.faces.new([R1[k], R1[(k+1)%8], R2[(k+1)%8], R2[k]])
    bm.faces.new(r2)
    bmesh.ops.translate(bm, vec=Vector((0, CAB_C.y, CAB_C.z)), verts=bm.verts)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    cab = finish(bm, "Kabin_Basinc_Govdesi", c2, M["alu"], bev=0.012)
    setp(cab, Cap="TAHMIN ~92 in", Kaynak="LM kabin genel duzeni (ALSJ)")
    # pencereler: burun yuzunde kapagin iki ust yaninda, ice egik trapez (LM ileri ucgen pencere duzeni)
    xF = 1.45
    for s, sn in ((1, "Sol"), (-1, "Sag")):
        yc = s*0.44; zc = 5.02
        tri = [Vector((xF, yc - s*0.30, zc + 0.30)), Vector((xF, yc + s*0.26, zc + 0.30)), Vector((xF, yc + s*0.12, zc - 0.28)), Vector((xF, yc - s*0.20, zc - 0.28))]
        cen = sum(tri, Vector())/4; n = Vector((1,0,0))
        bmw = bmesh.new(); vv = [bmw.verts.new(p - n*0.03) for p in tri]; bmw.faces.new(vv if s < 0 else vv[::-1])
        bmesh.ops.recalc_face_normals(bmw, faces=bmw.faces)
        gl = finish(bmw, f"Pencere_Cam_{sn}", c11, M["cam"], hard=False)
        setp(gl, Not="LM ileri ucgen pencere; Aether9 kokpitteki trapez cerceveyle eslesir", Olcu="TAHMIN")
        bmf = bmesh.new(); vo = [bmf.verts.new(cen + (p-cen)*1.16 + n*0.004) for p in tri]; vi = [bmf.verts.new(p + n*0.004) for p in tri]
        for i in range(4): bmf.faces.new([vo[i], vo[(i+1)%4], vi[(i+1)%4], vi[i]])
        ret = bmesh.ops.extrude_face_region(bmf, geom=bmf.faces[:]); ev = [e for e in ret["geom"] if isinstance(e, bmesh.types.BMVert)]
        bmesh.ops.translate(bmf, vec=n*0.03, verts=ev); bmesh.ops.recalc_face_normals(bmf, faces=bmf.faces)
        finish(bmf, f"Pencere_Cerceve_{sn}", c4, M["koyu"], bev=0.003)
        # boolean kesici: trapez prizma
        bmc = bmesh.new(); v0 = [bmc.verts.new(p - n*0.06) for p in tri]; v1 = [bmc.verts.new(p + n*0.06) for p in tri]
        bmc.faces.new(v0[::-1]); bmc.faces.new(v1)
        for i in range(4): bmc.faces.new([v0[i], v0[(i+1)%4], v1[(i+1)%4], v1[i]])
        bmesh.ops.recalc_face_normals(bmc, faces=bmc.faces)
        cutter = finish(bmc, f"Kesici_Pencere_{sn}", c2, CLAY, hard=False); cutter.display_type = 'WIRE'; cutter.hide_render = True
        bo = cab.modifiers.new(f"Pencere_{sn}", 'BOOLEAN'); bo.object = cutter; bo.operation = 'DIFFERENCE'
        cab.modifiers.move(len(cab.modifiers)-1, 0)
    # on kapak (hatch) - burun kapaginda, boolean girinti + kapak + kol
    hz = 4.02
    hc = box("Kesici_Kapak_Girinti", c2, (1.46, 0, hz), (0.06, 0.86, 0.86), CLAY); hc.display_type = 'WIRE'; hc.hide_render = True
    bo = cab.modifiers.new("Kapak_Girinti", 'BOOLEAN'); bo.object = hc; bo.operation = 'DIFFERENCE'; cab.modifiers.move(len(cab.modifiers)-1, 0)
    box("On_Kapak", c4, (1.43, 0, hz), (0.03, 0.80, 0.80), M["alu"])
    box("On_Kapak_Kol", c4, (1.465, 0.25, hz+0.05), (0.03, 0.05, 0.16), M["bakelit"])
    for s in (-1, 1): cyl(f"On_Kapak_Mentese_{s}", COL["07"], (1.46, -0.42, hz + s*0.25), (1.46, -0.36, hz + s*0.25), 0.02, M["koyu"], seg=10)
    array_row("On_Kapak_Percin_Ust", c4, (1.45, -0.36, hz+0.37), (0, 0.08, 0), 10, 0.006, M["krom"], normal=(1,0,0))
    array_row("On_Kapak_Percin_Alt", c4, (1.45, -0.36, hz-0.37), (0, 0.08, 0), 10, 0.006, M["krom"], normal=(1,0,0))
    # orta bolum + tunel + ust pencere
    box("Orta_Bolum", c2, (-0.35, 0, (ZA+5.65)/2), (1.10, 2.30, 5.65-ZA), M["siyahboya"], bev=0.015)
    box("Orta_Bolum_Ust_Guverte", c2, (-0.35, 0, 5.66), (1.14, 2.20, 0.03), M["alu"])
    cyl("Tunel_Govde", c2, (-0.30, 0, 5.66), (-0.30, 0, 6.30), 0.42, M["alu"], seg=32)
    lathe("Tunel_Ust_Halka", c2, [(0.38,6.30),(0.46,6.30),(0.46,6.38),(0.40,6.40),(0.38,6.40),(0.38,6.30)], M["koyu"], c=(-0.30,0,0), seg=32)
    for k in range(12):
        a = 2*math.pi*k/12
        box(f"Tunel_Kilit_{k}", COL["07"], (-0.30+0.47*math.cos(a), 0.47*math.sin(a), 6.33), (0.05, 0.05, 0.08), M["koyu"], rot=Matrix.Rotation(a,3,'Z'))
    box("Ust_Pencere_Cerceve", c4, (0.30, 0.45, 5.70), (0.30, 0.22, 0.04), M["koyu"])
    box("Ust_Pencere_Cam", c11, (0.30, 0.45, 5.723), (0.25, 0.17, 0.004), M["cam"])
    cyl("Kenetlenme_Hedefi_Direk", c9, (0.30, 0.95, 5.66), (0.30, 0.95, 5.95), 0.01, M["koyu"], seg=6)
    box("Kenetlenme_Hedefi_Haci", c9, (0.30, 0.95, 5.97), (0.18, 0.02, 0.02), M["boya_b"]); box("Kenetlenme_Hedefi_Haci2", c9, (0.30, 0.95, 5.97), (0.02, 0.18, 0.02), M["boya_b"])
    # yakit tanki cikintilari (sol oksitleyici / sag yakit - asimetrik)
    sphere("Kalkis_Tank_Cikintisi_Sol", c2, (-0.40, 1.12, 4.05), 0.62, M["alu"], scale=(1, 0.65, 1))
    sphere("Kalkis_Tank_Cikintisi_Sag", c2, (-0.40, -1.12, 4.05), 0.55, M["alu"], scale=(1, 0.65, 1))
    # arka ekipman bolmesi
    box("Arka_Ekipman_Bolmesi", c2, (-1.40, 0, 4.68), (1.10, 2.00, 1.40), M["siyahboya"], bev=0.012)
    for i, yy in enumerate((-0.55, 0.0, 0.55)):
        box(f"Arka_Radyator_Panel_{i}", c4, (-1.96, yy, 4.68), (0.02, 0.48, 1.20), M["gumus"])
    for i, yy in enumerate((-0.6, 0.6)):
        sphere(f"Arka_Gaz_Tanki_{i}", c9, (-1.20, yy, 4.0), 0.20, M["alu"])
        cyl(f"Arka_Tank_Kayis_{i}", COL["07"], (-1.20, yy, 3.78), (-1.20, yy, 4.22), 0.205, M["koyu"], seg=24)
    cyl("Arka_Bolme_Askisi_L", COL["07"], (-0.85, 0.8, 4.10), (-1.90, 0.95, 3.98), 0.025, M["koyu"], seg=6)
    cyl("Arka_Bolme_Askisi_R", COL["07"], (-0.85, -0.8, 4.10), (-1.90, -0.95, 3.98), 0.025, M["koyu"], seg=6)
    # RCS dortlu gruplari (4 kose): kutu + 4 nozul + kol
    for i, (x, y) in enumerate([(0.45,1.62),(0.45,-1.62),(-1.40,1.62),(-1.40,-1.62)]):
        s = 1 if y > 0 else -1; c = Vector((x, y, 5.30))
        box(f"RCS_Grup_{i}_Govde", c9, c, (0.30, 0.30, 0.30), M["alu"])
        cyl(f"RCS_Grup_{i}_Kol", COL["07"], c - Vector((0, s*0.15, 0)), Vector((x, s*1.10, 5.10)), 0.05, M["koyu"], seg=10)
        for dv in [(0,0,1),(0,0,-1),(1,0,0),(-1,0,0)]:
            dv = Vector(dv); p0 = c + dv*0.15
            lathe(f"RCS_Grup_{i}_Nozul_{'%+d%+d%+d' % tuple(int(q) for q in dv)}", c9,
                  [(0.04,0),(0.045,0.04),(0.08,0.20),(0.085,0.21),(0.075,0.21),(0.035,0.05),(0.03,0.0)], M["nozul"], c=p0, seg=20, rot=align_z(dv))
        box(f"RCS_Grup_{i}_Isi_Kalkani", COL["08"], c + Vector((0, s*0.16, 0)), (0.30, 0.01, 0.30), M["gumus"])
    # antenler: bulusma radari, S-band, VHF x2, EVA
    box("Radar_Kaide", c9, (0.80, 0, 5.80), (0.30, 0.30, 0.22), M["alu"])
    cyl("Radar_Gimbal", COL["07"], (0.80, -0.16, 5.95), (0.80, 0.16, 5.95), 0.05, M["koyu"], seg=12)
    lathe("Radar_Canak", c9, [(0.0,0.0),(0.15,0.008),(0.305,0.06),(0.305,0.075),(0.29,0.075),(0.14,0.022),(0.0,0.015)], M["gumus"], c=(0.98, 0, 6.05), rot=align_z((1,0,0.55)), seg=40)
    cyl("Radar_Besleme", c9, (0.98, 0, 6.05), (1.18, 0, 6.16), 0.012, M["koyu"], seg=8)
    cyl("SBand_Direk", c9, (-0.80, -0.95, 5.66), (-0.80, -1.05, 6.20), 0.03, M["koyu"], seg=10)
    cyl("SBand_Gimbal", COL["07"], (-0.80, -1.12, 6.24), (-0.80, -0.98, 6.24), 0.045, M["koyu"], seg=12)
    lathe("SBand_Canak", c9, [(0.0,0.0),(0.16,0.01),(0.33,0.07),(0.33,0.085),(0.31,0.085),(0.15,0.025),(0.0,0.018)], M["gumus"], c=(-0.80, -1.05, 6.30), rot=align_z((0.5,-0.3,1)), seg=40)
    vhf = cyl("VHF_Anten_Ust", c9, (-1.40, 0.60, 5.38), (-1.40, 0.60, 7.00), 0.008, M["alu"], seg=6)
    setp(vhf, Not="Toplam yukseklik 7.00 m bu ucla saglanir (BELGELI 7.0 m)")
    cyl("VHF_Anten_Ust_Kaide", c9, (-1.40, 0.60, 5.35), (-1.40, 0.60, 5.45), 0.03, M["bakelit"], seg=10)
    cyl("VHF_Anten_Arka", c9, (-1.80, -0.40, 5.38), (-1.80, -0.40, 6.40), 0.008, M["alu"], seg=6)
    cyl("VHF_Anten_Arka_Kaide", c9, (-1.80, -0.40, 5.35), (-1.80, -0.40, 5.45), 0.03, M["bakelit"], seg=10)
    cyl("EVA_Anten", c9, (0.20, -0.90, 5.66), (0.20, -0.90, 6.15), 0.008, M["alu"], seg=6)
    sphere("Takip_Isigi", c9, (1.30, 0, 5.58), 0.05, M["cam"])
    # kablolar / baglantilar (ascent)
    tube("Kablo_Kabin_Radar", COL["10"], [(1.15, 0.25, 5.45), (1.0, 0.25, 5.65), (0.82, 0.18, 5.72)], 0.012, M["kablo"])
    tube("Kablo_SBand", COL["10"], [(-0.55, -1.00, 5.66), (-0.75, -1.02, 5.80), (-0.80, -1.02, 6.0)], 0.010, M["kablo"])
    for i, (x, y) in enumerate([(0.45,1.62),(0.45,-1.62),(-1.40,1.62),(-1.40,-1.62)]):
        s = 1 if y > 0 else -1
        tube(f"Kablo_RCS_{i}", COL["10"], [(x, s*1.12, 5.00), (x, s*1.35, 5.08), (x, s*1.48, 5.18)], 0.008, M["kablo"])
        box(f"Konnektor_RCS_{i}", COL["10"], (x, s*1.12, 4.98), (0.06, 0.04, 0.05), M["bakelit"])
    # gorev isaretleri (KURGUSAL) - ascent yan + descent on
    for nm, txt, loc, rot, sz in [("Isaret_AETHER9_Yan", "AETHER-9", (-0.35, -1.151, 4.75), (math.pi/2, 0, 0), 0.20),
                                  ("Isaret_AETHER9_Inis", "AETHER-9  /  A9-01", (0.0, -2.075, 1.98), (math.pi/2, 0, 0), 0.14),
                                  ("Isaret_Uyari_Itici", "DIKKAT - ITICI", (0.45, -1.78, 5.12), (math.pi/2, 0, 0), 0.04)]:
        cu = bpy.data.curves.new(nm, 'FONT'); cu.body = txt; cu.size = sz; cu.extrude = 0.0015; cu.align_x = 'CENTER'
        o = bpy.data.objects.new(nm, cu); link(o, COL["04"]); o.location = loc; o.rotation_euler = rot
        o.data.materials.append(M["boya_b"]); o["Kurgusal"] = "Aether9 alternatif tarih isareti"
    # kokpit mimarisi referansi (UE kokpitiyle ayni goz noktasi)
    e = bpy.data.objects.new("Kokpit_Goz_Noktasi_Ref", None); link(e, c11); e.empty_display_type = 'SPHERE'; e.empty_display_size = 0.08
    e.location = (1.05, 0, 4.75); e["Not"] = "UE kokpit (cockpit_real_measurements.json) buraya oturur; ic geometri UE'de"
    # dis panel perçinleri (orta bolum + kabin kusak)
    for zz in (3.60, 4.40, 5.20):
        array_row(f"Percin_Orta_Yan_L_{zz}", c4, (-0.88, 1.152, zz), (0.07, 0, 0), 15, 0.005, M["krom"], normal=(0,1,0))
        array_row(f"Percin_Orta_Yan_R_{zz}", c4, (-0.88, -1.152, zz), (0.07, 0, 0), 15, 0.005, M["krom"], normal=(0,-1,0))
    for k in range(8):
        y, z = oct_yz[k]; y2, z2 = oct_yz[(k+1) % 8]; p = Vector((1.255, y*1.0, z + CAB_C.z)); q = Vector((1.255, y2, z2 + CAB_C.z))
        array_row(f"Percin_Kabin_Kusak_{k}", c4, p + (q-p)*0.08, (q-p)*0.84/7, 8, 0.005, M["krom"], normal=(1,0,0))

# ================================================================ FAZ 5 - PBR MALZEMELER
def nodes_of(m): return m.node_tree.nodes, m.node_tree.links
def pbr(name, base, metal, rough, rough_var=0.08, bump=0.0, bump_scale=30.0, crinkle=False, aniso=0.0, wear=0.0, base2=None):
    m = bpy.data.materials.new(name)
    try: m.use_nodes = True
    except Exception: pass
    N, Lk = nodes_of(m); b = N["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*base, 1); b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough; m.diffuse_color = (*base, 1)
    tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); Lk.new(tc.outputs["Object"], mp.inputs["Vector"])
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 6.0; nz.inputs["Detail"].default_value = 8.0
    Lk.new(mp.outputs["Vector"], nz.inputs["Vector"])
    mr = N.new("ShaderNodeMapRange"); mr.inputs["To Min"].default_value = rough - rough_var; mr.inputs["To Max"].default_value = rough + rough_var
    Lk.new(nz.outputs["Fac"], mr.inputs["Value"]); Lk.new(mr.outputs["Result"], b.inputs["Roughness"])
    col_src = None
    if base2:
        mix = N.new("ShaderNodeMix"); mix.data_type = 'RGBA'
        mix.inputs[6].default_value = (*base, 1); mix.inputs[7].default_value = (*base2, 1)
        n2 = N.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = 2.5; Lk.new(mp.outputs["Vector"], n2.inputs["Vector"])
        Lk.new(n2.outputs["Fac"], mix.inputs[0]); col_src = mix.outputs[2]
    if wear > 0:   # kenar asinmasi / temas izleri (Cycles pointiness)
        geo = N.new("ShaderNodeNewGeometry"); cr = N.new("ShaderNodeValToRGB")
        cr.color_ramp.elements[0].position = 0.52; cr.color_ramp.elements[1].position = 0.60
        Lk.new(geo.outputs["Pointiness"], cr.inputs["Fac"])
        mw = N.new("ShaderNodeMix"); mw.data_type = 'RGBA'
        if col_src: Lk.new(col_src, mw.inputs[6])
        else: mw.inputs[6].default_value = (*base, 1)
        mw.inputs[7].default_value = (0.78, 0.78, 0.76, 1)
        mf = N.new("ShaderNodeMath"); mf.operation = 'MULTIPLY'; mf.inputs[1].default_value = wear
        Lk.new(cr.outputs["Color"], mf.inputs[0]); Lk.new(mf.outputs[0], mw.inputs[0]); col_src = mw.outputs[2]
    if col_src: Lk.new(col_src, b.inputs["Base Color"])
    bnode = None
    if crinkle:   # MLI kirisikligi: voronoi kenar + gurultu
        vo = N.new("ShaderNodeTexVoronoi"); vo.feature = 'DISTANCE_TO_EDGE'; vo.inputs["Scale"].default_value = 9.0
        nz2 = N.new("ShaderNodeTexNoise"); nz2.inputs["Scale"].default_value = 40.0; nz2.inputs["Detail"].default_value = 6
        Lk.new(mp.outputs["Vector"], vo.inputs["Vector"]); Lk.new(mp.outputs["Vector"], nz2.inputs["Vector"])
        ad = N.new("ShaderNodeMath"); ad.operation = 'ADD'
        Lk.new(vo.outputs["Distance"], ad.inputs[0]); Lk.new(nz2.outputs["Fac"], ad.inputs[1])
        bnode = N.new("ShaderNodeBump"); bnode.inputs["Strength"].default_value = 0.55; bnode.inputs["Distance"].default_value = 0.02
        Lk.new(ad.outputs[0], bnode.inputs["Height"])
    elif bump > 0:
        n3 = N.new("ShaderNodeTexNoise"); n3.inputs["Scale"].default_value = bump_scale; n3.inputs["Detail"].default_value = 10
        Lk.new(mp.outputs["Vector"], n3.inputs["Vector"])
        bnode = N.new("ShaderNodeBump"); bnode.inputs["Strength"].default_value = bump; bnode.inputs["Distance"].default_value = 0.005
        Lk.new(n3.outputs["Fac"], bnode.inputs["Height"])
    if aniso > 0:   # fircalanmis
        try: b.inputs["Anisotropic"].default_value = aniso
        except Exception: pass
        wv = N.new("ShaderNodeTexWave"); wv.inputs["Scale"].default_value = 120; wv.inputs["Distortion"].default_value = 4
        Lk.new(mp.outputs["Vector"], wv.inputs["Vector"])
        b2 = N.new("ShaderNodeBump"); b2.inputs["Strength"].default_value = 0.08; Lk.new(wv.outputs["Fac"], b2.inputs["Height"])
        if bnode: Lk.new(bnode.outputs["Normal"], b2.inputs["Normal"])
        bnode = b2
    if bnode: Lk.new(bnode.outputs["Normal"], b.inputs["Normal"])
    return m

def make_materials():
    global M
    M = {
      "alu": pbr("Havacilik_Aluminyumu_Mat", (0.58,0.59,0.60), 0.55, 0.50, 0.10, bump=0.05, wear=0.0, base2=(0.55,0.56,0.58)),
      "koyu": pbr("Yapisal_Metal_Koyu", (0.10,0.10,0.11), 0.9, 0.38, 0.08, aniso=0.5, wear=0.6),
      "altin": pbr("MLI_Altin_Kapton", (0.95,0.60,0.20), 1.0, 0.22, 0.10, crinkle=True, base2=(0.80,0.45,0.12)),
      "gumus": pbr("MLI_Gumus_Folyo", (0.85,0.86,0.88), 1.0, 0.18, 0.08, crinkle=True),
      "siyahmli": pbr("MLI_Siyah_HFilm", (0.025,0.025,0.03), 0.3, 0.45, 0.10, crinkle=True),
      "bakelit": pbr("Bakelit_Kahve", (0.07,0.035,0.02), 0.0, 0.55, 0.06, bump=0.03, base2=(0.03,0.02,0.015)),
      "siyahboya": pbr("Termal_Boya_Siyah", (0.035,0.035,0.035), 0.0, 0.72, 0.08, bump=0.04, base2=(0.05,0.05,0.048)),
      "krom": pbr("Krom_Piston_Ic_Silindir", (0.80,0.80,0.80), 1.0, 0.14, 0.05, wear=0.0),
      "nozul": pbr("Nozul_Niyobyum_Isinmis", (0.17,0.16,0.155), 0.85, 0.40, 0.10, base2=(0.30,0.23,0.17)),
      "cam": pbr("Pencere_Cami_Kaplamali", (0.02,0.03,0.04), 0.0, 0.03, 0.01),
      "boya_b": pbr("Isaret_Boyasi_Beyaz", (0.80,0.80,0.78), 0.0, 0.60, 0.05),
      "regolit": pbr("Ay_Regoliti", (0.13,0.125,0.12), 0.0, 0.97, 0.03, bump=1.0, bump_scale=18, base2=(0.075,0.072,0.07)),
      "kablo": pbr("Kablo_Kilifi", (0.05,0.05,0.045), 0.0, 0.6, 0.05),
    }
    M["cam"].node_tree.nodes["Principled BSDF"].inputs["Transmission Weight"].default_value = 0.6
    # dikme parcalarinda temas izi + renk atmasi
    M["alu_dikme"] = pbr("Dikme_Aluminyum_Asinmis", (0.60,0.60,0.58), 0.65, 0.42, 0.12, wear=0.8, base2=(0.52,0.50,0.46), bump=0.06)
    # 12_Materials: ornek kureler (gizli render)
    for i, (k, m) in enumerate(M.items()):
        o = sphere(f"Malzeme_Ornek_{m.name}", COL["12"], (-6 + i*0.5, 6, 0.25), 0.2, m, seg=16)
        o.hide_render = True; o.hide_viewport = False
    COL["12"].hide_render = True

def assign_materials():
    """Faz 5: kil malzemeleri isim kurallarina gore PBR'ye cevirir."""
    rules = [("Ana_Dikme_Dis", "alu_dikme"), ("Ikincil_Dikme_Dis", "alu_dikme"), ("Footpad_", None)]
    for o in bpy.data.objects:
        if o.type not in ('MESH', 'CURVE', 'FONT') or not o.data.materials: continue
        cur = o.data.materials[0]
        if cur and cur.name in MAP_NAME:
            o.data.materials[0] = M[MAP_NAME[cur.name]]
        for pre, key in rules:
            if o.name.startswith(pre) and key: o.data.materials[0] = M[key]
        if o.name.startswith("Footpad_") and "Rotil" not in o.name and "Kaburga" not in o.name and "Halka" not in o.name and "Yuva" not in o.name:
            # LM footpadleri altin/siyah folyo kapli alt yuzey; ust aluminyum
            o.data.materials[0] = M["alu_dikme"]
            o.data.materials.append(M["altin"])
            me = o.data
            for p in me.polygons:
                if p.center.z < 0.06 and p.normal.z < -0.3: p.material_index = 1

# ================================================================ FAZ 6 - ISIK, KAMERA, RENDER
def look(cam, target):
    d = Vector(target) - cam.location; cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()

def scene_setup():
    c13 = COL["13"]
    # ay yuzeyi
    bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=220, y_segments=220, size=30)
    for v in bm.verts:
        p = v.co; h = noise.noise(p*0.15)*0.10 + noise.noise(p*0.8)*0.025 + noise.noise(p*3.0)*0.006
        dist_pad = min((Vector((p.x,p.y,0)) - Vector(q)).length for q in [(R_PAD,0,0),(0,R_PAD,0),(-R_PAD,0,0),(0,-R_PAD,0)])
        damp = min(1.0, dist_pad/1.8)
        v.co.z = h*damp - 0.03 - (0.04 if dist_pad < 0.5 else 0)
        for (cx, cy, cr) in [(9,-6,2.4),(-11,7,3.5),(14,9,1.6),(-6,-13,2.8)]:
            r = math.hypot(p.x-cx, p.y-cy)
            if r < cr*1.4: v.co.z += (-0.35*(1-(r/cr)**2) if r < cr else 0.10*(1-(r-cr)/(cr*0.4)))
    ground = finish(bm, "Ay_Yuzeyi", c13, M["regolit"], hard=False)
    st = bpy.data.objects.new("Studyo_Zemin", bpy.data.meshes.new("Studyo_Zemin")); link(st, c13)
    bms = bmesh.new(); bmesh.ops.create_grid(bms, x_segments=1, y_segments=1, size=400); bmesh.ops.translate(bms, vec=Vector((0,0,-0.002)), verts=bms.verts); bms.to_mesh(st.data); bms.free()
    sm = pbr("Studyo_Gri", (0.42,0.42,0.42), 0.0, 0.8, 0.02); st.data.materials.append(sm)
    # isiklar
    sun = bpy.data.lights.new("Gunes_Ay", 'SUN'); sun.energy = 7.0; sun.angle = math.radians(0.53)
    so = bpy.data.objects.new("Gunes_Ay", sun); link(so, c13); so.location = (3.5,-12,4.8); look(so, (0,0,0))
    fl = bpy.data.lights.new("Yuzey_Yansima_Dolgu", 'AREA'); fl.energy = 900; fl.size = 12; fl.color = (0.95,0.95,1.0)
    fo = bpy.data.objects.new("Yuzey_Yansima_Dolgu", fl); link(fo, c13); fo.location = (6, 9, 1.2); look(fo, (0,0,3))
    studio = []
    for nm, loc, e in [("Studyo_Anahtar", (9,-7,9), 4500), ("Studyo_Dolgu", (-8,-9,5), 1800), ("Studyo_Arka", (-6,9,8), 2200)]:
        L_ = bpy.data.lights.new(nm, 'AREA'); L_.energy = e; L_.size = 6
        o = bpy.data.objects.new(nm, L_); link(o, c13); o.location = loc; look(o, (0,0,3)); studio.append(o)
    # kameralar
    cams = {}
    def cam(nm, loc, tgt, lens=35, ortho=None):
        cd = bpy.data.cameras.new(nm); cd.lens = lens; cd.clip_end = 300
        if ortho: cd.type = 'ORTHO'; cd.ortho_scale = ortho
        o = bpy.data.objects.new(nm, cd); link(o, c13); o.location = loc; look(o, tgt); cams[nm] = o; return o
    cam("Kamera_00_Muhendislik_Inceleme", (10.5,-10.5,8.5), (0,0,2.9), 40)
    cam("Kamera_01_On", (20,0,3.4), (0,0,3.4), ortho=13.5)
    cam("Kamera_02_Yan", (0,-20,3.4), (0,0,3.4), ortho=13.5)
    cam("Kamera_03_Arka", (-20,0,3.4), (0,0,3.4), ortho=13.5)
    cam("Kamera_04_Ust", (0,0,25), (0,0,0), ortho=17.5)
    cam("Kamera_05_Takim_Yakin", (2.4,6.4,0.9), (0.2,3.6,1.15), 32)
    cam("Kamera_06_Malzeme_Yakin", (3.55,-1.75,2.35), (2.0,-0.55,2.55), 50)
    cam("Kamera_07_Hero", (9.8,-7.4,1.75), (0.2,0.2,3.05), 30)
    cams["Kamera_04_Ust"].rotation_euler = (0, 0, 0)
    return ground, st, so, fo, studio, cams

def render_all(ground, st, so, fo, studio, cams):
    r = sc.render; r.engine = 'CYCLES'
    sc.cycles.device = 'CPU'; sc.cycles.samples = int(os.environ.get("A9_SPP", "40")); sc.cycles.use_denoising = True
    try: sc.cycles.denoiser = 'OPENIMAGEDENOISE'
    except Exception: pass
    sc.cycles.max_bounces = 6; r.resolution_x = int(os.environ.get("A9_W", "1920")); r.resolution_y = int(os.environ.get("A9_H", "1080"))
    try: sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
    except Exception: pass
    w = bpy.data.worlds.new("Dunya"); sc.world = w
    try: w.use_nodes = True
    except Exception: pass
    bg = w.node_tree.nodes["Background"]
    plan = [("Kamera_00_Muhendislik_Inceleme", "studyo"), ("Kamera_01_On", "studyo"), ("Kamera_02_Yan", "studyo"),
            ("Kamera_03_Arka", "studyo"), ("Kamera_04_Ust", "studyo"), ("Kamera_05_Takim_Yakin", "ay"),
            ("Kamera_06_Malzeme_Yakin", "ay"), ("Kamera_07_Hero", "ay")]
    only = os.environ.get("A9_ONLY")
    out = []
    for cn, mode in plan:
        if only and only not in cn: continue
        ay = mode == "ay"
        ground.hide_render = not ay; st.hide_render = ay; so.hide_render = not ay; fo.hide_render = not ay
        for o in studio: o.hide_render = ay
        bg.inputs["Color"].default_value = (0,0,0,1) if ay else (0.55,0.56,0.58,1)
        bg.inputs["Strength"].default_value = 0.0 if ay else 0.6
        sc.view_settings.exposure = 0.0 if ay else -0.3
        sc.camera = cams[cn]; r.filepath = os.path.join(OUT, f"A9_Dis_{cn.replace('Kamera_','')}.png")
        bpy.ops.render.render(write_still=True); out.append(r.filepath); print("RENDER", r.filepath, flush=True)
    return out

def workbench_preview(tag):
    r = sc.render; r.engine = 'BLENDER_WORKBENCH'; r.resolution_x = 1280; r.resolution_y = 720
    sc.display.shading.light = 'STUDIO'; sc.display.shading.color_type = 'MATERIAL'
    sc.display.shading.show_cavity = True; sc.display.shading.show_shadows = True
    c = []
    for nm, loc, tgt, ortho in [("on", (20,0,3.5), (0,0,3.4), 13.5), ("ucd", (13.5,-11.5,6.5), (0,0,3.0), None)]:
        cd = bpy.data.cameras.new("Onizleme_" + nm); cd.clip_end = 200
        if ortho: cd.type = 'ORTHO'; cd.ortho_scale = ortho
        else: cd.lens = 35
        o = bpy.data.objects.new("Onizleme_" + nm, cd); sc.collection.objects.link(o); o.location = loc; look(o, tgt)
        sc.camera = o; r.filepath = os.path.join(OUT, f"A9_Faz{tag}_onizleme_{nm}.png"); bpy.ops.render.render(write_still=True)
        bpy.data.objects.remove(o)

# ================================================================ RAPOR
def measure():
    dg = bpy.context.evaluated_depsgraph_get(); zmin, zmax = 1e9, -1e9; xy = 0; tris = 0; per = {}
    for o in bpy.data.objects:
        if o.type not in ('MESH','CURVE','FONT') or o.hide_render: continue
        if o.users_collection and o.users_collection[0].name in ("13_Lighting_And_Cameras","12_Materials"): continue
        oe = o.evaluated_get(dg)
        try: me = oe.to_mesh()
        except Exception: continue
        if me is None: continue
        me.calc_loop_triangles(); t = len(me.loop_triangles); tris += t
        cn = o.users_collection[0].name; per[cn] = per.get(cn, 0) + t
        for v in me.vertices:
            w = oe.matrix_world @ v.co; zmin = min(zmin, w.z); zmax = max(zmax, w.z)
            if o.name.startswith("Footpad_") and "Kaburga" not in o.name: xy = max(xy, math.hypot(w.x, w.y))
        oe.to_mesh_clear()
    pads = {}
    for o in bpy.data.objects:
        if o.name.startswith("Footpad_Rotil_") and "Yuva" not in o.name:
            pads[o.name] = round(math.hypot(*o.matrix_world.translation.xy) if o.matrix_world.translation.length > 0.1 else 0, 3)
    rep = {"faz": FAZ, "ucgen_toplam": tris, "koleksiyon_ucgen": per,
           "olcum": {"toplam_yukseklik_m": round(zmax - max(zmin, 0.0), 3), "en_alt_z": round(zmin, 3),
                     "ped_dis_capraz_m": round(2*xy, 3) if xy else None},
           "hedef": {k: {"deger": (round(v[0],3) if isinstance(v[0], float) else v[0]), "tur": v[1], "kaynak": v[2]} for k, v in OLCULER.items()}}
    return rep

# ================================================================ CALISTIR
MAP_NAME = {}
if FAZ >= 5:
    clay_keys = list(M.keys())
    make_materials()
if FAZ == 1:
    blockout()
else:
    descent_stage()
    if FAZ >= 3: landing_gear()
    if FAZ >= 4: ascent_stage()
    if FAZ < 4:
        blockout()
        for o in list(BLK.objects):
            if o.name.startswith(("BO_Inis_",)) or (FAZ >= 3 and o.name.startswith(("BO_Bacak", "BO_Ped"))):
                bpy.data.objects.remove(o)
    else:
        bpy.data.collections.remove(BLK)
if FAZ >= 5:
    for o in bpy.data.objects:
        if o.name.startswith("Footpad_") and "Rotil" not in o.name and "Kaburga" not in o.name and "Halka" not in o.name and "Yuva" not in o.name:
            o.data.materials.append(M["altin"])
            for p in o.data.polygons:
                if p.center.z < 0.06 and p.normal.z < -0.3: p.material_index = 1
        if o.name.startswith(("Ana_Dikme_Dis", "Ikincil_Dikme_Dis", "Footpad_")) and o.type == 'MESH' and "Rotil" not in o.name:
            o.data.materials[0] = M["alu_dikme"]
rep = measure()
if FAZ >= 6:
    objs = scene_setup()
    rep_scene = True
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, f"Aether9_Dis_Faz{FAZ}.blend"), compress=True)
json.dump(rep, open(os.path.join(OUT, f"Aether9_Dis_Faz{FAZ}_rapor.json"), "w"), indent=1, ensure_ascii=False)
print("RAPOR", json.dumps({k: rep[k] for k in ("faz","ucgen_toplam","olcum")}), flush=True)
if RENDER:
    if FAZ >= 6: render_all(*objs)
    else: workbench_preview(FAZ)
