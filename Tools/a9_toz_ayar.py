# Aether-9: arazi tozu ayarı. MI_A9_Regolit (M_A9_Regolit çocuğu) oluşturur/günceller ve tüm Ay arazi
# parçalarına atar. İleride toz/regolit ayarı yalnızca bu örnekte yapılır. Editörde, Play kapalıyken.
import os, traceback, unreal
PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
eal = unreal.EditorAssetLibrary; mel = unreal.MaterialEditingLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
DIR = "/Game/_Project/Art/Materials/Ay"
VALS = {"DustDensity": 2.6, "DustGlow": 480.0, "DustReachM": 300.0}
L = []
try:
    full = DIR + "/MI_A9_Regolit"
    if eal.does_asset_exist(full):
        mi = eal.load_asset(full)
    else:
        mi = tools.create_asset("MI_A9_Regolit", DIR, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
        mi.set_editor_property("parent", eal.load_asset(DIR + "/M_A9_Regolit"))
    for k, v in VALS.items():
        mel.set_material_instance_scalar_parameter_value(mi, k, v); L.append("%s = %s" % (k, v))
    mel.update_material_instance(mi); eal.save_loaded_asset(mi)
    n = 0
    for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
        if a.get_actor_label().startswith("Ay_SM_A9_Ay_"):
            a.static_mesh_component.set_material(0, mi); n += 1
    L.append("%d arazi parçasına MI_A9_Regolit atandı" % n)
    L.append("seviye kaydı: %s" % unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level())
    L.append("BITTI")
except Exception:
    L.append(traceback.format_exc())
open(os.path.join(PROJ, "TozAyarLog.txt"), "w", encoding="utf-8").write("\n".join(L) + "\n")
