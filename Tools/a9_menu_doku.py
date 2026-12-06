# Menu dokularini yeniden ice aktarir (secili cubuk + kupa). Cikti: Saved/A9_Menu_Doku.json
import unreal, os, json
PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); SRC = os.path.join(PROJ, "Kaynak_Varliklar", "Menu"); out = []
for fn, dest, ui in [("T_A9_UI_SeciliBar.png", "/Game/_Project/UI/Menu", True), ("T_A9_Kupa.png", "/Game/_Project/Menu", False)]:
    try:
        t = unreal.AssetImportTask(); t.filename = os.path.join(SRC, fn); t.destination_path = dest
        t.automated = True; t.replace_existing = True; t.save = True
        unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t]); out.append(list(t.imported_object_paths))
        if ui:
            tx = unreal.load_asset(dest + "/" + fn[:-4])
            tx.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_EDITOR_ICON)
            tx.set_editor_property("lod_group", unreal.TextureGroup.TEXTUREGROUP_UI)
            tx.set_editor_property("mip_gen_settings", unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS)
            unreal.EditorAssetLibrary.save_loaded_asset(tx)
    except Exception:
        import traceback; out.append(traceback.format_exc())
json.dump(out, open(os.path.join(PROJ, "Saved", "A9_Menu_Doku.json"), "w"), indent=1)
