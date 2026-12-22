# NEFES SESI: Kaynak_Varliklar/08_Ses/SW_A9_Nefes.wav -> /Game/_Project/Audio/A9/SW_A9_Nefes (dongulu). Ozgun sentez (Claude). Cikti: Saved/A9_Nefes_Kur.json
import unreal, os, json, traceback
PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); out = {"hata": []}
try:
    t = unreal.AssetImportTask(); t.set_editor_property("filename", os.path.join(PROJ, "Kaynak_Varliklar", "08_Ses", "SW_A9_Nefes.wav"))
    t.set_editor_property("destination_path", "/Game/_Project/Audio/A9"); t.set_editor_property("automated", True); t.set_editor_property("replace_existing", True); t.set_editor_property("save", False)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
    s = unreal.EditorAssetLibrary.load_asset("/Game/_Project/Audio/A9/SW_A9_Nefes"); s.set_editor_property("looping", True)
    out["kayit"] = unreal.EditorAssetLibrary.save_loaded_asset(s); out["sure"] = s.get_editor_property("duration"); out["dongu"] = s.get_editor_property("looping")
except Exception: out["hata"].append(traceback.format_exc())
json.dump(out, open(os.path.join(PROJ, "Saved", "A9_Nefes_Kur.json"), "w", encoding="utf-8"), indent=1, default=str)
