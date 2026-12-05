# Aether9 dis govde - FAZ 7: GORSEL GIYDIRME (Apollo LM fotograf/kaynak referansli)
# build_exterior.py (FAZ 6 sahnesi) uzerine calisir; geometri ve oranlar korunur, giydirme eklenir.
# Kullanim: python -c "runpy" ile: dress_exterior.run(out_dir, render=True/False)
import bpy, bmesh, math, os, json, random, runpy, sys
from mathutils import Vector, Matrix, noise

HERE = os.path.dirname(os.path.abspath(__file__))
random.seed(7)

def run(OUT, render=False, spp=32, only=None):
    sys.argv = ["x", "--", "6", OUT]
    G = runpy.run_path(os.path.join(HERE, "build_exterior.py"))
    box, cyl, lathe, tube, sphere, prism, finish, setp, align_z, array_row = (G[k] for k in
        ("box", "cyl", "lathe", "tube", "sphere", "prism", "finish", "setp", "align_z", "array_row"))
    M, COL, OCT = G["M"], G["COL"], G["OCT"]
    A, C, RV, Z_TOP, Z_BOT, R_PAD = G["A"], G["C"], G["RV"], G["Z_TOP"], G["Z_BOT"], G["R_PAD"]
    CAB_C, CAB_R, ZA = G["CAB_C"], G["CAB_R"], G["ZA"]
    pbr = G["pbr"]

    # ---------- ek malzemeler
    M["kapton_amber"] = pbr("MLI_Kapton_Amber", (0.62,0.30,0.08), 0.85, 0.20, 0.10, crinkle=True, base2=(0.45,0.20,0.05))
    M["bant"] = pbr("MLI_Dikis_Bandi", (0.70,0.58,0.30), 0.7, 0.45, 0.08)
    M["plaka"] = pbr("Kimlik_Plakasi_Eloksal", (0.50,0.50,0.52), 0.9, 0.35, 0.05, bump=0.02)
    M["boya_s"] = pbr("Isaret_Boyasi_Siyah", (0.02,0.02,0.02), 0.0, 0.55, 0.05)
    M["kirmizi"] = pbr("Ucus_Oncesi_Etiketi_Kirmizi", (0.55,0.03,0.02), 0.0, 0.7, 0.05)
    M["sari"] = pbr("Uyari_Seridi_Sari", (0.85,0.62,0.05), 0.0, 0.5, 0.05)

    C3, C4, C7, C8, C9, C10, C1, C2, C5, C6 = (COL[k] for k in ("03","04","07","08","09","10","01","02","05","06"))
    NEW = []
    def keep(o): NEW.append(o); return o

    # ---------- buruşma alanı (sürekli kırışık: ridged + voronoi kenar + büyük kıvrımlar)
    def crumple(p, s=7.0, amp=1.0, seed=0.0):
        q = p*s + Vector((seed, seed*0.7, seed*1.3))
        r = noise.ridged_multi_fractal(q, 0.9, 2.1, 3, 1.0, 2.0)
        d, _ = noise.voronoi(q*0.6)
        v = min(1.0, (d[1]-d[0])*3.0)
        return amp*(0.55*(r-0.9) - 0.45*(1.0-v)**3)

    def blanket(name, col, P, m, cell=0.035, puff=0.03, amp=0.012, folds=3, seed=0.0, edge=True, pins=True,
                tape=True, back=None, sag=0.0):
        """Katmanli MLI battaniye: dis katman (kirisik + pliler), kenar bandi, alt katman kenari, dugmeler."""
        P = [Vector(p) for p in P]
        U = P[1]-P[0]; Vv = P[3]-P[0]; n = U.cross(Vv).normalized()
        nu = max(4, int(U.length/cell)); nv = max(4, int(Vv.length/cell))
        fl = [(random.uniform(0.1,0.9), random.uniform(0.035,0.09), random.uniform(0.6,1.4)*random.choice((1,-1))) for _ in range(folds)]
        bm = bmesh.new(); grid = []
        for j in range(nv+1):
            row = []
            for i in range(nu+1):
                u, v = i/nu, j/nv
                p = P[0].lerp(P[1], u).lerp(P[3].lerp(P[2], u), v)
                e = (math.sin(math.pi*u)*math.sin(math.pi*v))**0.5
                h = puff*e
                for (fu, fw, fa) in fl:   # dikey pliler (baglanti noktalarindan sarkan katlar)
                    h += 0.018*fa*math.exp(-((u-fu)*U.length/fw)**2)*e*(0.6+0.4*math.sin(v*math.pi*2+fu*7))
                h += crumple(p, 6.0, amp, seed)*e**0.5 + crumple(p, 15.0, amp*0.45, seed+3)*e**0.3
                h -= sag*math.sin(math.pi*u)*(1-v)**2
                row.append(bm.verts.new(p + n*h))
            grid.append(row)
        for j in range(nv):
            for i in range(nu):
                bm.faces.new([grid[j][i], grid[j][i+1], grid[j+1][i+1], grid[j+1][i]])
        o = keep(finish(bm, name, col, m, hard=False))
        setp(o, Tur="MLI battaniye (dis katman)", Kaynak="Apollo 11 LM fotograflari (AS11-40-5919 vb.)")
        if tape:   # kenar dikis bandi (dort kenar) - dusuk kirisiklikli serit
            for k in range(4):
                a, b = P[k], P[(k+1) % 4]; L = (b-a).length; t = (b-a).normalized(); w = t.cross(n).normalized()
                segs = max(2, int(L/0.05)); bt = bmesh.new(); prev = None
                for s in range(segs+1):
                    p = a + (b-a)*(s/segs)
                    off = n*(0.006 + crumple(p, 20, 0.004, seed+9))
                    v1 = bt.verts.new(p + off - w*0.022); v2 = bt.verts.new(p + off + w*0.022)
                    if prev: bt.faces.new([prev[0], prev[1], v2, v1])
                    prev = (v1, v2)
                keep(finish(bt, f"{name}_Bant_{k}", col, M["bant"], hard=False))
        if back:   # alt katman: kenarda gorunen ikinci folyo (katmanli yapi)
            a, b = P[0] - n*0.004, P[1] - n*0.004
            bb = bmesh.new(); segs = max(2, int((b-a).length/0.04)); prev = None
            for s in range(segs+1):
                p = a + (b-a)*(s/segs); dz = Vector((0, 0, -0.035 - 0.012*abs(noise.noise(p*9))))
                v1 = bb.verts.new(p + n*0.012); v2 = bb.verts.new(p + n*(0.010 + 0.01*noise.noise(p*13)) + dz)
                if prev: bb.faces.new([prev[0], prev[1], v2, v1])
                prev = (v1, v2)
            keep(finish(bb, f"{name}_AltKatman", col, back, hard=False))
        if pins:   # battaniye dugmeleri (stand-off pimleri) - tek nesne
            bp = bmesh.new()
            for j in range(1, 4):
                for i in range(1, 4):
                    u, v = i/4, j/4
                    p = P[0].lerp(P[1], u).lerp(P[3].lerp(P[2], u), v) + n*(puff*0.9 + 0.006)
                    t = bmesh.ops.create_cone(bp, cap_ends=True, segments=10, radius1=0.016, radius2=0.012, depth=0.008)
                    R = align_z(n).to_4x4(); R.translation = p
                    bmesh.ops.transform(bp, matrix=R, verts=t["verts"])
            keep(finish(bp, f"{name}_Dugmeler", col, M["plaka"], hard=False))
        return o

    def wrap_tube(name, col, p1, p2, r, m, seg=28, cell=0.03, amp=0.010, seed=0.0):
        """Dikme etrafina sarilmis kirisik folyo (silindir + buruşma)."""
        p1, p2 = Vector(p1), Vector(p2); L = (p2-p1).length; R = align_z(p2-p1)
        nr = max(4, int(L/cell)); bm = bmesh.new(); rings = []
        for j in range(nr+1):
            ring = []
            for i in range(seg):
                a = 2*math.pi*i/seg; local = Vector((math.cos(a)*r, math.sin(a)*r, -L/2 + L*j/nr))
                w = R @ local + (p1+p2)/2; nrm = (R @ Vector((math.cos(a), math.sin(a), 0))).normalized()
                h = crumple(w, 12, amp, seed) + 0.006*math.sin(a*3 + j*0.4)   # sarim katlari
                if j in (0, nr): h = 0.0
                ring.append(bm.verts.new(w + nrm*h))
            rings.append(ring)
        for j in range(nr):
            for i in range(seg):
                bm.faces.new([rings[j][i], rings[j][(i+1)%seg], rings[j+1][(i+1)%seg], rings[j+1][i]])
        return keep(finish(bm, name, col, m, hard=False))

    def crumple_obj(o, amp, s=10, seed=0.0):
        """Var olan nesnenin yuzeyine (normal boyunca) kirisiklik ekler - folyo kapli kutular/pedler."""
        me = o.data; me.calc_loop_triangles() if hasattr(me, "calc_loop_triangles") else None
        mw = o.matrix_world; inv = mw.inverted()
        for v in me.vertices:
            w = mw @ v.co; nrm = (mw.to_3x3() @ v.normal).normalized()
            v.co = inv @ (w + nrm*crumple(w, s, amp, seed))

    def subdiv_box(name, col, c, s, m, cuts=6, amp=0.01, seed=0.0, rot=None):
        bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=cuts, use_grid_fill=True)
        bmesh.ops.scale(bm, vec=Vector(s), verts=bm.verts)
        if rot: bmesh.ops.transform(bm, matrix=rot.to_4x4(), verts=bm.verts)
        bmesh.ops.translate(bm, vec=Vector(c), verts=bm.verts)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        for v in bm.verts:
            nn = v.normal.copy()
            v.co += nn*crumple(v.co, 12, amp, seed)
        return keep(finish(bm, name, col, m, hard=False))

    def label(name, txt, loc, rot, size, m, col=None, plate=None):
        cu = bpy.data.curves.new(name, 'FONT'); cu.body = txt; cu.size = size; cu.extrude = 0.0008
        cu.align_x = 'CENTER'; cu.align_y = 'CENTER'
        o = bpy.data.objects.new(name, cu); (col or C4).objects.link(o); o.location = loc; o.rotation_euler = rot
        o.data.materials.append(m); o["Kurgusal"] = "Aether9 alternatif tarih isareti (gercek LM yazisi degil)"
        keep(o)
        if plate:   # isaret plakasi (eloksal) - yazinin arkasinda, ayni duzlemde
            w_, h_ = plate
            pl = box(name + "_Plaka", col or C4, (0, 0, -0.003), (w_, h_, 0.004), M["plaka"], bev=0.002)
            pl.matrix_world = Matrix.LocRotScale(Vector(loc), o.rotation_euler.to_quaternion(), Vector((1, 1, 1)))
            keep(pl)
        return o

    # ======================================================================
    # 1) INIS KATI: eski tek katman MLI paneller -> katmanli battaniyeler
    for o in [o for o in bpy.data.objects if o.name.startswith("MLI_Yuz_")]:
        bpy.data.objects.remove(o)
    zmid = Z_BOT + 0.30
    face_mat = {0: M["altin"], 1: M["altin"], 2: M["kapton_amber"], 3: M["altin"], 4: M["altin"], 5: M["gumus"], 6: M["altin"], 7: M["altin"]}
    for k in range(8):
        a, b = OCT[k], OCT[(k+1) % 8]; s = 1.014
        q = lambda p, z: (p[0]*s, p[1]*s, z)
        blanket(f"MLI_Battaniye_{k}_Ust", C8, [q(a, zmid-0.02), q(b, zmid-0.02), q(b, Z_TOP-0.03), q(a, Z_TOP-0.03)],
                face_mat[k], puff=0.035, amp=0.013, folds=4, seed=k*3.1, back=M["siyahmli"], sag=0.01)
        blanket(f"MLI_Battaniye_{k}_Alt", C8, [q(a, Z_BOT+0.02), q(b, Z_BOT+0.02), q(b, zmid+0.02), q(a, zmid+0.02)],
                M["siyahmli"], cell=0.04, puff=0.022, amp=0.010, folds=2, seed=k*5.3+11, pins=False)
    # ust guverte kenar battaniyesi (gumus) + kose sargilari
    for k in range(8):
        a, b = OCT[k], OCT[(k+1) % 8]
        P = [(a[0]*1.02, a[1]*1.02, Z_TOP-0.01), (b[0]*1.02, b[1]*1.02, Z_TOP-0.01), (b[0]*0.90, b[1]*0.90, Z_TOP+0.012), (a[0]*0.90, a[1]*0.90, Z_TOP+0.012)]
        blanket(f"MLI_Ust_Kenar_{k}", C8, P, M["gumus"], cell=0.04, puff=0.012, amp=0.008, folds=1, seed=k+40, pins=False, tape=False)
        wrap_tube(f"MLI_Kose_Sargi_{k}", C8, (a[0]*1.018, a[1]*1.018, Z_BOT+0.05), (a[0]*1.018, a[1]*1.018, Z_TOP-0.03), 0.045, M["altin"], seg=16, amp=0.007, seed=k*2.2)
    # alt yuz: kirisik gumus/altin isi kalkani + sarkan etek
    for o in [o for o in bpy.data.objects if o.name == "Inis_Alt_Isi_Kalkani"]: bpy.data.objects.remove(o)
    bm = bmesh.new(); res = 70; rad_ok = lambda x, y: all((y*(bx*0+0) or True) for bx in [0])
    poly = [(x*0.985, y*0.985) for x, y in OCT]
    def inside(x, y):
        for i in range(8):
            ax, ay = poly[i]; bx, by = poly[(i+1) % 8]
            if (bx-ax)*(y-ay) - (by-ay)*(x-ax) < 0: return False
        return True
    grid = {}
    for j in range(res+1):
        for i in range(res+1):
            x = -RV + 2*RV*i/res; y = -RV + 2*RV*j/res
            if inside(x, y) and math.hypot(x, y) > 0.80:
                p = Vector((x, y, Z_BOT-0.035)); grid[(i, j)] = bm.verts.new(p + Vector((0, 0, -crumple(p, 5, 0.03, 77) - 0.02*noise.noise(p*1.3))))
    for j in range(res):
        for i in range(res):
            ks = [(i,j),(i+1,j),(i+1,j+1),(i,j+1)]
            if all(k_ in grid for k_ in ks): bm.faces.new([grid[k_] for k_ in ks])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        if f.normal.z > 0: f.normal_flip()
    o = keep(finish(bm, "MLI_Alt_Kalkan_Kirisik", C8, M["gumus"], hard=False))
    setp(o, Kaynak="Apollo 11 LM alt gorunus fotografi (parlak kirisik folyo)")
    for k in range(8):   # sarkan etek
        a, b = OCT[k], OCT[(k+1) % 8]; s = 1.02
        blanket(f"MLI_Etek_{k}", C8, [(a[0]*s, a[1]*s, Z_BOT-0.13), (b[0]*s, b[1]*s, Z_BOT-0.13), (b[0]*s, b[1]*s, Z_BOT+0.03), (a[0]*s, a[1]*s, Z_BOT+0.03)],
                M["altin"] if k % 2 else M["gumus"], cell=0.03, puff=0.02, amp=0.012, folds=3, seed=k*7.7+90, pins=False, sag=0.03)
    # motor bolmesi isi kalkani (konik, kirisik) + nozul detaylari
    lathe("MLI_Motor_Kalkani", C8, [(0.80, Z_BOT-0.06), (0.95, Z_BOT-0.03), (0.98, Z_BOT-0.01), (0.80, Z_BOT-0.02)], M["siyahmli"], seg=48)
    crumple_obj(keep(lathe("MLI_Motor_Yaka", C8, [(0.56, Z_BOT-0.03), (0.62, Z_BOT-0.32), (0.66, Z_BOT-0.40), (0.60, Z_BOT-0.40), (0.55, Z_BOT-0.30), (0.53, Z_BOT-0.03)], M["altin"], seg=40)), 0.012, 9, 5)
    for i, zz in enumerate((0.70, 0.95, 1.20)):
        rr = 0.73 - (zz-0.48)*0.32
        lathe(f"Nozul_Sogutma_Bandi_{i}", C9, [(rr, zz), (rr+0.012, zz), (rr+0.012, zz+0.025), (rr, zz+0.025), (rr, zz)], M["koyu"], seg=48)
    lathe("Nozul_Cikis_Dudak", C9, [(0.755, 0.47), (0.785, 0.47), (0.785, 0.50), (0.755, 0.50), (0.755, 0.47)], M["koyu"], seg=56)
    for i, ang in enumerate((45, 135)):
        R = Matrix.Rotation(math.radians(ang), 3, 'Z')
        cyl(f"Gimbal_Aktuator_{i}", C7, R @ Vector((0.62, 0, Z_BOT+0.05)), R @ Vector((0.50, 0, Z_BOT-0.38)), 0.035, M["alu"], seg=12)
        cyl(f"Gimbal_Aktuator_Mil_{i}", C7, R @ Vector((0.50, 0, Z_BOT-0.38)), R @ Vector((0.47, 0, Z_BOT-0.52)), 0.016, M["krom"], seg=10)
    # inis radari anteni (alt yuz)
    box("Inis_Radari_Govde", C9, (-0.95, 0.70, Z_BOT-0.12), (0.62, 0.50, 0.14), M["alu"])
    subdiv_box("Inis_Radari_MLI", C8, (-0.95, 0.70, Z_BOT-0.05), (0.66, 0.54, 0.06), M["altin"], cuts=8, amp=0.008, seed=3)
    for i in range(4):
        box(f"Inis_Radari_Dizi_{i}", C9, (-1.13 + i*0.12, 0.70, Z_BOT-0.195), (0.10, 0.40, 0.012), M["koyu"])
    # outrigger folyo sargilari + kenar kutulari (MESA/SEQ)
    for k, ang in enumerate((0, 90, 180, 270)):
        R = Matrix.Rotation(math.radians(ang), 3, 'Z')
        subdiv_box(f"Outrigger_Folyo_{k}", C8, R @ Vector((A+0.17, 0, 2.97)), (0.38, 0.34, 0.34), M["altin"], cuts=6, amp=0.012, seed=k, rot=R)
    # MESA kapagi: folyo kapli (Apollo fotograflari: MESA altin/gumus folyo ile kapali)
    mk = bpy.data.objects.get("MESA_Kapak")
    if mk:
        bpy.data.objects.remove(mk)
        a_, b_ = Vector((*OCT[6], 0)), Vector((*OCT[7], 0)); mid = (a_+b_)/2; t = (b_-a_).normalized(); nrm = Vector((t.y, -t.x, 0))
        if nrm.dot(mid) < 0: nrm = -nrm
        subdiv_box("MESA_Kapak_Folyo", C8, mid + nrm*0.08 + Vector((0, 0, 2.35)), (1.3, 0.03, 1.05), M["altin"], cuts=12, amp=0.012, seed=8,
                   rot=Matrix.Rotation(math.atan2(t.y, t.x), 3, 'Z'))
    # SEQ bolmesi kapisi (arka -X yuz) - Apollo deney paketi bolmesi
    box("SEQ_Kapi", C4, (-2.075, 0, 2.45), (0.025, 1.05, 0.95), M["gumus"])
    for s in (-1, 1):
        box(f"SEQ_Kapi_Kol_{s}", C4, (-2.10, s*0.40, 2.45), (0.03, 0.06, 0.22), M["bakelit"])
        cyl(f"SEQ_Kapi_Mentese_{s}", C7, (-2.09, -0.52, 2.45 + s*0.35), (-2.09, -0.45, 2.45 + s*0.35), 0.018, M["koyu"], seg=10)
    # kablo demetleri (govde kosesi boyunca) + konnektorler + kelepceler
    for k in (0, 2, 4, 6):
        a = OCT[k]; base = Vector((a[0]*1.05, a[1]*1.05, 0))
        pts = [base + Vector((0, 0, Z_BOT+0.08)), base + Vector((0.02, 0.02, Z_BOT+0.7)), base + Vector((-0.01, 0, Z_TOP-0.25)), base*0.97 + Vector((0, 0, Z_TOP+0.02))]
        tube(f"Kablo_Demeti_Kose_{k}", C10, pts, 0.018, M["kablo"])
        tube(f"Kablo_Demeti_Kose_{k}_b", C10, [p + Vector((0.02, -0.02, 0)) for p in pts], 0.010, M["kablo"])
        for z in (Z_BOT+0.4, Z_BOT+1.0):
            cyl(f"Kablo_Kelepce_Kose_{k}_{int(z*100)}", C10, base + Vector((0, 0, z-0.02)), base + Vector((0, 0, z+0.02)), 0.032, M["koyu"], seg=12)
        box(f"Konnektor_Kose_{k}", C10, base*0.97 + Vector((0, 0, Z_TOP-0.08)), (0.07, 0.07, 0.10), M["bakelit"])
    # ======================================================================
    # 2) INIS TAKIMI: folyo sargilar, mafsal/braket/civata detaylari, ped folyosu
    for o in [o for o in bpy.data.objects if o.name.startswith("Dikme_Termal_Sargi_")]: bpy.data.objects.remove(o)
    rT, zT = 2.30, 2.95
    for idx, ang in enumerate((0, 90, 180, 270)):
        tag = ["+X_ileri", "+Y_sol", "-X_arka", "-Y_sag"][idx]
        R = Matrix.Rotation(math.radians(ang), 3, 'Z'); W = lambda p: R @ Vector(p)
        Pt = Vector((rT, 0, zT)); Pp = Vector((R_PAD, 0, 0.30)); d = (Pp-Pt).normalized(); L = (Pp-Pt).length
        # ana dikme: ust %55 altin folyo sargi + siyah serit (fotograf: dikmeler folyo sarili)
        wrap_tube(f"Dikme_Folyo_Sargi_{tag}", C8, W(Pt + d*0.13), W(Pt + d*(L*0.54)), 0.098, M["altin"], seg=24, amp=0.012, seed=idx*4.4)
        wrap_tube(f"Dikme_Folyo_Serit_{tag}", C8, W(Pt + d*(L*0.40)), W(Pt + d*(L*0.46)), 0.104, M["siyahmli"], seg=24, amp=0.006, seed=idx*2.9)
        # yaka contasi + kazıyıcı halka + civata cemberleri
        for t, rr in ((0.56, 0.11), (0.60, 0.075)):
            c = Pt + d*(L*t); lath = lathe(f"Dikme_Yaka_{tag}_{int(t*100)}", C5, [(rr-0.02, -0.02), (rr, -0.02), (rr, 0.02), (rr-0.02, 0.02), (rr-0.02, -0.02)], M["koyu"], seg=32, c=(0,0,0))
            lath.matrix_world = (Matrix.Translation(W(c)) @ (R @ align_z(d)).to_4x4())
            keep(lath)
        for t in (0.03, 0.56):
            for b_ in range(8):
                a2 = 2*math.pi*b_/8; loc = Pt + d*(L*t) + (align_z(d) @ Vector((math.cos(a2)*0.10, math.sin(a2)*0.10, 0.0)))
                cyl(f"Dikme_Civata_{tag}_{int(t*100)}_{b_}", C7, W(loc), W(loc + d*0.025), 0.009, M["krom"], seg=6, hard=False)
        # ust mafsal braketi (clevis plakalari + rotil)
        for s in (-1, 1):
            box(f"Ust_Mafsal_Braket_{tag}_{s}", C7, W((rT+0.02, s*0.11, zT+0.05)), (0.22, 0.02, 0.26), M["alu"], rot=R)
        sphere(f"Ikincil_Rotil_S_{tag}", C7, W(Pt + d*(L*0.56) + Vector((0, 0, -0.06))), 0.045, M["krom"], seg=16)
        # ikincil dikme uc rotilleri (govde tarafi) + basinc/cekme etiketleri
        for s in (-1, 1):
            B = Vector((A-0.02, s*1.30, Z_BOT+0.07))
            sphere(f"Ikincil_Rotil_B_{tag}_{s}", C7, W(B + Vector((0.07, 0, 0))), 0.04, M["krom"], seg=16)
            for zz in (-0.05, 0.05):
                box(f"Ikincil_Clevis_{tag}_{s}_{zz}", C7, W(B + Vector((0.08, 0, zz))), (0.10, 0.08, 0.012), M["alu"], rot=R)
        # footpad: folyo kaplama (fotograf: ped tamamen altin folyo, ortada gumus rotil yuvasi)
        rp = 0.47
        prof = [(0.11, 0.245), (0.16, 0.215), (0.30, 0.178), (rp-0.05, 0.168), (rp-0.005, 0.175), (rp+0.012, 0.15), (rp+0.014, 0.09), (rp-0.01, 0.06), (0.40, 0.03), (0.30, 0.004), (0.0, 0.004)]
        fp = keep(lathe(f"Footpad_Folyo_{tag}", C6, prof, M["altin"], c=W((R_PAD, 0, 0)), seg=72))
        crumple_obj(fp, 0.014, 9, idx*3.3)
        setp(fp, Kaynak="Apollo footpad fotografi: kirisik altin folyo kaplama, gumus rotil yuvasi")
        lathe(f"Footpad_Rotil_Halka_Gumus_{tag}", C6, [(0.085, 0.24), (0.13, 0.24), (0.13, 0.27), (0.085, 0.27), (0.085, 0.24)], M["gumus"], c=W((R_PAD, 0, 0)), seg=32)
        for b_ in range(10):
            a2 = 2*math.pi*b_/10; p = Vector((R_PAD + math.cos(a2)*0.11, math.sin(a2)*0.11, 0.272))
            cyl(f"Footpad_Civata_{tag}_{b_}", C6, W(p), W(p + Vector((0, 0, 0.012))), 0.008, M["krom"], seg=6, hard=False)
        # ucustan once cikar etiketi (sadece ileri bacak)
        if idx == 0:
            box("Etiket_Ucustan_Once_Cikar", C4, W(Pt + d*(L*0.70) + Vector((0, 0.13, 0))), (0.03, 0.005, 0.16), M["kirmizi"])
    tags = ["+X_ileri", "+Y_sol", "-X_arka", "-Y_sag"]
    hide = set(f"Footpad_{t}" for t in tags) | set(f"Footpad_Kenar_Halka_{t}" for t in tags) | set(f"Footpad_Kaburga_{t}_{k}" for t in tags for k in range(8))
    for o in [o for o in bpy.data.objects if o.name in hide]:
        o.hide_render = True; o.hide_viewport = True   # eski ped govdesi folyo altinda (geometri korunur, gizli)
    # ======================================================================
    # 3) KALKIS KATI: panel dikisleri, percinler, folyo bolgeleri, ekipman, korkuluklar
    # orta bolum + arka bolme panel dikisleri (koyu oluk) ve percin sıralari
    for s in (-1, 1):
        y = s*1.152
        for x in (-0.62, -0.22, 0.10):
            box(f"Panel_Dikis_Orta_{s}_{x}", C4, (x, y, (ZA+5.65)/2), (0.008, 0.006, 5.65-ZA-0.05), M["boya_s"])
            array_row(f"Percin_Dikis_{s}_{x}", C4, (x+0.02, y + s*0.002, ZA+0.08), (0, 0, 0.065), int((5.65-ZA-0.16)/0.065), 0.0045, M["krom"], normal=(0, s, 0))
        for z in (4.0, 4.9):
            box(f"Panel_Dikis_Yatay_{s}_{z}", C4, (-0.35, y, z), (1.08, 0.006, 0.008), M["boya_s"])
    # kabin yan panelleri: siyah/gumus desen (LM kalkis kati: siyah termal boya + eloksal paneller)
    for s in (-1, 1):
        for i, (x0, x1, z0, z1, m) in enumerate([(0.25, 0.75, 3.55, 4.25, M["siyahboya"]), (0.80, 1.20, 4.70, 5.30, M["siyahboya"]), (0.25, 0.70, 4.80, 5.35, M["gumus"])]):
            box(f"Kabin_Yan_Panel_{s}_{i}", C4, ((x0+x1)/2, s*(CAB_R*0.924+0.004), (z0+z1)/2), (x1-x0, 0.006, z1-z0), m)
    # tank cikintilari: kirisik gumus folyo (aluminize)
    for nm in ("Kalkis_Tank_Cikintisi_Sol", "Kalkis_Tank_Cikintisi_Sag"):
        o = bpy.data.objects.get(nm)
        if o:
            o.data.materials[0] = M["gumus"]; crumple_obj(o, 0.010, 8, 21)
    # arka bolme: kirisik siyah/gumus battaniye + bataryalar + ECS paketi + elektronik kutular
    blanket("MLI_Arka_Bolme_Alt", C8, [(-1.96, -1.0, 3.98), (-1.96, 1.0, 3.98), (-1.96, 1.0, 4.08), (-1.96, -1.0, 4.08)], M["siyahmli"], cell=0.03, puff=0.01, amp=0.008, folds=2, seed=31, pins=False)
    for s in (-1, 1):
        P = [(-0.86, s*1.006, 4.0), (-1.95, s*1.006, 4.0), (-1.95, s*1.006, 5.36), (-0.86, s*1.006, 5.36)] if s > 0 else \
            [(-1.95, s*1.006, 4.0), (-0.86, s*1.006, 4.0), (-0.86, s*1.006, 5.36), (-1.95, s*1.006, 5.36)]
        blanket(f"MLI_Arka_Bolme_Yan_{s}", C8, P, M["gumus"], cell=0.035, puff=0.02, amp=0.010, folds=3, seed=33+s, back=M["siyahmli"])
    for i, yy in enumerate((-0.55, 0.55)):
        box(f"Kalkis_Batarya_{i}", C9, (-1.70, yy, 3.82), (0.45, 0.38, 0.28), M["siyahboya"])
        for j in range(3):
            cyl(f"Kalkis_Batarya_{i}_Terminal_{j}", C10, (-1.52 + j*0.0, yy - 0.12 + j*0.12, 3.96), (-1.52, yy - 0.12 + j*0.12, 4.01), 0.018, M["bakelit"], seg=8)
    box("ECS_Paketi", C9, (-1.30, 0, 5.42), (0.70, 0.90, 0.14), M["alu"])
    for i in range(6):
        box(f"ECS_Kanat_{i}", C9, (-1.30, -0.40 + i*0.16, 5.50), (0.66, 0.012, 0.04), M["koyu"])
    for i, (x, y) in enumerate([(1.12, 0.62), (1.12, -0.62), (-0.55, -1.45)]):
        box(f"Elektronik_Kutu_{i}", C9, (x, y, Z_TOP+0.10), (0.26, 0.20, 0.16), M["alu"])
        for j in range(3):
            cyl(f"Elektronik_Kutu_{i}_Konnektor_{j}", C10, (x - 0.08 + j*0.08, y, Z_TOP+0.18), (x - 0.08 + j*0.08, y, Z_TOP+0.21), 0.017, M["bakelit"], seg=10)
        tube(f"Elektronik_Kutu_{i}_Kablo", C10, [(x, y, Z_TOP+0.21), (x, y, Z_TOP+0.26), (x*0.6, y*0.85, Z_TOP+0.20), (x*0.45, y*0.75, ZA+0.03)], 0.010, M["kablo"])
    # RCS gruplari: kirisik gumus yalitim + nozul flans civatalari + yakit hatlari
    for i, (x, y) in enumerate([(0.45, 1.62), (0.45, -1.62), (-1.40, 1.62), (-1.40, -1.62)]):
        s = 1 if y > 0 else -1; c = Vector((x, y, 5.30))
        subdiv_box(f"RCS_Grup_{i}_Yalitim", C8, c, (0.33, 0.33, 0.33), M["gumus"], cuts=5, amp=0.008, seed=i*1.7)
        for j, dv in enumerate([(0,0,1),(0,0,-1),(1,0,0),(-1,0,0)]):
            dv = Vector(dv)
            lathe(f"RCS_Grup_{i}_Flans_{j}", C7, [(0.05, 0), (0.07, 0), (0.07, 0.012), (0.05, 0.012), (0.05, 0)], M["koyu"], c=c + dv*0.166, rot=align_z(dv), seg=20)
        tube(f"RCS_Grup_{i}_Yakit_Hatti", C10, [Vector((x, s*1.12, 5.18)), Vector((x+0.05, s*1.35, 5.20)), c + Vector((0, -s*0.17, -0.10))], 0.009, M["krom"])
        tube(f"RCS_Grup_{i}_Oksit_Hatti", C10, [Vector((x, s*1.12, 5.24)), Vector((x-0.05, s*1.35, 5.26)), c + Vector((0, -s*0.17, -0.04))], 0.009, M["krom"])
        label(f"Isaret_RCS_{i+1}", f"RCS {i+1}", (x, s*1.13, 4.86), (math.pi/2, 0, 0 if s < 0 else math.pi), 0.06, M["boya_s"], col=C4)
    # on yuz: kapi kollari, EVA tutamaklari, kapi cevresi percin cemberi, pencere civata cercevesi
    for s in (-1, 1):
        tube(f"EVA_Tutamak_On_{s}", C9, [(1.47, s*0.50, 3.70), (1.52, s*0.50, 3.72), (1.52, s*0.50, 4.35), (1.47, s*0.50, 4.38)], 0.012, M["alu"])
        for zz in (3.70, 4.38):
            cyl(f"EVA_Tutamak_On_{s}_Ayak_{zz}", C7, (1.45, s*0.50, zz), (1.48, s*0.50, zz), 0.02, M["koyu"], seg=8)
    for nm in ("Pencere_Cerceve_Sol", "Pencere_Cerceve_Sag"):
        fr = bpy.data.objects.get(nm)
        if fr:
            vs = [fr.matrix_world @ v.co for v in fr.data.vertices]; cen = sum(vs, Vector())/len(vs)
            for b_ in range(14):
                a2 = 2*math.pi*b_/14; p = cen + Vector((0.036, math.cos(a2)*0.30, math.sin(a2)*0.33))
                cyl(f"{nm}_Civata_{b_}", C4, p, p + Vector((0.01, 0, 0)), 0.007, M["krom"], seg=6, hard=False)
    box("Kapi_Kilit_Mandal", C4, (1.47, -0.22, 4.02), (0.03, 0.12, 0.05), M["alu"])
    label("Isaret_Kapi_Dis_Acma", "DIŞ AÇMA  →", (1.475, 0.05, 3.66), (math.pi/2, 0, math.pi/2), 0.035, M["boya_s"])
    # takip isigi cercevesi, kenetlenme isiklari
    lathe("Takip_Isigi_Cerceve", C9, [(0.05, 0), (0.075, 0), (0.075, 0.04), (0.05, 0.04), (0.05, 0)], M["koyu"], c=(1.30, 0, 5.53), seg=24)
    for i, (x, y, z) in enumerate([(1.40, 0.95, 5.10), (1.40, -0.95, 5.10), (-1.90, 0.0, 5.32)]):
        sphere(f"Kenetlenme_Isigi_{i}", C9, (x, y, z), 0.03, M["kirmizi"] if i == 0 else (M["cam"]), seg=12)
        cyl(f"Kenetlenme_Isigi_{i}_Kaide", C9, (x-0.04, y, z), (x, y, z), 0.035, M["koyu"], seg=12)
    # anten detaylari: radar canagi besleme destekleri, S-band yok canak destekleri
    for i in range(3):
        a2 = 2*math.pi*i/3; R0 = align_z((1, 0, 0.55))
        p0 = Vector((0.98, 0, 6.05)) + R0 @ Vector((math.cos(a2)*0.27, math.sin(a2)*0.27, 0.07)); p1 = Vector((1.16, 0, 6.15))
        cyl(f"Radar_Besleme_Destek_{i}", C9, p0, p1, 0.006, M["koyu"], seg=6)
    for i in range(4):
        a2 = 2*math.pi*i/4 + 0.4; R0 = align_z((0.5, -0.3, 1))
        p0 = Vector((-0.80, -1.05, 6.30)) + R0 @ Vector((math.cos(a2)*0.30, math.sin(a2)*0.30, 0.08)); p1 = Vector((-0.80, -1.05, 6.30)) + R0 @ Vector((0, 0, 0.30))
        cyl(f"SBand_Besleme_Destek_{i}", C9, p0, p1, 0.005, M["koyu"], seg=6)
    # tunel: kirisik gumus folyo kusak
    wrap_tube("MLI_Tunel_Kusak", C8, (-0.30, 0, 5.70), (-0.30, 0, 6.12), 0.43, M["gumus"], seg=40, amp=0.008, seed=61)
    # ======================================================================
    # 4) ISARETLER / PLAKALAR (KURGUSAL - Aether9 alternatif tarih programi)
    label("Isaret_Program_Amblem", "AETHER\nPROGRAMI", (2.08, 0.62, 2.55), (math.pi/2, 0, math.pi/2), 0.09, M["boya_s"], plate=(0.42, 0.26))
    label("Isaret_Kimlik_Plakasi", "A9-LM-01  SERİ 0001  1969", (1.475, 0.0, 4.55), (math.pi/2, 0, math.pi/2), 0.028, M["boya_s"], plate=(0.40, 0.06))
    label("Isaret_Merdiven_Plaket", "AETHER-9\nİLK İNİŞ", (3.47, 0.0, 1.62), (math.pi/2 - math.radians(36.4), 0, math.pi/2), 0.035, M["boya_s"], plate=(0.30, 0.13))
    for i, (x, y) in enumerate([(0.95, 1.0), (0.95, -1.0), (-1.25, 1.0), (-1.25, -1.0)]):
        label(f"Isaret_Piroteknik_{i}", "TEHLİKE\nPİROTEKNİK", (x, y*1.13, Z_TOP+0.06), (math.pi/2, 0, 0 if y < 0 else math.pi), 0.025, M["kirmizi"])
    for i, (x, y) in enumerate([(0.45, 1.62), (0.45, -1.62), (-1.40, 1.62), (-1.40, -1.62)]):
        label(f"Isaret_Basmayin_{i}", "BASMAYIN", (x, y*0.93, Z_TOP+0.14), (math.radians(35 if y > 0 else -35), 0, 0), 0.05, M["boya_s"])
    label("Isaret_MESA", "MESA  ↓ ÇEK", (1.47, -1.47, 2.85), (math.pi/2, 0, math.radians(-45)), 0.05, M["boya_s"])
    label("Isaret_SEQ", "SEQ BÖLMESİ", (-2.10, 0, 2.98), (math.pi/2, 0, -math.pi/2), 0.06, M["boya_s"])
    label("Isaret_Itici_Uyari", "DİKKAT: İTİCİ EGZOZU", (-0.35, 1.153, 5.48), (math.pi/2, 0, math.pi), 0.045, M["sari"])
    for s in (-1, 1):   # sari-siyah tehlike seridi (porch kenari)
        for i in range(6):
            box(f"Uyari_Seridi_Porch_{s}_{i}", C4, (1.40 + i*0.17, s*0.452, Z_TOP+0.055), (0.08, 0.004, 0.035), M["sari"] if i % 2 == 0 else M["boya_s"])
    # ======================================================================
    # sayim + kaydet
    for o in NEW:
        if o.name not in bpy.data.objects: continue
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "Aether9_Dis_Faz7_Giydirme.blend"), compress=True)
    dg = bpy.context.evaluated_depsgraph_get(); tris = 0
    for o in bpy.data.objects:
        if o.hide_render or o.type not in ('MESH', 'CURVE', 'FONT'): continue
        if o.users_collection and o.users_collection[0].name in ("12_Materials", "13_Lighting_And_Cameras"): continue
        me = o.evaluated_get(dg).to_mesh()
        if me: me.calc_loop_triangles(); tris += len(me.loop_triangles); o.evaluated_get(dg).to_mesh_clear()
    print("GIYDIRME_UCGEN", tris, "yeni_nesne", len(NEW), flush=True)
    if render:
        objs = G["objs"]
        os.environ["A9_SPP"] = str(spp)
        if only: os.environ["A9_ONLY"] = only
        G["OUT"] = OUT
        out = G["render_all"](*objs)
        return out

if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
    run(a[0] if a else "/tmp/a9g", render=len(a) > 1 and a[1] == "render", only=(a[2] if len(a) > 2 else None))
