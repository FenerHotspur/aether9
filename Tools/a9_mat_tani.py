# Aether-9: materyal düğüm tanısı — boş girişli düğümler ve ComponentMask kanal ayarları. Çıktı: MatTaniLog.txt
import os, unreal
PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
mel = unreal.MaterialEditingLibrary; eal = unreal.EditorAssetLibrary
L = []
def exprs(m):
    for get in (lambda: mel.get_material_expressions(m),
                lambda: m.get_editor_property("editor_only_data").get_editor_property("expression_collection").get_editor_property("expressions"),
                lambda: m.get_editor_property("expressions")):
        try:
            r = get()
            if r: return list(r)
        except Exception as e:
            L.append("  yol yok: %s" % e)
    return []
for path in ("/Game/_Project/Art/Materials/Ay/M_A9_Regolit", "/Game/_Project/Art/Materials/Kokpit/M_A9_CRT"):
    m = eal.load_asset(path); ex = exprs(m)
    L.append("%s: %d düğüm" % (path, len(ex)))
    for e in ex:
        cls = e.get_class().get_name()
        if cls == "MaterialExpressionComponentMask":
            L.append("  mask %s r%s g%s b%s a%s" % (e.get_name(), e.get_editor_property("r"), e.get_editor_property("g"), e.get_editor_property("b"), e.get_editor_property("a")))
        try:
            ins = mel.get_inputs_for_material_expression(m, e)
            names = []
            try: names = mel.get_material_expression_input_names(e)
            except Exception: pass
            if any(i is None for i in ins) and cls in ("MaterialExpressionSaturate", "MaterialExpressionOneMinus", "MaterialExpressionAdd", "MaterialExpressionMultiply", "MaterialExpressionSine", "MaterialExpressionComponentMask"):
                L.append("  BOŞ GİRİŞ %s %s %s" % (cls, e.get_name(), [None if i is None else i.get_name() for i in ins]))
        except Exception as x:
            L.append("  giriş okunamadı %s: %s" % (e.get_name(), x)); break
open(os.path.join(PROJ, "MatTaniLog.txt"), "w", encoding="utf-8").write("\n".join(L) + "\n")
