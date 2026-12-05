import sys, unreal
lo = float(sys.argv[1]) if len(sys.argv) > 1 else 10.5
hi = float(sys.argv[2]) if len(sys.argv) > 2 else 13.0
for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
    if isinstance(a, unreal.PostProcessVolume):
        s = a.get_editor_property("settings")
        s.set_editor_property("auto_exposure_min_brightness", lo)
        s.set_editor_property("auto_exposure_max_brightness", hi)
        a.set_editor_property("settings", s)
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
unreal.log("[A9] pozlama EV100 %.1f..%.1f" % (lo, hi))
