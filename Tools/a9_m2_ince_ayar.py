# M2 ince ayar: aluminyum tonu, altin isiltisi, test haritasi ay yuzeyi yansima dolgusu
import unreal
mel = unreal.MaterialEditingLibrary; eal = unreal.EditorAssetLibrary
P = "/Game/_Project/Exterior/LM/Malzeme/MI_A9_"
def ayar(n, vec=None, **sc):
    mi = unreal.load_asset(P + n)
    for k, v in (vec or {}).items(): mel.set_material_instance_vector_parameter_value(mi, k, unreal.LinearColor(*v, 1))
    for k, v in sc.items(): mel.set_material_instance_scalar_parameter_value(mi, k, v)
    mel.update_material_instance(mi); eal.save_loaded_asset(mi)
ayar("Havacilik_Aluminyumu_Mat", {"ColorA": (0.44, 0.45, 0.47), "ColorB": (0.36, 0.37, 0.39)}, RoughMin=0.45, RoughMax=0.62, Metallic=0.8)
ayar("Dikme_Aluminyum_Asinmis", {"ColorA": (0.50, 0.50, 0.49), "ColorB": (0.40, 0.39, 0.37)}, RoughMin=0.36, RoughMax=0.58)
for n in ("MLI_Altin_Kapton", "MLI_Gumus_Folyo", "MLI_Kapton_Amber"):
    ayar(n, RoughMin=0.17, RoughMax=0.36, NormalStrength=0.85)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in eas.get_all_level_actors():
    lab = a.get_actor_label()
    if lab == "Test_Dolgu": a.light_component.set_intensity(0.7)
    if lab == "Test_Gunes": a.light_component.set_intensity(7.0)
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
unreal.log("A9_INCE_AYAR_TAMAM")
