# Adim 19 sonrasi: kullanicinin orijinal haritasini geri acar.
import unreal, os, json
PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
h = json.load(open(os.path.join(PROJ, "Saved", "A9_Dis_OrijinalHarita.json")))["harita"]
if h and not h.startswith("/Temp"):
    unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level(h)
unreal.log("A9_GERI " + str(h))
