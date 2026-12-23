# Kariyer dokulari: armalar, rozetler, tulum (Tools/a9_kr_arma.py cizer). Rapor: Saved/A9_KR_Kur.json
import unreal, json, os
P = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); R = {"bitti": False, "hata": [], "doku": []}
E = unreal.EditorAssetLibrary; T = unreal.AssetToolsHelpers.get_asset_tools()
for ad in ("T_KR_Arma", "T_KR_Rozet", "T_KR_Tulum", "T_EK_Portre"):
    try:
        t = unreal.AssetImportTask(); t.filename = P + ("Kaynak_Varliklar/Ekip/" if ad == "T_EK_Portre" else "Kaynak_Varliklar/Kariyer/Dokular/") + ad + ".png"; t.destination_path = "/Game/Aether9/Career/Textures"; t.destination_name = ad; t.automated = True; t.replace_existing = True; t.save = False
        T.import_asset_tasks([t]); x = E.load_asset("/Game/Aether9/Career/Textures/" + ad)
        # Arayuz dokusu: kucultulmus halde temiz gorunsun diye mip'li, akissiz degil; kenar tasmasin diye kelepceli.
        for k, v in dict(srgb=True, compression_settings=unreal.TextureCompressionSettings.TC_GRAYSCALE if ad == "T_EK_Portre" else unreal.TextureCompressionSettings.TC_BC7, lod_group=unreal.TextureGroup.TEXTUREGROUP_UI, mip_gen_settings=unreal.TextureMipGenSettings.TMGS_SIMPLE_AVERAGE, never_stream=True, address_x=unreal.TextureAddress.TA_CLAMP, address_y=unreal.TextureAddress.TA_CLAMP).items(): x.set_editor_property(k, v)
        R["doku"].append([ad, x.blueprint_get_size_x(), x.blueprint_get_size_y(), E.save_loaded_asset(x, False)])
    except Exception as e: R["hata"].append(ad + ": " + str(e))
R["bitti"] = True
json.dump(R, open(P + "Saved/A9_KR_Kur.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
