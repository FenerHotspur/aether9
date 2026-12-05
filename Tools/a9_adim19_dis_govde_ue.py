# Aether9 - Adim 19: Blender dis govde (Apollo LM tabanli) UE5 import + test.
# Ana haritaya DOKUNMAZ: ayri test haritasi /Game/_Project/Maps/A9_Dis_Test kurar, ekran goruntusu ister.
# Geri donus: a9_adim19_geri.py (orijinal haritayi yeniden acar).
import unreal, os, json, glob

PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
SRC = os.path.join(PROJ, "Kaynak_Varliklar", "Blender", "Aether9_Dis", "UE")
DST = "/Game/_Project/Exterior/LM"
MAP = "/Game/_Project/Maps/A9_Dis_Test"
LOG = os.path.join(PROJ, "Saved", "A9_Dis_UE_Test.json")
rep = {"src": SRC, "mesh": {}, "hata": []}

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
world = ues.get_editor_world()
rep["orijinal_harita"] = world.get_outer().get_path_name() if world else None
json.dump({"harita": rep["orijinal_harita"]}, open(os.path.join(PROJ, "Saved", "A9_Dis_OrijinalHarita.json"), "w"))

# ---- 1) FBX import (Nanite kapali, kendi UCX carpismasi, normal korunur)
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
    t = unreal.AssetImportTask()
    t.filename = f; t.destination_path = DST; t.automated = True; t.save = True; t.replace_existing = True; t.options = ui
    tasks.append(t)
unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks(tasks)

# ---- 2) dogrulama: olcu, ucgen, carpisma, nanite
meshes = {}
for t in tasks:
    for p in t.imported_object_paths:
        a = unreal.load_asset(p)
        if isinstance(a, unreal.StaticMesh):
            meshes[a.get_name()] = a
            b = a.get_bounding_box()
            info = {"min_cm": [round(b.min.x,1), round(b.min.y,1), round(b.min.z,1)],
                    "max_cm": [round(b.max.x,1), round(b.max.y,1), round(b.max.z,1)],
                    "ucgen": unreal.EditorStaticMeshLibrary.get_number_verts(a, 0),
                    "ucx": unreal.EditorStaticMeshLibrary.get_convex_collision_count(a),
                    "malzeme": [str(m.material_slot_name) for m in a.static_materials]}
            try: info["nanite"] = a.get_editor_property("nanite_settings").enabled
            except Exception: pass
            rep["mesh"][a.get_name()] = info
if not meshes: rep["hata"].append("mesh import edilemedi")

# proje firca MI'lari varsa aluminyum / koyu metal yuvalarina ata
ar = unreal.AssetRegistryHelpers.get_asset_registry()
def find_mi(key):
    for d in ar.get_assets_by_path("/Game", recursive=True):
        n = str(d.asset_name)
        if key.lower() in n.lower() and str(d.asset_class_path.asset_name) == "MaterialInstanceConstant": return d.get_asset()
    return None
mi_alu, mi_koyu = find_mi("PaintedAluminum"), find_mi("DarkSteel")
for a in meshes.values():
    for i, m in enumerate(a.static_materials):
        sn = str(m.material_slot_name)
        if mi_alu and sn.startswith(("Havacilik_Aluminyumu", "Dikme_Aluminyum")): a.set_material(i, mi_alu)
        if mi_koyu and sn.startswith("Yapisal_Metal_Koyu"): a.set_material(i, mi_koyu)
    unreal.EditorAssetLibrary.save_loaded_asset(a)
rep["firca_mi"] = [bool(mi_alu), bool(mi_koyu)]

# ---- 3) test haritasi (ana harita kirli ise acilmaz -> kullanici verisi korunur)
dirty = [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
rep["kirli_harita"] = dirty
if not dirty and meshes:
    if unreal.EditorAssetLibrary.does_asset_exist(MAP): les.load_level(MAP)
    else: les.new_level(MAP)
    for a in eas.get_all_level_actors(): eas.destroy_actor(a)
    PIV = {"SM_A9_LM_Bacak_On": (230, 0, 295), "SM_A9_LM_Bacak_Sol": (0, -230, 295),
           "SM_A9_LM_Bacak_Arka": (-230, 0, 295), "SM_A9_LM_Bacak_Sag": (0, 230, 295)}
    for n, m in meshes.items():
        p = PIV.get(n, (0, 0, 0))
        ac = eas.spawn_actor_from_object(m, unreal.Vector(*p), unreal.Rotator(0, 0, 0))
        ac.set_actor_label(n.replace("SM_", "A9_"))
    zemin = eas.spawn_actor_from_object(unreal.load_asset("/Engine/BasicShapes/Plane"), unreal.Vector(0, 0, -1), unreal.Rotator(0, 0, 0))
    zemin.set_actor_scale3d(unreal.Vector(80, 80, 1)); zemin.set_actor_label("Test_Zemin")
    gun = eas.spawn_actor_from_class(unreal.DirectionalLight, unreal.Vector(0, 0, 800), unreal.Rotator(roll=0, pitch=-22, yaw=-110))
    gun.light_component.set_intensity(8.0); gun.set_actor_label("Test_Gunes")
    sky = eas.spawn_actor_from_class(unreal.SkyLight, unreal.Vector(0, 0, 600), unreal.Rotator(0, 0, 0))
    sky.light_component.set_intensity(0.35); sky.set_actor_label("Test_Dolgu")
    cam = eas.spawn_actor_from_class(unreal.CameraActor, unreal.Vector(980, -740, 175), unreal.Rotator(roll=0, pitch=6, yaw=143))
    cam.set_actor_label("Test_Kamera_Hero")
    cam.camera_component.set_editor_property("field_of_view", 55.0)
    les.save_current_level()
    unreal.AutomationLibrary.take_high_res_screenshot(1920, 1080, "A9_Dis_UE_Test.png", cam)
    rep["test_haritasi"] = MAP
else:
    rep["hata"].append("ana harita kaydedilmemis degisiklik iceriyor; test haritasi acilmadi" if dirty else "")
json.dump(rep, open(LOG, "w"), indent=1)
unreal.log("A9_DIS_UE " + json.dumps(rep))
