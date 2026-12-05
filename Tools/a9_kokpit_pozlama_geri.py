import unreal
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
ew = ues.get_editor_world()
if ew.get_name() != "A9_Kokpit_Ic_Test": raise SystemExit("A9: yanlis harita")
for a in unreal.GameplayStatics.get_all_actors_of_class(ew, unreal.PostProcessVolume):
    s = a.settings
    for k in ("override_auto_exposure_method", "override_auto_exposure_min_brightness", "override_auto_exposure_max_brightness", "override_auto_exposure_apply_physical_camera_exposure"):
        s.set_editor_property(k, False)
    s.set_editor_property("auto_exposure_method", unreal.AutoExposureMethod.AEM_HISTOGRAM)
    s.set_editor_property("auto_exposure_min_brightness", -10.0); s.set_editor_property("auto_exposure_max_brightness", 20.0)
    s.set_editor_property("auto_exposure_apply_physical_camera_exposure", True)
    s.set_editor_property("override_auto_exposure_bias", True); s.set_editor_property("auto_exposure_bias", -0.6)
    a.set_editor_property("settings", s)
les.save_current_level(); unreal.log("A9_POZLAMA_GERI ok")
