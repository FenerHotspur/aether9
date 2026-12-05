# A9_Kokpit_Ic_Test (ve PIE dunyasi varsa o da): PPV pozlama ayarini dok, kabin ici icin duzelt.
import unreal, json, os
PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); out = {}
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
def fix(world, tag):
    for a in unreal.GameplayStatics.get_all_actors_of_class(world, unreal.PostProcessVolume):
        s = a.settings
        out[tag + "_once"] = {k: str(s.get_editor_property(k)) for k in ("auto_exposure_method", "auto_exposure_bias", "auto_exposure_min_brightness", "auto_exposure_max_brightness",
              "override_auto_exposure_min_brightness", "override_auto_exposure_max_brightness", "auto_exposure_apply_physical_camera_exposure", "override_auto_exposure_apply_physical_camera_exposure")}
        s.set_editor_property("override_auto_exposure_method", True); s.set_editor_property("auto_exposure_method", unreal.AutoExposureMethod.AEM_HISTOGRAM)
        s.set_editor_property("override_auto_exposure_min_brightness", True); s.set_editor_property("auto_exposure_min_brightness", -1.0)
        s.set_editor_property("override_auto_exposure_max_brightness", True); s.set_editor_property("auto_exposure_max_brightness", 12.0)
        s.set_editor_property("override_auto_exposure_apply_physical_camera_exposure", True); s.set_editor_property("auto_exposure_apply_physical_camera_exposure", False)
        s.set_editor_property("override_auto_exposure_bias", True); s.set_editor_property("auto_exposure_bias", 0.0)
        a.set_editor_property("settings", s)
ew = ues.get_editor_world()
if ew.get_name() == "A9_Kokpit_Ic_Test": fix(ew, "editor")
gw = unreal.EditorLevelLibrary.get_game_world()
if gw: fix(gw, "pie")
json.dump(out, open(os.path.join(PROJ, "Saved", "A9_Kokpit_Pozlama.json"), "w"), indent=1)
