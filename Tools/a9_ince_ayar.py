# Aether-9: kokpit materyal ince ayarı + Play'de pilot bakışını panele indirir. Çıktı: InceAyarLog.txt
import os, traceback, unreal
PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
mel = unreal.MaterialEditingLibrary; eal = unreal.EditorAssetLibrary
M = "/Game/_Project/Art/Materials/Kokpit/"
T = "/Game/_Project/Art/Cockpit/Dokular/"
out = []
def LC(r, g, b): return unreal.LinearColor(r=r, g=g, b=b, a=1.0)
def setp(name, scalars={}, vectors={}, texset=None):
    mi = eal.load_asset(M + name)
    for k, v in scalars.items(): mel.set_material_instance_scalar_parameter_value(mi, k, float(v))
    for k, v in vectors.items(): mel.set_material_instance_vector_parameter_value(mi, k, LC(*v))
    if texset:
        for p, kind in (("BaseTex", "BaseColor"), ("NormalTex", "Normal"), ("ARMTex", "ARM")):
            mel.set_material_instance_texture_parameter_value(mi, p, eal.load_asset("%s%s/T_%s_%s" % (T, texset, texset, kind)))
    mel.update_material_instance(mi)
    eal.save_loaded_asset(mi); out.append("OK " + name)
try:
    # Duvarlar: baklava sac yerine boyalı sac (baklava desen yalnızca zeminde)
    setp("MI_A9_Duvar", {"Tiling": 0.6, "Variation": 0.5, "RustMix": 0.02, "RoughBias": 0.15}, {"PaintColor": (0.36, 0.36, 0.33)}, "Konsol")
    setp("MI_A9_Uyari", {"Strength": 2600}, {"LensColor": (0.09, 0.04, 0.007)})
    setp("MI_A9_Panel", {"RustMix": 0.02, "Variation": 0.9}, {"PaintColor": (0.022, 0.024, 0.026)})
except Exception:
    out.append(traceback.format_exc())
try:
    w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
    if w:
        pawn = unreal.GameplayStatics.get_player_pawn(w, 0)
        # Yalnızca bu Play oturumu için: kafa eğimi üst sınırı -24 -> bakış panele iner
        pawn.set_editor_property("max_head_pitch", -24.0)
        out.append("kafa eğimi -> %s" % pawn.get_editor_property("max_head_pitch"))
except Exception:
    out.append(traceback.format_exc())
open(os.path.join(PROJ, "InceAyarLog.txt"), "w", encoding="utf-8").write("\n".join(out) + "\n")
