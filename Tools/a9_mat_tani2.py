import os, unreal
PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
mel = unreal.MaterialEditingLibrary; eal = unreal.EditorAssetLibrary; MP = unreal.MaterialProperty
L = []
def desc(e):
    c = e.get_class().get_name().replace("MaterialExpression", "")
    extra = ""
    if c == "ComponentMask": extra = " r%d g%d b%d a%d" % tuple(int(e.get_editor_property(k)) for k in "rgba")
    for k in ("parameter_name", "const_b", "r"):
        try:
            v = e.get_editor_property(k)
            if c in ("ScalarParameter", "VectorParameter", "TextureSampleParameter2D") and k == "parameter_name": extra += " " + str(v)
            if c in ("Multiply", "Add") and k == "const_b": extra += " cb=%s" % v
        except Exception: pass
    return c + extra
def walk(m, e, d, seen):
    if e is None: L.append("  " * d + "-"); return
    L.append("  " * d + desc(e) + "  [" + e.get_name() + "]")
    if d > 7 or e.get_name() in seen: return
    seen.add(e.get_name())
    try:
        names = mel.get_material_expression_input_names(e)
    except Exception: names = []
    for i, x in enumerate(mel.get_inputs_for_material_expression(m, e)):
        try: on = mel.get_input_node_output_name_for_material_expression(e, x) if x else ""
        except Exception: on = ""
        L.append("  " * (d + 1) + "<%s>%s" % (names[i] if i < len(names) else i, (" out=" + on) if on else ""))
        walk(m, x, d + 2, seen)
m = eal.load_asset("/Game/_Project/Art/Materials/Kokpit/M_A9_CRT")
for prop in (MP.MP_BASE_COLOR, MP.MP_ROUGHNESS):
    L.append("== %s" % prop)
    walk(m, mel.get_material_property_input_node(m, prop), 0, set())
open(os.path.join(PROJ, "MatTani2Log.txt"), "w", encoding="utf-8").write("\n".join(L) + "\n")
