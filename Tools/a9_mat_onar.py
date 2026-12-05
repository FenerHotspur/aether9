# Aether-9: adım 12 materyal onarımı. UE 5.8'de ComponentMask'ın G kanalı varsayılan açık: dokudan tek kanal
# çeken maskeler float2 çıktı verdi -> M_A9_Boya / CRT / Uyari / DSKYEkran / Lamba derlenmedi. Bu maskelerde
# G kapatılır (yalnız girişi doku örneği olan, R+G açık, B kapalı maskeler). Çıktı: MatOnarLog.txt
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
        except Exception:
            pass
    return []
for n in ("M_A9_Boya", "M_A9_CRT", "M_A9_Uyari", "M_A9_DSKYEkran", "M_A9_Lamba"):
    m = eal.load_asset("/Game/_Project/Art/Materials/Kokpit/" + n)
    k = 0
    for e in exprs(m):
        if e.get_class().get_name() != "MaterialExpressionComponentMask": continue
        if not (e.get_editor_property("r") and e.get_editor_property("g") and not e.get_editor_property("b")): continue
        ins = mel.get_inputs_for_material_expression(m, e)
        if ins and ins[0] is not None and "TextureSample" in ins[0].get_class().get_name():
            e.set_editor_property("g", False); e.set_editor_property("a", False); k += 1
    mel.recompile_material(m); eal.save_loaded_asset(m)
    L.append("%s: %d maske düzeltildi" % (n, k))
L.append("BITTI")
open(os.path.join(PROJ, "MatOnarLog.txt"), "w", encoding="utf-8").write("\n".join(L) + "\n")
