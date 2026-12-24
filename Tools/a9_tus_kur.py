# Tuş işaretleri atlası -> /Game/_Project/UI/Menu/T_A9_Tus. Rapor: Saved/A9_TUS_Kur.json
import unreal, json
P = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); R = {"bitti": False, "hata": []}
E = unreal.EditorAssetLibrary
try:
    t = unreal.AssetImportTask(); t.filename = P + "Kaynak_Varliklar/UI/T_A9_Tus.png"; t.destination_path = "/Game/_Project/UI/Menu"; t.destination_name = "T_A9_Tus"; t.automated = True; t.replace_existing = True; t.save = False
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t]); x = E.load_asset("/Game/_Project/UI/Menu/T_A9_Tus")
    for k, v in dict(srgb=True, compression_settings=unreal.TextureCompressionSettings.TC_BC7, lod_group=unreal.TextureGroup.TEXTUREGROUP_UI, mip_gen_settings=unreal.TextureMipGenSettings.TMGS_SIMPLE_AVERAGE, never_stream=True, address_x=unreal.TextureAddress.TA_CLAMP, address_y=unreal.TextureAddress.TA_CLAMP).items(): x.set_editor_property(k, v)
    R["doku"] = [x.blueprint_get_size_x(), x.blueprint_get_size_y(), E.save_loaded_asset(x, False)]
except Exception as e: R["hata"].append(str(e))
R["bitti"] = True
json.dump(R, open(P + "Saved/A9_TUS_Kur.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
