# ANA MENU KURULUM: Kaynak_Varliklar/AnaMenu/*.png -> /Game/_Project/UI/Menu ; M_A9_Menu_Crt (UI malzemesi: tarama cizgisi + 24 fps film greni)
# Harita, kokpit ve var olan menu varliklari DEGISMEZ. Cikti: Saved/A9_AnaMenu_Kur.json
import unreal, os, json, traceback
PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
LOG = os.path.join(PROJ, "Saved", "A9_AnaMenu_Kur.json"); out = {"hata": [], "doku": []}
eal = unreal.EditorAssetLibrary; mel = unreal.MaterialEditingLibrary; tools = unreal.AssetToolsHelpers.get_asset_tools(); DEST = "/Game/_Project/UI/Menu"
try:
    for ad in ("T_A9_Menu_Ay", "T_A9_Menu_Modul", "T_A9_Menu_Yildiz", "T_A9_Menu_Cubuk"):
        t = unreal.AssetImportTask()
        t.set_editor_property("filename", os.path.join(PROJ, "Kaynak_Varliklar", "AnaMenu", ad + ".png")); t.set_editor_property("destination_path", DEST)
        t.set_editor_property("automated", True); t.set_editor_property("replace_existing", True); t.set_editor_property("save", False)
        tools.import_asset_tasks([t]); x = eal.load_asset(DEST + "/" + ad)
        x.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_BC7 if ad != "T_A9_Menu_Cubuk" else unreal.TextureCompressionSettings.TC_EDITOR_ICON)
        x.set_editor_property("mip_gen_settings", unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS)
        x.set_editor_property("lod_group", unreal.TextureGroup.TEXTUREGROUP_UI); x.set_editor_property("never_stream", True); x.set_editor_property("srgb", True)
        if ad == "T_A9_Menu_Yildiz": x.set_editor_property("address_x", unreal.TextureAddress.TA_WRAP); x.set_editor_property("address_y", unreal.TextureAddress.TA_WRAP)
        eal.save_loaded_asset(x); out["doku"].append([ad, x.blueprint_get_size_x(), x.blueprint_get_size_y()])
    yol = DEST + "/M_A9_Menu_Crt"
    m = eal.load_asset(yol) if eal.does_asset_exist(yol) else tools.create_asset("M_A9_Menu_Crt", DEST, unreal.Material, unreal.MaterialFactoryNew())
    mel.delete_all_material_expressions(m)
    m.set_editor_property("material_domain", unreal.MaterialDomain.MD_UI); m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
    E = lambda c, x, y: mel.create_material_expression(m, c, x, y)
    uv = E(unreal.MaterialExpressionTextureCoordinate, -900, 0); P = {}
    for i, (ad, v) in enumerate((("Kare", 0.0), ("En", 1920.0), ("Boy", 1080.0), ("Gren", 0.05), ("Cizgi", 0.045))):
        s = E(unreal.MaterialExpressionScalarParameter, -900, 120 + i * 90); s.set_editor_property("parameter_name", ad); s.set_editor_property("default_value", v); P[ad] = s
    c = E(unreal.MaterialExpressionCustom, -500, 0)
    # rgb = 0 ya da 1 (karart / aydinlat), a = miktar. Tek gecis, doku okumasi yok.
    c.set_editor_property("code", "float2 px = floor(UV * float2(En, Boy));\nfloat o = max(Boy / 1080.0, 1.0);\nfloat2 g = floor(px / o);\nfloat3 p3 = frac(float3(g.xyx) * float3(0.1031, 0.1030, 0.0973) + Kare * 0.0137);\np3 += dot(p3, p3.yzx + 33.33);\nfloat n = frac((p3.x + p3.y) * p3.z) - 0.5;\nfloat s = 0.5 + 0.5 * sin(px.y / o * 2.0944);\nfloat v = n * Gren - s * Cizgi;\nreturn float4(v > 0 ? 0.55 : 0, v > 0 ? 0.55 : 0, v > 0 ? 0.52 : 0, saturate(abs(v)));")
    c.set_editor_property("output_type", unreal.CustomMaterialOutputType.CMOT_FLOAT4); c.set_editor_property("description", "A9 CRT")
    ins = []
    for ad in ("UV", "Kare", "En", "Boy", "Gren", "Cizgi"):
        ci = unreal.CustomInput(); ci.set_editor_property("input_name", ad); ins.append(ci)
    c.set_editor_property("inputs", ins)
    ok = [mel.connect_material_expressions(uv, "", c, "UV")] + [mel.connect_material_expressions(P[a], "", c, a) for a in P]
    rgb = E(unreal.MaterialExpressionComponentMask, -200, 0); a = E(unreal.MaterialExpressionComponentMask, -200, 150)
    for k, v in (("r", True), ("g", True), ("b", True), ("a", False)): rgb.set_editor_property(k, v)
    for k, v in (("r", False), ("g", False), ("b", False), ("a", True)): a.set_editor_property(k, v)
    ok += [mel.connect_material_expressions(c, "", rgb, ""), mel.connect_material_expressions(c, "", a, ""), mel.connect_material_property(rgb, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR), mel.connect_material_property(a, "", unreal.MaterialProperty.MP_OPACITY)]
    out["baglanti"] = ok
    if not all(ok): out["hata"].append("baglanti eksik")
    mel.recompile_material(m); out["malzeme_kayit"] = eal.save_loaded_asset(m)
except Exception:
    out["hata"].append(traceback.format_exc())
out["bitti"] = True; json.dump(out, open(LOG, "w", encoding="utf-8"), indent=1, default=str); unreal.log("A9_ANAMENU " + json.dumps(out, default=str)[:500])
