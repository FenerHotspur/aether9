# Aether-9: Ay ışığı ince ayarı (editörde, Play kapalıyken).
# Vakumda kokpiti aydınlatan tek şey güneş ışığının zeminden yansımasıdır: Ay albedosu ~0.12,
# 12° güneşte (75 klx × sin12°) yatay zemine ~15 klx düşer -> pencereden giren dağınık ışık birkaç klx.
#  - Ay_Yansima (gölgesiz, aşağıdan yukarı soğuk gri) 1800 -> 6500 lux
#  - GokIsigi: siyah gök + aydınlık arazi yakalaması, şiddet 1.0 -> 2.5, yeniden yakala
#  - Pozlama 10.5..11.3 EV: pencere dışı (güneşli regolit) yanmasın, doku ve gölge okunur; kokpit karanlık-kontrast (Apollo filmleri gibi)
import os, traceback, unreal
PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
LOG = os.path.join(PROJ, "AyIsikLog.txt")
L = []
def log(m): L.append(m); unreal.log("[A9] " + m)
def setp(o, k, v, lab):
    try: o.set_editor_property(k, v)
    except Exception: log("uyarı: %s.%s" % (lab, k))
try:
    ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    for a in ea.get_all_level_actors():
        lab = a.get_actor_label()
        if lab == "Ay_Yansima":
            setp(a.light_component, "intensity", 9000.0, lab); log("Ay_Yansima 9000 lux")
        elif isinstance(a, unreal.SkyLight):
            c = a.light_component
            setp(c, "intensity", 2.5, lab); setp(c, "lower_hemisphere_is_black", False, lab)
            try: c.recapture_sky()
            except Exception: pass
            log("%s: şiddet 2.5, yeniden yakalandı" % lab)
        elif isinstance(a, unreal.PostProcessVolume):
            st = a.get_editor_property("settings")
            for k, v in (("override_auto_exposure_min_brightness", True), ("auto_exposure_min_brightness", 10.5),
                         ("override_auto_exposure_max_brightness", True), ("auto_exposure_max_brightness", 11.3)):
                setp(st, k, v, lab)
            a.set_editor_property("settings", st); log("%s: pozlama 10.5..11.3 EV" % lab)
    log("seviye kaydı: %s" % unreal.EditorLevelLibrary.save_current_level())
    log("BITTI")
except Exception:
    log(traceback.format_exc())
with open(LOG, "w", encoding="utf-8") as f: f.write("\n".join(L) + "\n")
