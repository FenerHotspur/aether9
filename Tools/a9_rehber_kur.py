# INIS REHBERI KURULUM: telsiz seslerini ice aktarir, kontrol parlama malzemesini kurar. Harita ve kokpit DEGISMEZ.
#   Kaynak_Varliklar/08_Ses/Telsiz/SW_A9_T_*.wav  ->  /Game/_Project/Audio/A9/Telsiz/
#   /Game/_Project/Menu/M_A9_Rehber_Parlama (unlit + additive, nabiz)      Cikti: Saved/A9_Rehber_Kur.json
import unreal, os, json, glob, traceback
PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
LOG = os.path.join(PROJ, "Saved", "A9_Rehber_Kur.json"); out = {"hata": [], "ses": []}
def dump(): json.dump(out, open(LOG, "w", encoding="utf-8"), indent=1, ensure_ascii=False, default=str)
eal = unreal.EditorAssetLibrary; mel = unreal.MaterialEditingLibrary; tools = unreal.AssetToolsHelpers.get_asset_tools()
try:
    tasks = []
    for f in sorted(glob.glob(os.path.join(PROJ, "Kaynak_Varliklar", "08_Ses", "Telsiz", "SW_A9_T_*.wav"))):
        t = unreal.AssetImportTask()
        t.set_editor_property("filename", f); t.set_editor_property("destination_path", "/Game/_Project/Audio/A9/Telsiz")
        t.set_editor_property("automated", True); t.set_editor_property("replace_existing", True); t.set_editor_property("save", True)
        tasks.append(t)
    tools.import_asset_tasks(tasks)
    for a in eal.list_assets("/Game/_Project/Audio/A9/Telsiz"):
        s = eal.load_asset(a); out["ses"].append([s.get_name(), type(s).__name__, round(s.get_editor_property("duration"), 2) if isinstance(s, unreal.SoundWave) else None])
    if len(out["ses"]) < len(tasks) or not tasks: out["hata"].append("ses sayisi %d / %d" % (len(out["ses"]), len(tasks)))
    dump()

    yol = "/Game/_Project/Menu/M_A9_Rehber_Parlama"
    m = eal.load_asset(yol) if eal.does_asset_exist(yol) else tools.create_asset("M_A9_Rehber_Parlama", "/Game/_Project/Menu", unreal.Material, unreal.MaterialFactoryNew())
    mel.delete_all_material_expressions(m)
    m.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
    m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_ADDITIVE)
    X = lambda c, x, y: mel.create_material_expression(m, c, x, y)
    renk = X(unreal.MaterialExpressionVectorParameter, -700, 0); renk.set_editor_property("parameter_name", "Renk"); renk.set_editor_property("default_value", unreal.LinearColor(1.0, 0.42, 0.06, 1.0))
    guc = X(unreal.MaterialExpressionScalarParameter, -700, 200); guc.set_editor_property("parameter_name", "Guc"); guc.set_editor_property("default_value", 60.0)
    zaman = X(unreal.MaterialExpressionTime, -900, 350)
    hiz = X(unreal.MaterialExpressionMultiply, -750, 350); hiz.set_editor_property("const_b", 1.2); mel.connect_material_expressions(zaman, "", hiz, "A")
    sn = X(unreal.MaterialExpressionSine, -600, 350); mel.connect_material_expressions(hiz, "", sn, "")
    yari = X(unreal.MaterialExpressionMultiply, -450, 350); yari.set_editor_property("const_b", 0.45); mel.connect_material_expressions(sn, "", yari, "A")
    nabiz = X(unreal.MaterialExpressionAdd, -300, 350); nabiz.set_editor_property("const_b", 0.55); mel.connect_material_expressions(yari, "", nabiz, "A")
    a = X(unreal.MaterialExpressionMultiply, -400, 50); mel.connect_material_expressions(renk, "", a, "A"); mel.connect_material_expressions(guc, "", a, "B")
    b = X(unreal.MaterialExpressionMultiply, -200, 100); mel.connect_material_expressions(a, "", b, "A"); mel.connect_material_expressions(nabiz, "", b, "B")
    out["emissive"] = mel.connect_material_property(b, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    mel.recompile_material(m); out["malzeme_kayit"] = eal.save_loaded_asset(m)
except Exception:
    out["hata"].append(traceback.format_exc())
out["bitti"] = True; dump()
unreal.log("A9_REHBER_KUR " + json.dumps(out, default=str)[:600])
