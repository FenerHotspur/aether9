# Adım 18: mat havacılık alüminyumu (fırçalanmış, desensiz) + koyu çelik/bakalit dengesini geri yükler. Çıktı: Adim18Log.txt
import os, unreal
PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
eal = unreal.EditorAssetLibrary; mel = unreal.MaterialEditingLibrary
MAT = "/Game/_Project/Art/Materials/Kokpit/"; TEX = "/Game/_Project/Art/Cockpit/Dokular/LM/T_A9_LM_Firca_"
T = {s: eal.load_asset(TEX + s) for s in ("BaseColor", "Normal", "ARM")}
L = []
def mi_set(name, sc, vec):
    mi = eal.load_asset(MAT + name)
    for p, suf in (("BaseTex", "BaseColor"), ("NormalTex", "Normal"), ("ARMTex", "ARM")):
        mel.set_material_instance_texture_parameter_value(mi, p, T[suf])
    for k, v in sc.items(): mel.set_material_instance_scalar_parameter_value(mi, k, float(v))
    for k, v in vec.items(): mel.set_material_instance_vector_parameter_value(mi, k, unreal.LinearColor(v[0], v[1], v[2], 1.0))
    mel.update_material_instance(mi); eal.save_loaded_asset(mi)
    tex = mel.get_material_instance_texture_parameter_value(mi, "BaseTex")
    L.append("%s: BaseTex=%s" % (name, tex.get_name() if tex else None))
mi_set("M_A9_PaintedAluminum",
       {"Tiling": 22.0, "Variation": 0.35, "RustMix": 0.0, "RoughBias": 0.0, "NormalStrength": 1.3,
        "WearAmount": 0.16, "BrushAmount": 0.12, "SmudgeAmount": 0.12, "DustAmount": 0.18, "BareRough": 0.62, "WearTiling": 30.0},
       {"PaintColor": (0.062, 0.065, 0.07), "BareMetal": (0.3, 0.3, 0.29)})
mi_set("M_A9_DarkSteel_Bakelite",
       {"Tiling": 34.0, "Variation": 0.3, "RustMix": 0.0, "RoughBias": 0.04, "NormalStrength": 1.0,
        "WearAmount": 0.12, "BrushAmount": 0.1, "SmudgeAmount": 0.15, "DustAmount": 0.08, "BareRough": 0.65, "WearTiling": 40.0},
       {"PaintColor": (0.026, 0.026, 0.028), "BareMetal": (0.24, 0.24, 0.24)})
open(os.path.join(PROJ, "Adim18Log.txt"), "w", encoding="utf-8").write("\n".join(L) + "\nBITTI\n")
