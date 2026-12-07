# LM MALZEME geri al: Tools/a9_lm_onceki.json icindeki ebeveyn + parametreleri geri yazar (yalniz ornek varliklari; harita/yuva degismemisti).
import unreal, os, json
PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); d = json.load(open(os.path.join(PROJ, "Tools", "a9_lm_onceki.json")))
MEL = unreal.MaterialEditingLibrary; eal = unreal.EditorAssetLibrary
for p, r in d["mat"].items():
    m = unreal.load_asset(p); MEL.clear_all_material_instance_parameters(m); MEL.set_material_instance_parent(m, unreal.load_asset(r["ebeveyn"]))
    for k, t in r["doku"].items():
        if t: MEL.set_material_instance_texture_parameter_value(m, k, unreal.load_asset(t))
    for k, x in r["skaler"].items(): MEL.set_material_instance_scalar_parameter_value(m, k, x)
    for k, c in r["vektor"].items(): MEL.set_material_instance_vector_parameter_value(m, k, unreal.LinearColor(c[0], c[1], c[2], 1.0))
    MEL.update_material_instance(m); eal.save_loaded_asset(m)
unreal.log("A9_LM_GERI_BITTI")
