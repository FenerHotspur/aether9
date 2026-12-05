# Yan duvar dolgu ışıkları ince ayar (yalnız kabin kanalı 1). Çıktı: YanIsikLog.txt
import os, sys, unreal
PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
I = float(sys.argv[1]) if len(sys.argv) > 1 else 350.0
ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); L = []
craft = next(a for a in ea.get_all_level_actors() if a.get_actor_label() == "Aether9_Test"); CT = craft.get_actor_transform()
for a in ea.get_all_level_actors():
    lab = a.get_actor_label()
    if lab in ("Kokpit_Yan_Sol", "Kokpit_Yan_Sag"):
        y = -95.0 if lab.endswith("Sol") else 95.0
        a.set_actor_location(CT.transform_location(unreal.Vector(5.0, y, 112.0)), False, False)
        c = a.get_component_by_class(unreal.LocalLightComponent)
        c.set_editor_property("intensity", I); c.set_editor_property("attenuation_radius", 105.0)
        L.append("%s: (5, %.0f, 112) %.0f cd, yarıçap 105 (CRT camlarına ulaşmaz)" % (lab, y, I))
L.append("seviye kaydı: %s" % unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level())
open(os.path.join(PROJ, "YanIsikLog.txt"), "w", encoding="utf-8").write("\n".join(L) + "\n")
