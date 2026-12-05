# Demo icin DSKY govdesinin EL hanesiz surumunu (SM_A9_K_K04_DSKY_Demo) ice aktar ve v3 kokpit malzemelerini ata. Harita degistirmez.
import unreal, os, json
PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
SRC = os.path.join(PROJ, "Kaynak_Varliklar", "Blender", "Aether9_Kokpit", "UE", "SM_A9_K_K04_DSKY_Demo.fbx")
DST = "/Game/_Project/Cockpit/v3"; MATP = DST + "/Malzeme"
ui = unreal.FbxImportUI(); ui.import_mesh = True; ui.import_as_skeletal = False; ui.import_materials = False; ui.import_textures = False
ui.mesh_type_to_import = unreal.FBXImportType.FBXIT_STATIC_MESH
sd = ui.static_mesh_import_data; sd.combine_meshes = True; sd.auto_generate_collision = False; sd.generate_lightmap_u_vs = True
sd.normal_import_method = unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS; sd.transform_vertex_to_absolute = True
t = unreal.AssetImportTask(); t.filename = SRC; t.destination_path = DST; t.automated = True; t.save = True; t.replace_existing = True; t.options = ui
unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
out = {"aktarilan": list(t.imported_object_paths), "eksik": []}
for p in t.imported_object_paths:
    sm = unreal.load_asset(p)
    if not isinstance(sm, unreal.StaticMesh): continue
    mats = list(sm.static_materials)
    for i, s in enumerate(mats):
        base = str(s.material_slot_name).split(".")[0]; mp = f"{MATP}/MI_A9_{base}"
        if unreal.EditorAssetLibrary.does_asset_exist(mp): s.set_editor_property("material_interface", unreal.load_asset(mp)); mats[i] = s
        else: out["eksik"].append(base)
    sm.set_editor_property("static_materials", mats); unreal.EditorAssetLibrary.save_loaded_asset(sm)
json.dump(out, open(os.path.join(PROJ, "Saved", "A9_Demo_IceAktar.json"), "w"), indent=1)
