# Adim 19c: dis govdede kokpit firca MI'larini kaldir, Blender'dan gelen malzemelere don; yeni goruntu.
import unreal, json, os
PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
DST = "/Game/_Project/Exterior/LM"
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
n_fix = 0
for n in ["SM_A9_LM_Govde", "SM_A9_LM_Bacak_On", "SM_A9_LM_Bacak_Sol", "SM_A9_LM_Bacak_Arka", "SM_A9_LM_Bacak_Sag"]:
    sm = unreal.load_asset(f"{DST}/{n}")
    for i, m in enumerate(sm.static_materials):
        sn = str(m.material_slot_name)
        own = unreal.load_asset(f"{DST}/{sn}")
        if own and m.material_interface != own: sm.set_material(i, own); n_fix += 1
    unreal.EditorAssetLibrary.save_loaded_asset(sm)
cam = [a for a in eas.get_all_level_actors() if a.get_actor_label() == "Test_Kamera_Hero"]
if cam: unreal.AutomationLibrary.take_high_res_screenshot(1920, 1080, "A9_Dis_UE_Test3.png", cam[0])
unreal.log("A9_DIS_UE_3 yuva=" + str(n_fix))
