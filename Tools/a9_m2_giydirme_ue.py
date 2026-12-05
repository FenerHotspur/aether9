# Aether9 M2 - dis govde giydirmesi UE5'e: dokular, ana PBR malzeme, malzeme ornekleri, mesh yeniden import,
# carpisma, test haritasi (A9_Dis_Test) kameralari ve sirali ekran goruntuleri. L_Test'e DOKUNMAZ.
import unreal, os, json, glob

PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
SRC = os.path.join(PROJ, "Kaynak_Varliklar", "Blender", "Aether9_Dis", "UE_M2")
DST = "/Game/_Project/Exterior/LM"
TEX = DST + "/Dokular"
MAT = DST + "/Malzeme"
MAP = "/Game/_Project/Maps/A9_Dis_Test"
LOG = os.path.join(PROJ, "Saved", "A9_M2_Giydirme.json")
rep = {"hata": [], "mesh": {}, "mi": []}
at = unreal.AssetToolsHelpers.get_asset_tools()
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary

# ---------------------------------------------------------------- 1) dokular
def imp(files, dest):
    ts = []
    for f in files:
        t = unreal.AssetImportTask(); t.filename = f; t.destination_path = dest; t.automated = True; t.save = True; t.replace_existing = True
        ts.append(t)
    at.import_asset_tasks(ts)
    return ts
imp(sorted(glob.glob(os.path.join(SRC, "Dokular", "*.png"))), TEX)
T = {}
for n in ("T_A9_MLI_N", "T_A9_MLI_M", "T_A9_Alu_N", "T_A9_Alu_M"):
    tx = unreal.load_asset(f"{TEX}/{n}")
    if not tx: rep["hata"].append("doku yok " + n); continue
    if n.endswith("_N"):
        tx.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_NORMALMAP)
        tx.set_editor_property("srgb", False)
    else:
        tx.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_MASKS)
        tx.set_editor_property("srgb", False)
    eal.save_loaded_asset(tx); T[n] = tx

# ---------------------------------------------------------------- 2) ana malzeme M_A9_Dis_PBR
mpath = f"{MAT}/M_A9_Dis_PBR"
if eal.does_asset_exist(mpath): eal.delete_asset(mpath)
mat = at.create_asset("M_A9_Dis_PBR", MAT, unreal.Material, unreal.MaterialFactoryNew())
def E(cls, x, y): return mel.create_material_expression(mat, cls, x, y)
def P(cls, name, x, y, val=None):
    e = E(cls, x, y); e.set_editor_property("parameter_name", name)
    if val is not None: e.set_editor_property("default_value", val)
    return e
def L(a, ao, b, bi): mel.connect_material_expressions(a, ao, b, bi)
tc = E(unreal.MaterialExpressionTextureCoordinate, -1600, 0)
til = P(unreal.MaterialExpressionScalarParameter, "Tiling", -1600, 120, 1.5)
uv = E(unreal.MaterialExpressionMultiply, -1400, 40); L(tc, "", uv, "A"); L(til, "", uv, "B")
nt = E(unreal.MaterialExpressionTextureSampleParameter2D, -1150, 300); nt.set_editor_property("parameter_name", "NormalTex")
nt.set_editor_property("texture", T.get("T_A9_MLI_N")); nt.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL); L(uv, "", nt, "UVs")
mt = E(unreal.MaterialExpressionTextureSampleParameter2D, -1150, -200); mt.set_editor_property("parameter_name", "MaskTex")
mt.set_editor_property("texture", T.get("T_A9_MLI_M")); mt.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR); L(uv, "", mt, "UVs")
# normal siddeti: lerp((0,0,1), N, Strength)
up = E(unreal.MaterialExpressionConstant3Vector, -900, 420); up.set_editor_property("constant", unreal.LinearColor(0, 0, 1, 1))
ns = P(unreal.MaterialExpressionScalarParameter, "NormalStrength", -900, 520, 1.0)
nl = E(unreal.MaterialExpressionLinearInterpolate, -650, 380); L(up, "", nl, "A"); L(nt, "RGB", nl, "B"); L(ns, "", nl, "Alpha")
nn = E(unreal.MaterialExpressionNormalize, -450, 380); L(nl, "", nn, "VectorInput")
mel.connect_material_property(nn, "", unreal.MaterialProperty.MP_NORMAL)
# renk: lerp(A, B, mask.B) * lerp(1, mask.G, Cavity)
ca = P(unreal.MaterialExpressionVectorParameter, "ColorA", -900, -450); ca.set_editor_property("default_value", unreal.LinearColor(1.0, 0.66, 0.26, 1))
cb = P(unreal.MaterialExpressionVectorParameter, "ColorB", -900, -300); cb.set_editor_property("default_value", unreal.LinearColor(0.78, 0.42, 0.10, 1))
cl = E(unreal.MaterialExpressionLinearInterpolate, -650, -380); L(ca, "", cl, "A"); L(cb, "", cl, "B"); L(mt, "B", cl, "Alpha")
one = E(unreal.MaterialExpressionConstant, -900, -120); one.set_editor_property("r", 1.0)
cav = P(unreal.MaterialExpressionScalarParameter, "Cavity", -900, -40, 0.5)
cvl = E(unreal.MaterialExpressionLinearInterpolate, -650, -120); L(one, "", cvl, "A"); L(mt, "G", cvl, "B"); L(cav, "", cvl, "Alpha")
bc = E(unreal.MaterialExpressionMultiply, -400, -300); L(cl, "", bc, "A"); L(cvl, "", bc, "B")
mel.connect_material_property(bc, "", unreal.MaterialProperty.MP_BASE_COLOR)
# puruzluluk: lerp(min, max, mask.R)
rmn = P(unreal.MaterialExpressionScalarParameter, "RoughMin", -900, 100, 0.12)
rmx = P(unreal.MaterialExpressionScalarParameter, "RoughMax", -900, 180, 0.32)
rl = E(unreal.MaterialExpressionLinearInterpolate, -650, 120); L(rmn, "", rl, "A"); L(rmx, "", rl, "B"); L(mt, "R", rl, "Alpha")
mel.connect_material_property(rl, "", unreal.MaterialProperty.MP_ROUGHNESS)
met = P(unreal.MaterialExpressionScalarParameter, "Metallic", -650, 250, 1.0)
mel.connect_material_property(met, "", unreal.MaterialProperty.MP_METALLIC)
mel.recompile_material(mat); eal.save_loaded_asset(mat)

# ---------------------------------------------------------------- 3) malzeme ornekleri (slot adi -> parametreler)
#           doku, ColorA, ColorB, metal, rmin, rmax, tiling, normal, kavite
S = {
 "MLI_Altin_Kapton":        ("mli", (1.00,0.66,0.26), (0.78,0.42,0.10), 1.00, 0.12, 0.32, 1.4, 1.0, 0.50),
 "MLI_Kapton_Amber":        ("mli", (0.70,0.33,0.08), (0.45,0.18,0.04), 0.90, 0.15, 0.35, 1.4, 1.0, 0.50),
 "MLI_Gumus_Folyo":         ("mli", (0.92,0.92,0.94), (0.75,0.76,0.80), 1.00, 0.10, 0.28, 1.4, 1.0, 0.40),
 "MLI_Siyah_HFilm":         ("mli", (0.030,0.030,0.035), (0.015,0.015,0.020), 0.25, 0.35, 0.55, 1.6, 0.8, 0.30),
 "MLI_Dikis_Bandi":         ("mli", (0.70,0.58,0.30), (0.60,0.50,0.25), 0.70, 0.35, 0.50, 3.0, 0.3, 0.20),
 "Havacilik_Aluminyumu_Mat":("alu", (0.62,0.63,0.64), (0.55,0.56,0.58), 0.85, 0.38, 0.55, 2.0, 0.6, 0.15),
 "Dikme_Aluminyum_Asinmis": ("alu", (0.60,0.60,0.58), (0.50,0.49,0.46), 0.90, 0.32, 0.55, 3.0, 0.7, 0.20),
 "Yapisal_Metal_Koyu":      ("alu", (0.10,0.10,0.11), (0.06,0.06,0.07), 0.90, 0.32, 0.50, 3.0, 0.7, 0.10),
 "Krom_Piston_Ic_Silindir": ("alu", (0.92,0.92,0.92), (0.85,0.85,0.85), 1.00, 0.05, 0.14, 4.0, 0.25, 0.0),
 "Termal_Boya_Siyah":       ("alu", (0.035,0.035,0.035), (0.05,0.05,0.048), 0.0, 0.65, 0.80, 2.0, 0.3, 0.10),
 "Bakelit_Kahve":           ("alu", (0.07,0.035,0.02), (0.035,0.02,0.015), 0.0, 0.45, 0.60, 4.0, 0.2, 0.0),
 "Nozul_Niyobyum_Isinmis":  ("alu", (0.20,0.19,0.18), (0.30,0.22,0.16), 0.85, 0.35, 0.50, 2.0, 0.4, 0.10),
 "Kablo_Kilifi":            ("alu", (0.05,0.05,0.045), (0.04,0.04,0.04), 0.0, 0.55, 0.70, 6.0, 0.2, 0.0),
 "Kimlik_Plakasi_Eloksal":  ("alu", (0.50,0.50,0.52), (0.45,0.45,0.47), 0.90, 0.30, 0.45, 3.0, 0.4, 0.0),
 "Isaret_Boyasi_Beyaz":     ("alu", (0.80,0.80,0.78), (0.76,0.76,0.74), 0.0, 0.55, 0.65, 3.0, 0.2, 0.0),
 "Isaret_Boyasi_Siyah":     ("alu", (0.02,0.02,0.02), (0.03,0.03,0.03), 0.0, 0.50, 0.60, 3.0, 0.2, 0.0),
 "Ucus_Oncesi_Etiketi_Kirmizi": ("alu", (0.55,0.03,0.02), (0.45,0.02,0.02), 0.0, 0.65, 0.75, 3.0, 0.2, 0.0),
 "Uyari_Seridi_Sari":       ("alu", (0.85,0.62,0.05), (0.80,0.58,0.05), 0.0, 0.45, 0.55, 3.0, 0.2, 0.0),
}
MI = {}
for slot, (tx, a, b, me, r0, r1, tl, nstr, cv) in S.items():
    name = "MI_A9_" + slot
    path = f"{MAT}/{name}"
    mi = unreal.load_asset(path) if eal.does_asset_exist(path) else at.create_asset(name, MAT, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    mel.set_material_instance_parent(mi, mat)
    mel.set_material_instance_texture_parameter_value(mi, "NormalTex", T["T_A9_MLI_N" if tx == "mli" else "T_A9_Alu_N"])
    mel.set_material_instance_texture_parameter_value(mi, "MaskTex", T["T_A9_MLI_M" if tx == "mli" else "T_A9_Alu_M"])
    mel.set_material_instance_vector_parameter_value(mi, "ColorA", unreal.LinearColor(*a, 1))
    mel.set_material_instance_vector_parameter_value(mi, "ColorB", unreal.LinearColor(*b, 1))
    for k, v in (("Metallic", me), ("RoughMin", r0), ("RoughMax", r1), ("Tiling", tl), ("NormalStrength", nstr), ("Cavity", cv)):
        mel.set_material_instance_scalar_parameter_value(mi, k, v)
    mel.update_material_instance(mi); eal.save_loaded_asset(mi); MI[slot] = mi; rep["mi"].append(name)

# ---------------------------------------------------------------- 4) mesh yeniden import (ayni adlar -> sahnedeki aktorler guncellenir)
tasks = []
for f in sorted(glob.glob(os.path.join(SRC, "*.fbx"))):
    ui = unreal.FbxImportUI()
    ui.import_mesh = True; ui.import_as_skeletal = False; ui.import_materials = True; ui.import_textures = False
    ui.import_animations = False; ui.mesh_type_to_import = unreal.FBXImportType.FBXIT_STATIC_MESH
    sd = ui.static_mesh_import_data
    sd.combine_meshes = True; sd.auto_generate_collision = False; sd.generate_lightmap_u_vs = True
    sd.normal_import_method = unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS
    try: sd.build_nanite = False
    except Exception: pass
    t = unreal.AssetImportTask(); t.filename = f; t.destination_path = DST; t.automated = True; t.save = True; t.replace_existing = True; t.options = ui
    tasks.append(t)
at.import_asset_tasks(tasks)
HULL = {"SM_A9_LM_Govde": 8}
for t in tasks:
    for p in t.imported_object_paths:
        sm = unreal.load_asset(p)
        if not isinstance(sm, unreal.StaticMesh): continue
        n = sm.get_name(); miss = []
        for i, m in enumerate(sm.static_materials):
            sn = str(m.material_slot_name)
            base = sn.split(".")[0]
            if base in MI: sm.set_material(i, MI[base])
            elif base != "Pencere_Cami_Kaplamali": miss.append(sn)
        unreal.EditorStaticMeshLibrary.remove_collisions(sm)
        unreal.EditorStaticMeshLibrary.set_convex_decomposition_collisions(sm, HULL.get(n, 6), 16, 100000)
        # otomatik LOD (RX 560X): LOD1 %50, LOD2 %25
        try:
            opt = unreal.EditorScriptingMeshReductionOptions()
            s1 = unreal.EditorScriptingMeshReductionSettings(); s1.percent_triangles = 0.5; s1.screen_size = 0.35
            s2 = unreal.EditorScriptingMeshReductionSettings(); s2.percent_triangles = 0.25; s2.screen_size = 0.15
            s0 = unreal.EditorScriptingMeshReductionSettings(); s0.percent_triangles = 1.0; s0.screen_size = 1.0
            opt.reduction_settings = [s0, s1, s2]; opt.auto_compute_lod_screen_size = False
            unreal.EditorStaticMeshLibrary.set_lods(sm, opt)
        except Exception as e:
            rep["hata"].append("LOD " + n + " " + str(e)[:80])
        eal.save_loaded_asset(sm)
        b = sm.get_bounding_box()
        rep["mesh"][n] = {"ucgen_lod0": unreal.EditorStaticMeshLibrary.get_number_verts(sm, 0), "lod": unreal.EditorStaticMeshLibrary.get_lod_count(sm),
                          "konveks": unreal.EditorStaticMeshLibrary.get_convex_collision_count(sm), "eksik_mi": miss,
                          "yukseklik_cm": round(b.max.z - b.min.z, 1)}

# ---------------------------------------------------------------- 5) test haritasi: isik + kameralar + sirali goruntu
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
cur = world.get_outer().get_path_name() if world else ""
if "A9_Dis_Test" not in cur:
    dirty = [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
    if dirty: rep["hata"].append("kaydedilmemis harita var, test haritasi acilmadi: " + ",".join(dirty))
    else: les.load_level(MAP)
acts = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
for lab, a in acts.items():
    if lab.startswith("A9_A9_LM"): a.set_actor_location(unreal.Vector(0, 0, 0), False, False)
gun = acts.get("Test_Gunes")
if gun:
    gun.set_actor_rotation(unreal.Rotator(roll=0, pitch=-24, yaw=118), False)
    lc = gun.light_component; lc.set_intensity(10.0)
    try: lc.set_editor_property("light_source_angle", 0.53)
    except Exception: pass
sky = acts.get("Test_Dolgu")
if sky: sky.light_component.set_intensity(0.25)
# ay regoliti malzemesi varsa zemine
ar = unreal.AssetRegistryHelpers.get_asset_registry()
zemin_m = None
for d in ar.get_assets_by_path("/Game/_Project", recursive=True):
    nm = str(d.asset_name).lower()
    if ("regolit" in nm or "ay_yuzey" in nm or "moon" in nm or "lunar" in nm) and str(d.asset_class_path.asset_name) in ("Material", "MaterialInstanceConstant"):
        zemin_m = d.get_asset(); break
if zemin_m and acts.get("Test_Zemin"):
    acts["Test_Zemin"].static_mesh_component.set_material(0, zemin_m); rep["zemin_malzeme"] = zemin_m.get_path_name()
CAMS = [("UE_01_On", (1400, 0, 340), (0, 0, 340), 50), ("UE_02_Yan", (0, -1400, 340), (0, 0, 340), 50),
        ("UE_03_Arka", (-1400, 0, 340), (0, 0, 340), 50), ("UE_04_Ust", (0, 1, 2200), (0, 0, 0), 40),
        ("UE_05_Takim_Yakin", (240, -640, 90), (20, -360, 115), 60), ("UE_06_Altin_Yakin", (355, 175, 235), (200, 55, 255), 40),
        ("UE_07_Hero", (980, -740, 175), (20, -20, 305), 55)]
cam_actors = []
for nm, p, tg, fov in CAMS:
    a = acts.get("Kamera_" + nm) or eas.spawn_actor_from_class(unreal.CameraActor, unreal.Vector(*p), unreal.Rotator(0, 0, 0))
    a.set_actor_label("Kamera_" + nm); a.set_actor_location(unreal.Vector(*p), False, False)
    rot = unreal.MathLibrary.find_look_at_rotation(unreal.Vector(*p), unreal.Vector(*tg)); a.set_actor_rotation(rot, False)
    a.camera_component.set_editor_property("field_of_view", float(fov))
    cam_actors.append((nm, a))
les.save_current_level()
json.dump(rep, open(LOG, "w"), indent=1, ensure_ascii=False)
unreal.log("A9_M2 " + json.dumps(rep, ensure_ascii=False)[:3000])

# sirali ekran goruntusu (her biri ayri karelerde)
state = {"i": 0, "f": 0}
def _tick(dt):
    state["f"] += 1
    if state["f"] < 40: return
    state["f"] = 0
    if state["i"] >= len(cam_actors):
        unreal.unregister_slate_post_tick_callback(state["h"]); unreal.log("A9_M2_GORUNTU_BITTI"); return
    nm, a = cam_actors[state["i"]]
    unreal.AutomationLibrary.take_high_res_screenshot(1920, 1080, f"A9_M2_{nm}.png", a)
    state["i"] += 1
state["h"] = unreal.register_slate_post_tick_callback(_tick)
