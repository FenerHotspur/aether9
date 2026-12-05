import unreal, sys
b = float(sys.argv[1]) if len(sys.argv) > 1 else 0.0
gw = unreal.EditorLevelLibrary.get_game_world()
for a in unreal.GameplayStatics.get_all_actors_of_class(gw, unreal.PostProcessVolume):
    s = a.settings
    s.set_editor_property("override_auto_exposure_method", True); s.set_editor_property("auto_exposure_method", unreal.AutoExposureMethod.AEM_MANUAL)
    s.set_editor_property("override_auto_exposure_apply_physical_camera_exposure", True); s.set_editor_property("auto_exposure_apply_physical_camera_exposure", False)
    s.set_editor_property("override_auto_exposure_bias", True); s.set_editor_property("auto_exposure_bias", b)
    a.set_editor_property("settings", s)
unreal.log(f"A9_BIAS {b}")
