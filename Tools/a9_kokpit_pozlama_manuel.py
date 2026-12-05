# Kabin ici: oyun (PIE) pozlamasi Manual calisiyor; fiziksel kamera (ISO100 f/4 1/60 ~ EV10) kabin icini kapkara yapiyor.
# Kabin test haritasinda: Manual, fiziksel kamera kapali, EV100 = arg (varsayilan 4). Yalniz A9_Kokpit_Ic_Test.
import unreal, sys
ev = float(sys.argv[1]) if len(sys.argv) > 1 else 4.0
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
ew = ues.get_editor_world()
if ew.get_name() != "A9_Kokpit_Ic_Test": raise SystemExit("A9: yanlis harita")
for a in unreal.GameplayStatics.get_all_actors_of_class(ew, unreal.PostProcessVolume):
    s = a.settings
    s.set_editor_property("override_auto_exposure_method", True); s.set_editor_property("auto_exposure_method", unreal.AutoExposureMethod.AEM_MANUAL)
    s.set_editor_property("override_auto_exposure_apply_physical_camera_exposure", True); s.set_editor_property("auto_exposure_apply_physical_camera_exposure", False)
    s.set_editor_property("override_auto_exposure_bias", True); s.set_editor_property("auto_exposure_bias", ev)
    a.set_editor_property("settings", s)
les.save_current_level(); unreal.log(f"A9_POZLAMA_MANUEL {ev}")
