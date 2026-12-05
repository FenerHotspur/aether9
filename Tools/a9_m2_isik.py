# Test haritasi: gok isigini yeniden yakala (zemin yansimasi golge tarafina dolsun) + sabit pozlama telafisi
import unreal
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
acts = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
sky = acts.get("Test_Dolgu")
if sky:
    sky.light_component.set_intensity(1.0); sky.light_component.recapture_sky()
ppv = acts.get("Test_Pozlama") or eas.spawn_actor_from_class(unreal.PostProcessVolume, unreal.Vector(0, 0, 0), unreal.Rotator(0, 0, 0))
ppv.set_actor_label("Test_Pozlama"); ppv.set_editor_property("unbound", True)
s = ppv.settings
s.set_editor_property("override_auto_exposure_bias", True); s.set_editor_property("auto_exposure_bias", -0.6)
ppv.set_editor_property("settings", s)
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
unreal.log("A9_ISIK_TAMAM")
