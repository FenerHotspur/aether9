# Aether9 kokpit v3 -> UE5: statik gruplar (koleksiyon basina birlesik) + etkilesim parcalari (pivotta, ayri).
# Kullanim (bpy): run(blend, out) -> out/SM_A9_K_*.fbx, out/Etkilesim/SM_A9_KE_*.fbx (tek FBX, ayri dugumler), out/etkilesim_ue.json
import bpy, bmesh, os, json, math
from mathutils import Vector, Matrix

def box_uv(bm, scale=4.0):
    uv = bm.loops.layers.uv.verify()
    for f in bm.faces:
        n = f.normal; ax = max(range(3), key=lambda i: abs(n[i]))
        for l in f.loops:
            c = l.vert.co; u, v = ((c.y, c.z), (c.x, c.z), (c.x, c.y))[ax]; l[uv].uv = (u*scale, v*scale)

def to_mesh_world(o, dg):
    oe = o.evaluated_get(dg); me = oe.to_mesh()
    if me is None: return None, []
    bm = bmesh.new(); bm.from_mesh(me); bm.transform(oe.matrix_world)
    mats = [m.name if m else "Kil_Gri" for m in (me.materials or [None])]
    oe.to_mesh_clear(); return bm, mats

def run(blend, out):
    os.makedirs(os.path.join(out, "Etkilesim"), exist_ok=True)
    if bpy.data.filepath != blend: bpy.ops.wm.open_mainfile(filepath=blend)
    man = json.load(open(os.path.join(os.path.dirname(blend), "kokpit_etkilesim_manifestosu.json")))
    ids = {m["id"]: m for m in man}
    for o in bpy.data.objects:
        if o.type == 'FONT': o.data.resolution_u = 2
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    root = bpy.data.collections["11_Cockpit_Architecture"]
    exp = bpy.data.collections.new("UE_Kokpit"); bpy.context.scene.collection.children.link(exp)
    statics, inter, rep = [], [], {"statik": {}, "etkilesim": 0}
    # Demo surumu: oyunun canli DSKY ekrani (CockpitDSKYDisplay) bu sabit EL hanelerinin yerine gecer
    DEMO_HARIC = {"K04_DSKY": ("DSKY_PROG_", "DSKY_VERB_", "DSKY_NOUN_", "DSKY_R1_", "DSKY_R2_", "DSKY_R3_", "_DSKY_ayrac", "DSKY_Etiket_", "DSKY_COMP_ACTY", "_DSKY_COMP_ACTY")}
    jobs = [(c, None) for c in list(root.children)] + [(root.children.get(k), v) for k, v in DEMO_HARIC.items() if root.children.get(k)]
    for c, haric in jobs:
        if c.name in ("K00_Kesiciler", "K14_Kameralar"): continue
        bm_all = bmesh.new(); mats = []
        for o in list(c.all_objects):
            if o.type not in ('MESH', 'CURVE', 'FONT') or o.hide_render: continue
            if haric and (o.name.startswith(haric) or o.name in ids): continue
            if o.name in ids:   # etkilesim parcasi: ayri, pivot orijinde
                bm, ms = to_mesh_world(o, dg)
                if bm is None: continue
                pv = Vector(ids[o.name]["pivot"]); bm.transform(Matrix.Translation(-pv))
                bmesh.ops.triangulate(bm, faces=bm.faces); box_uv(bm)
                me = bpy.data.meshes.new("SM_A9_KE_" + o.name); bm.to_mesh(me); bm.free()
                for mn in ms: me.materials.append(bpy.data.materials.get(mn))
                ob = bpy.data.objects.new("SM_A9_KE_" + o.name, me); exp.objects.link(ob); ob.location = pv
                inter.append(ob); continue
            bm, ms = to_mesh_world(o, dg)
            if bm is None: continue
            remap = []
            for mn in ms:
                if mn not in mats: mats.append(mn)
                remap.append(mats.index(mn))
            for f in bm.faces: f.material_index = remap[min(f.material_index, len(remap)-1)]
            m2 = bpy.data.meshes.new("_t"); bm.to_mesh(m2); bm.free(); bm_all.from_mesh(m2); bpy.data.meshes.remove(m2)
        if not bm_all.faces: bm_all.free(); continue
        bmesh.ops.triangulate(bm_all, faces=bm_all.faces); box_uv(bm_all)
        nm = "SM_A9_K_" + c.name + ("_Demo" if haric else "")
        me = bpy.data.meshes.new(nm); bm_all.to_mesh(me); bm_all.free()
        for mn in mats: me.materials.append(bpy.data.materials.get(mn))
        ob = bpy.data.objects.new(nm, me); exp.objects.link(ob); statics.append(ob)
        rep["statik"][nm] = len(me.polygons)
    def fbx(objs, path):
        for o in bpy.context.scene.objects: o.select_set(False)
        for o in objs: o.select_set(True)
        bpy.ops.export_scene.fbx(filepath=path, use_selection=True, axis_forward='-Z', axis_up='Y', apply_unit_scale=True,
                                 mesh_smooth_type='FACE', add_leaf_bones=False, object_types={'MESH'}, path_mode='STRIP', bake_space_transform=False)
    for o in statics: fbx([o], os.path.join(out, o.name + ".fbx"))
    fbx(inter, os.path.join(out, "Etkilesim", "SM_A9_KE_Tumu.fbx"))
    # UE koordinatlari (cm, Y ayna) ile etkilesim listesi
    ue = []
    for o in inter:
        m = ids[o.name.replace("SM_A9_KE_", "")]; p = m["pivot"]; e = m["eksen"]
        ue.append({"mesh": o.name, "id": m["id"], "tur": m["tur"], "konum_cm": [p[0]*100, -p[1]*100, p[2]*100], "eksen": [e[0], -e[1], e[2]],
                   "kurgu": m.get("kurgu", False), "etiket": m.get("etiket", ""), "durum": m.get("durum", "")})
    # parca olmayan (birlesik geometride kalan) noktalar: devre kesiciler vb. -> sadece konum
    noktalar = [{"id": m["id"], "tur": m["tur"], "konum_cm": [m["pivot"][0]*100, -m["pivot"][1]*100, m["pivot"][2]*100], "durum": m.get("durum", "")}
                for m in man if ("SM_A9_KE_" + m["id"]) not in [o.name for o in inter]]
    json.dump({"parcalar": ue, "noktalar": noktalar}, open(os.path.join(out, "etkilesim_ue.json"), "w"), indent=1, ensure_ascii=False)
    rep["etkilesim"] = len(ue); rep["nokta"] = len(noktalar); rep["toplam_ucgen"] = sum(rep["statik"].values()) + sum(len(o.data.polygons) for o in inter)
    json.dump(rep, open(os.path.join(out, "export_rapor.json"), "w"), indent=1)
    print("KOKPIT_EXPORT", json.dumps(rep)[:1500], flush=True)
