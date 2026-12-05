# Aether-9: C aydınlatma ince ayarı (yalnız kanal 1 — dış pozlama ve arazi etkilenmez). Çıktı: CIsikLog.txt
import os, unreal
PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); L = []
for a in ea.get_all_level_actors():
    lab = a.get_actor_label()
    if lab == "Kokpit_Dolgu":
        a.light_component.set_editor_property("intensity", 1900.0); L.append("Kokpit_Dolgu 1900 lux")
    elif lab == "Kokpit_Isik_Pencere":
        c = a.get_component_by_class(unreal.LocalLightComponent)
        c.set_editor_property("intensity", 700.0); c.set_editor_property("attenuation_radius", 380.0); L.append("Kokpit_Isik_Pencere 700 cd")
L.append("seviye kaydı: %s" % unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level())
L.append("BITTI")
open(os.path.join(PROJ, "CIsikLog.txt"), "w", encoding="utf-8").write("\n".join(L) + "\n")
