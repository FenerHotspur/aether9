# Ana menu varliklari: UI dokulari (/Game/_Project/UI/Menu), dunya/kupa/pano dokulari + kupa meshi + malzemeler (/Game/_Project/Menu).
# Kaynak: Kaynak_Varliklar/Menu (Tools disinda uretildi: PIL + OBJ). Cikti: Saved/A9_Menu_Kur.json
import unreal, os, json
PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); SRC = os.path.join(PROJ, "Kaynak_Varliklar", "Menu")
LOG = os.path.join(PROJ, "Saved", "A9_Menu_Kur.json"); out = {"hata": [], "varlik": []}
AT = unreal.AssetToolsHelpers.get_asset_tools(); MEL = unreal.MaterialEditingLibrary; EAL = unreal.EditorAssetLibrary
UI_DIR = "/Game/_Project/UI/Menu"; W_DIR = "/Game/_Project/Menu"
UI_TEX = ["T_A9_UI_SeciliBar", "T_A9_UI_Yay", "T_A9_UI_Yildiz", "T_A9_UI_Cizgi", "T_A9_UI_Ayrac", "T_A9_UI_Ucgen", "T_A9_UI_Vinyet", "T_A9_UI_Tarama"]
W_TEX = ["T_A9_Dunya", "T_A9_KontrolListesi", "T_A9_Kupa", "T_A9_Pano", "T_A9_Beyaz"]
def imp(fn, dest):
    t = unreal.AssetImportTask(); t.filename = os.path.join(SRC, fn); t.destination_path = dest
    t.automated = True; t.replace_existing = True; t.save = True
    AT.import_asset_tasks([t]); return list(t.imported_object_paths)
try:
    for n in UI_TEX:
        imp(n + ".png", UI_DIR); tx = unreal.load_asset("%s/%s" % (UI_DIR, n))
        tx.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_EDITOR_ICON)
        tx.set_editor_property("lod_group", unreal.TextureGroup.TEXTUREGROUP_UI)
        tx.set_editor_property("mip_gen_settings", unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS)
        tx.set_editor_property("never_stream", True)
        if n == "T_A9_UI_Tarama": tx.set_editor_property("filter", unreal.TextureFilter.TF_NEAREST)
        EAL.save_loaded_asset(tx); out["varlik"].append(tx.get_path_name())
    for n in W_TEX:
        imp(n + ".png", W_DIR); tx = unreal.load_asset("%s/%s" % (W_DIR, n)); out["varlik"].append(tx.get_path_name())
    p = imp("SM_A9_Kupa.obj", W_DIR); out["kupa_import"] = p
    sm = unreal.load_asset(W_DIR + "/SM_A9_Kupa")
    if sm:
        b = sm.get_bounding_box(); out["kupa_kutu_cm"] = [[b.min.x, b.min.y, b.min.z], [b.max.x, b.max.y, b.max.z]]
    # ---- ana malzeme ----
    mp = W_DIR + "/M_A9_Menu_Prop"
    if EAL.does_asset_exist(mp): EAL.delete_asset(mp)
    m = AT.create_asset("M_A9_Menu_Prop", W_DIR, unreal.Material, unreal.MaterialFactoryNew())
    m.set_editor_property("two_sided", True)
    ts = MEL.create_material_expression(m, unreal.MaterialExpressionTextureSampleParameter2D, -600, 0)
    ts.set_editor_property("parameter_name", "Doku"); ts.set_editor_property("texture", unreal.load_asset(W_DIR + "/T_A9_Beyaz"))
    rk = MEL.create_material_expression(m, unreal.MaterialExpressionVectorParameter, -600, 250)
    rk.set_editor_property("parameter_name", "Renk"); rk.set_editor_property("default_value", unreal.LinearColor(1, 1, 1, 1))
    mu = MEL.create_material_expression(m, unreal.MaterialExpressionMultiply, -300, 100)
    MEL.connect_material_expressions(ts, "RGB", mu, "A"); MEL.connect_material_expressions(rk, "", mu, "B")
    MEL.connect_material_property(mu, "", unreal.MaterialProperty.MP_BASE_COLOR)
    pr = MEL.create_material_expression(m, unreal.MaterialExpressionScalarParameter, -300, 300)
    pr.set_editor_property("parameter_name", "Puruzluluk"); pr.set_editor_property("default_value", 0.6)
    MEL.connect_material_property(pr, "", unreal.MaterialProperty.MP_ROUGHNESS)
    mt = MEL.create_material_expression(m, unreal.MaterialExpressionScalarParameter, -300, 400)
    mt.set_editor_property("parameter_name", "Metalik"); mt.set_editor_property("default_value", 0.0)
    MEL.connect_material_property(mt, "", unreal.MaterialProperty.MP_METALLIC)
    sp = MEL.create_material_expression(m, unreal.MaterialExpressionScalarParameter, -300, 500)
    sp.set_editor_property("parameter_name", "Spekuler"); sp.set_editor_property("default_value", 0.5)
    MEL.connect_material_property(sp, "", unreal.MaterialProperty.MP_SPECULAR)
    MEL.recompile_material(m); EAL.save_loaded_asset(m)
    # ---- ornekler ----
    MIS = {"MI_A9_Menu_Dunya": ("T_A9_Dunya", 0.75, 0.0, 0.25, (1, 1, 1)), "MI_A9_Menu_Kupa": ("T_A9_Kupa", 0.28, 0.0, 0.5, (1, 1, 1)),
           "MI_A9_Menu_Kagit": ("T_A9_KontrolListesi", 0.92, 0.0, 0.3, (1, 1, 1)), "MI_A9_Menu_Pano": ("T_A9_Pano", 0.7, 0.0, 0.4, (1, 1, 1)),
           "MI_A9_Menu_Metal": ("T_A9_Beyaz", 0.32, 1.0, 0.5, (0.62, 0.6, 0.56))}
    for n, (tn, ro, me, spc, col) in MIS.items():
        path = W_DIR + "/" + n
        if EAL.does_asset_exist(path): EAL.delete_asset(path)
        mi = AT.create_asset(n, W_DIR, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
        MEL.set_material_instance_parent(mi, m)
        MEL.set_material_instance_texture_parameter_value(mi, "Doku", unreal.load_asset(W_DIR + "/" + tn))
        MEL.set_material_instance_scalar_parameter_value(mi, "Puruzluluk", ro)
        MEL.set_material_instance_scalar_parameter_value(mi, "Metalik", me)
        MEL.set_material_instance_scalar_parameter_value(mi, "Spekuler", spc)
        MEL.set_material_instance_vector_parameter_value(mi, "Renk", unreal.LinearColor(col[0], col[1], col[2], 1))
        EAL.save_loaded_asset(mi); out["varlik"].append(path)
except Exception:
    import traceback; out["hata"].append(traceback.format_exc())
json.dump(out, open(LOG, "w"), indent=1, default=str)
unreal.log("A9_MENU_KUR_BITTI")
