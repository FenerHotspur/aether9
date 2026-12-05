# Uyarı etiketlerini güce bağlar: koyulaşma = yanık × güç; etiketin kendi hafif ışığı da güçle söner.
# Acil durum devresindeki lambaların (BUS A, MASTER ALARM) etiketleri ayrı örnek (EmergencyTile=1) kullanır.
import os, traceback, unreal
PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
MAT = "/Game/_Project/Art/Materials/Kokpit/"
MPC = "/Game/_Project/Art/Materials/MPC_Cockpit"
eal = unreal.EditorAssetLibrary; mel = unreal.MaterialEditingLibrary; MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
out = []
try:
    dst = MAT + "M_A9_UyariEtiket"
    if eal.does_asset_exist(dst):
        eal.delete_asset(dst)
    m = eal.duplicate_asset("/Engine/EngineMaterials/DefaultTextMaterialOpaque", dst)
    src = mel.get_material_property_input_node(m, MP.MP_EMISSIVE_COLOR); prop = MP.MP_EMISSIVE_COLOR
    if src is None:
        src = mel.get_material_property_input_node(m, MP.MP_BASE_COLOR); prop = MP.MP_BASE_COLOR
    try: o = mel.get_material_property_input_node_output_name(m, prop)
    except Exception: o = ""
    X = lambda cls, x, y, **kw: (lambda e: ([e.set_editor_property(k, v) for k, v in kw.items()], e)[1])(mel.create_material_expression(m, cls, x, y))
    C = mel.connect_material_expressions
    def mpc(name, y):
        e = X(unreal.MaterialExpressionCollectionParameter, -900, y)
        e.set_editor_property("collection", eal.load_asset(MPC)); e.set_editor_property("parameter_name", name); return e
    lit = X(unreal.MaterialExpressionScalarParameter, -900, 300, parameter_name="Lit", use_custom_primitive_data=True, primitive_data_index=0, default_value=0.0)
    bus = mpc("BusAGlow", 400); emg = mpc("EmergencyLights", 500)
    tile = X(unreal.MaterialExpressionScalarParameter, -900, 600, parameter_name="EmergencyTile", default_value=0.0)
    em_t = X(unreal.MaterialExpressionMultiply, -700, 550); C(emg, "", em_t, "A"); C(tile, "", em_t, "B")
    power = X(unreal.MaterialExpressionMax, -550, 450); C(bus, "", power, "A"); C(em_t, "", power, "B")
    lit_eff = X(unreal.MaterialExpressionMultiply, -400, 350); C(lit, "", lit_eff, "A"); C(power, "", lit_eff, "B")
    unlit = X(unreal.MaterialExpressionOneMinus, -250, 350); C(lit_eff, "", unlit, "")
    stren = X(unreal.MaterialExpressionScalarParameter, -400, 700, parameter_name="Strength", default_value=5.0)
    e1 = X(unreal.MaterialExpressionMultiply, -250, 200); C(src, o, e1, "A"); C(stren, "", e1, "B")
    e2 = X(unreal.MaterialExpressionMultiply, -120, 250); C(e1, "", e2, "A"); C(unlit, "", e2, "B")
    e3 = X(unreal.MaterialExpressionMultiply, 0, 250); C(e2, "", e3, "A"); C(power, "", e3, "B")
    mel.connect_material_property(e3, "", MP.MP_EMISSIVE_COLOR)
    bc = X(unreal.MaterialExpressionLinearInterpolate, -120, 450, const_a=0.25, const_b=0.003); C(lit_eff, "", bc, "Alpha")
    mel.connect_material_property(bc, "", MP.MP_BASE_COLOR)
    r = X(unreal.MaterialExpressionConstant, -120, 600, r=0.85); mel.connect_material_property(r, "", MP.MP_ROUGHNESS)
    mel.recompile_material(m); eal.save_loaded_asset(m)
    full = MAT + "MI_A9_UyariEtiket_Acil"
    mi = eal.load_asset(full) if eal.does_asset_exist(full) else tools.create_asset(
        "MI_A9_UyariEtiket_Acil", MAT[:-1], unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    mi.set_editor_property("parent", m)
    mel.set_material_instance_scalar_parameter_value(mi, "EmergencyTile", 1.0)
    mel.update_material_instance(mi); eal.save_loaded_asset(mi)
    for a in actors.get_all_level_actors():
        lab = a.get_actor_label()
        if lab.startswith("K3D_UyariYazi_") or lab == "K3D_AlarmYazi":
            a.text_render.set_text_material(mi if lab in ("K3D_UyariYazi_9", "K3D_AlarmYazi") else m)
            out.append("  " + lab + (" (acil devre)" if lab in ("K3D_UyariYazi_9", "K3D_AlarmYazi") else ""))
    unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
    out.insert(0, "OK etiket materyali güce bağlandı")
except Exception:
    out.append(traceback.format_exc())
open(os.path.join(PROJ, "EtiketGucLog.txt"), "w", encoding="utf-8").write("\n".join(out) + "\n")
