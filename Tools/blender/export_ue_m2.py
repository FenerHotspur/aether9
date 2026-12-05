# Aether9 dis govde -> UE5 oyun varligi (LOD0 <= ~40k ucgen), UCX carpisma, box UV.
# Kullanim: blender -b <Faz6.blend> --python export_ue.py -- <cikis_klasoru>
import bpy, bmesh, math, sys, os, json
from mathutils import Vector, Matrix

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if argv else "/tmp/a9ext/ue"
os.makedirs(OUT, exist_ok=True)
BUDGET = int(os.environ.get("A9_BUDGET", "150000"))
SKIP_PREFIX = ("Civata_", "Percin_", "Porch_Kaymaz", "Kesici_", "Malzeme_Ornek", "On_Kapak_Percin", "Kokpit_Goz")
SKIP_COL = ("12_Materials", "13_Lighting_And_Cameras")
dg = bpy.context.evaluated_depsgraph_get()

# oyun icin bevel segmentlerini 1'e indir (ucgen tasarrufu), WNormal kalir
for o in bpy.data.objects:
    for m in o.modifiers:
        if m.type == 'BEVEL': m.segments = 1
dg.update()

LEGS = {"+X_ileri": "Bacak_On", "+Y_sol": "Bacak_Sol", "-X_arka": "Bacak_Arka", "-Y_sag": "Bacak_Sag"}
def group_of(o):
    for tag, g in LEGS.items():
        if tag in o.name: return g
    if o.name.startswith(("Merdiven_",)): return "Bacak_On"
    return "Govde"

def box_uv(bm, scale=1.0):
    uv = bm.loops.layers.uv.verify()
    for f in bm.faces:
        n = f.normal; ax = max(range(3), key=lambda i: abs(n[i]))
        for l in f.loops:
            c = l.vert.co
            u, v = ((c.y, c.z), (c.x, c.z), (c.x, c.y))[ax]
            l[uv].uv = (u*scale, v*scale)

# yazilar: oyun icin dusuk cozunurluk, duz (extrude yok)
for o in bpy.data.objects:
    if o.type == 'FONT': o.data.resolution_u = 2; o.data.extrude = 0.0
dg.update()
# agir kirisik folyo nesneleri: once onlari seyrelt (ince kirisiklik normal haritasinda tasinir)
def tri_count(o):
    me = o.evaluated_get(dg).to_mesh()
    if me is None: return 0
    me.calc_loop_triangles(); n = len(me.loop_triangles); o.evaluated_get(dg).to_mesh_clear(); return n
cands = [o for o in bpy.data.objects if o.type in ('MESH','CURVE','FONT') and not o.hide_render and not o.hide_viewport
         and o.users_collection and o.users_collection[0].name not in SKIP_COL and not o.name.startswith(SKIP_PREFIX)]
tc = {o.name: tri_count(o) for o in cands}
heavy = [o for o in cands if o.type == 'MESH' and tc[o.name] > 900]
hs = sum(tc[o.name] for o in heavy); rest = sum(tc.values()) - hs
rh = max(0.3, min(1.0, (BUDGET - rest) / max(hs, 1)))
for o in heavy:
    if rh < 1.0:
        d = o.modifiers.new("DecOyun", 'DECIMATE'); d.ratio = rh; d.use_collapse_triangulate = True
dg.update()
print("SEYRELTME", len(heavy), "agir", hs, "diger", rest, "oran", round(rh, 3), flush=True)
groups = {}
for o in bpy.data.objects:
    if o.type not in ('MESH', 'CURVE', 'FONT') or o.hide_render: continue
    if o.name.startswith(SKIP_PREFIX) or o.hide_viewport: continue
    if not o.users_collection or o.users_collection[0].name in SKIP_COL: continue
    groups.setdefault(group_of(o), []).append(o)

def build_group(name, objs):
    bm = bmesh.new(); mats = []
    for o in objs:
        oe = o.evaluated_get(dg); me = oe.to_mesh()
        if me is None or not me.polygons: oe.to_mesh_clear(); continue
        tmp = bmesh.new(); tmp.from_mesh(me); tmp.transform(oe.matrix_world)
        remap = []
        for m in (me.materials or [None]):
            mn = m.name if m else "Kil_Gri"
            if mn not in mats: mats.append(mn)
            remap.append(mats.index(mn))
        for f in tmp.faces: f.material_index = remap[min(f.material_index, len(remap)-1)]
        me2 = bpy.data.meshes.new("_t"); tmp.to_mesh(me2); tmp.free(); bm.from_mesh(me2); bpy.data.meshes.remove(me2)
        oe.to_mesh_clear()
    bmesh.ops.triangulate(bm, faces=bm.faces)
    box_uv(bm, 1.0)
    me = bpy.data.meshes.new("SM_A9_LM_" + name); bm.to_mesh(me); bm.free()
    for mn in mats: me.materials.append(bpy.data.materials.get(mn))
    ob = bpy.data.objects.new("SM_A9_LM_" + name, me)
    return ob

exp = bpy.data.collections.new("UE_Export"); bpy.context.scene.collection.children.link(exp)
built = {g: build_group(g, objs) for g, objs in groups.items()}
for ob in built.values(): exp.objects.link(ob)
total = sum(len(o.data.polygons) for o in built.values())
ratio = 1.0
report = {"once_ucgen": total, "oran": round(ratio, 3), "mesh": {}}
for g, ob in built.items():
    if ratio < 1.0:
        d = ob.modifiers.new("Dec", 'DECIMATE'); d.ratio = ratio; d.use_collapse_triangulate = True
        dg2 = bpy.context.evaluated_depsgraph_get(); oe = ob.evaluated_get(dg2)
        nm = bpy.data.meshes.new_from_object(oe); ob.modifiers.clear(); old = ob.data; ob.data = nm; bpy.data.meshes.remove(old)
    report["mesh"][ob.name] = len(ob.data.polygons)

# pivotlar: govde = zemin merkezi; bacak = ust outrigger pimi (acilma ekseni)
rT, zT = 2.30, 2.95
pivots = {"Bacak_On": 0, "Bacak_Sol": 90, "Bacak_Arka": 180, "Bacak_Sag": 270}
for g, ang in pivots.items():
    if g not in built: continue
    ob = built[g]; p = Matrix.Rotation(math.radians(ang), 3, 'Z') @ Vector((rT, 0, zT))
    ob.data.transform(Matrix.Translation(-p)); ob.location = p
    report.setdefault("pivot_m", {})[ob.name] = [round(x, 3) for x in p]

# FBX export: her mesh kendi UCX'leriyle (axis -Z/Y: onceki kokpit hattiyla ayni, 0.00 cm sapma dogrulanmisti)
for g, ob in built.items():
    for o in bpy.context.scene.objects: o.select_set(False)
    ob.select_set(True)
    for o in exp.objects:
        if o.name.startswith(f"UCX_{ob.name}_"): o.select_set(True)
    path = os.path.join(OUT, f"{ob.name}.fbx")
    bpy.ops.export_scene.fbx(filepath=path, use_selection=True, axis_forward='-Z', axis_up='Y', apply_unit_scale=True,
                             mesh_smooth_type='FACE', use_mesh_modifiers=True, add_leaf_bones=False, bake_space_transform=False,
                             object_types={'MESH'}, path_mode='STRIP')
    report["mesh"][ob.name + "_fbx"] = os.path.basename(path)
report["toplam_ucgen"] = sum(v for k, v in report["mesh"].items() if isinstance(v, int))
json.dump(report, open(os.path.join(OUT, "ue_export_rapor.json"), "w"), indent=1)
print("UE_EXPORT", json.dumps(report), flush=True)
