# Açık editörde: emissive materyali yeniden derler, kabin pozlamasını sinematik aralığa çeker.
import unreal
eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
m = eal.load_asset("/Game/_Project/Art/Materials/Greybox/M_A9_Emissive")
mel.recompile_material(m)
eal.save_loaded_asset(m)
for n in ("MI_CRT_Green", "MI_Lamp_Amber", "MI_Lamp_Red"):
    mi = eal.load_asset("/Game/_Project/Art/Materials/Greybox/" + n)
    mel.update_material_instance(mi)
    eal.save_loaded_asset(mi)
sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in sub.get_all_level_actors():
    if isinstance(a, unreal.PostProcessVolume):
        st = a.get_editor_property("settings")
        st.set_editor_property("auto_exposure_min_brightness", 9.0)
        st.set_editor_property("auto_exposure_max_brightness", 14.0)
        a.set_editor_property("settings", st)
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
unreal.log("[A9] kokpit ayar bitti")
