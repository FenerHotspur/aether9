# Kupa meshini yeniden ice aktarir ve kutusunu yazar (Saved/A9_Kupa_Kutu.json)
import unreal, os
PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
EAL = unreal.EditorAssetLibrary; out = []
try:
    t = unreal.AssetImportTask(); t.filename = os.path.join(PROJ, "Kaynak_Varliklar", "Menu", "SM_A9_Kupa.obj")
    t.destination_path = "/Game/_Project/Menu"; t.destination_name = "SM_A9_Kupa"; t.automated = True; t.replace_existing = True; t.save = True
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t]); out.append(list(t.imported_object_paths))
    sm = unreal.load_asset("/Game/_Project/Menu/SM_A9_Kupa"); b = sm.get_bounding_box(); out.append([b.min.x, b.min.y, b.min.z, b.max.x, b.max.y, b.max.z])
except Exception as e:
    import traceback; out.append(traceback.format_exc())
open(os.path.join(PROJ, "Saved", "A9_Kupa_Kutu.json"), "w").write(repr(out))
