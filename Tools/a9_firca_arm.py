# T_A9_LM_Firca_ARM yeniden içe aktarma (metaliklik 0.12: antrasit boya dielektrik; çipler çıplak metal). Çıktı: FircaArmLog.txt
import os, unreal
PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
eal = unreal.EditorAssetLibrary; tools = unreal.AssetToolsHelpers.get_asset_tools()
src = os.path.join(PROJ, "Kaynak_Varliklar", "07_Dokular", "LM", "T_Firca_ARM.png")
t = unreal.AssetImportTask()
for k, v in (("filename", src), ("destination_path", "/Game/_Project/Art/Cockpit/Dokular/LM"), ("destination_name", "T_A9_LM_Firca_ARM"),
             ("automated", True), ("replace_existing", True), ("save", False)):
    t.set_editor_property(k, v)
tools.import_asset_tasks([t])
tex = eal.load_asset("/Game/_Project/Art/Cockpit/Dokular/LM/T_A9_LM_Firca_ARM")
tex.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_MASKS); tex.set_editor_property("srgb", False)
tex.set_editor_property("max_texture_size", 2048); eal.save_loaded_asset(tex)
open(os.path.join(PROJ, "FircaArmLog.txt"), "w", encoding="utf-8").write("ARM yeniden alındı\nBITTI\n")
