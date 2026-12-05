# Aether-9: cam materyallerinde toz katmanı maskelerini atla: WearTex doku çıkışları (G, A) doğrudan
# x0.45 / x0.5 ve x0.9 çarpımlarına bağlanır. Çıktı: MatOnar2Log.txt
import os, unreal
PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
mel = unreal.MaterialEditingLibrary; eal = unreal.EditorAssetLibrary
L = []
def exprs(m):
    for get in (lambda: mel.get_material_expressions(m),
                lambda: m.get_editor_property("editor_only_data").get_editor_property("expression_collection").get_editor_property("expressions")):
        try:
            r = get()
            if r: return list(r)
        except Exception: pass
    return []
for n in ("M_A9_CRT", "M_A9_Uyari", "M_A9_DSKYEkran", "M_A9_Lamba", "M_A9_Cam", "M_A9_Boya"):
    m = eal.load_asset("/Game/_Project/Art/Materials/Kokpit/" + n)
    ex = exprs(m)
    tex = [e for e in ex if e.get_class().get_name() == "MaterialExpressionTextureSampleParameter2D" and str(e.get_editor_property("parameter_name")) == "WearTex"]
    if not tex:
        L.append("%s: WearTex yok" % n); continue
    t = tex[0]; k = 0
    for e in ex:
        if e.get_class().get_name() != "MaterialExpressionMultiply": continue
        ins = mel.get_inputs_for_material_expression(m, e)
        if not ins or ins[0] is None or ins[0].get_class().get_name() != "MaterialExpressionComponentMask": continue
        mk = ins[0]
        src = mel.get_inputs_for_material_expression(m, mk)
        if not src or src[0] is None or src[0].get_name() != t.get_name(): continue
        try: pin = mel.get_input_node_output_name_for_material_expression(mk, t)
        except Exception: pin = ""
        if not pin:
            cb = round(e.get_editor_property("const_b"), 2)
            pin = "G" if cb in (0.45, 0.5) else "A"
        ok = mel.connect_material_expressions(t, pin, e, "A"); k += 1
        L.append("   %s: %s x%.2f <- WearTex.%s (%s)" % (n, e.get_name(), e.get_editor_property("const_b"), pin, ok))
    mel.recompile_material(m); eal.save_loaded_asset(m)
    L.append("%s: %d bağlantı" % (n, k))
L.append("BITTI")
open(os.path.join(PROJ, "MatOnar2Log.txt"), "w", encoding="utf-8").write("\n".join(L) + "\n")
