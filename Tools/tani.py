# Aether-9 tanı betiği: açık seviyedeki ışık ve pozlama durumunu TaniLog.txt'ye yazar.
import os, unreal
out = []
def w(s): out.append(str(s))
sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in sub.get_all_level_actors():
    cls = a.get_class().get_name()
    if any(k in cls for k in ("Light", "PostProcess", "Sky", "Fog", "Atmosphere")):
        w("== %s (%s) loc=%s hidden=%s" % (a.get_actor_label(), cls, a.get_actor_location(), a.is_hidden_ed()))
        for c in a.get_components_by_class(unreal.LightComponentBase):
            vals = {}
            for p in ("intensity", "intensity_units", "mobility", "visible", "affects_world", "light_color", "cast_shadows", "atmosphere_sun_light", "real_time_capture", "source_type"):
                try: vals[p] = c.get_editor_property(p)
                except Exception: pass
            w("   %s %s" % (c.get_name(), vals))
        if "PostProcess" in cls:
            s = a.get_editor_property("settings")
            for p in ("override_auto_exposure_method", "auto_exposure_method", "override_auto_exposure_min_brightness", "auto_exposure_min_brightness",
                      "override_auto_exposure_max_brightness", "auto_exposure_max_brightness", "override_auto_exposure_bias", "auto_exposure_bias"):
                try: w("   %s = %s" % (p, s.get_editor_property(p)))
                except Exception as e: w("   %s ? %s" % (p, e))
            w("   unbound=%s enabled=%s" % (a.get_editor_property("unbound"), a.get_editor_property("enabled")))
for cv in ("r.DefaultFeature.AutoExposure.ExtendDefaultLuminanceRange", "r.DefaultFeature.AutoExposure", "r.DefaultFeature.AutoExposure.Method",
           "r.DynamicGlobalIlluminationMethod", "r.ReflectionMethod", "r.Nanite", "r.Shadow.Virtual.Enable", "r.MegaLights.Allow", "r.ForwardShading",
           "r.Substrate", "r.AllowStaticLighting", "r.EyeAdaptationQuality", "r.TonemapperGamma", "r.SkyAtmosphere", "r.SupportSkyAtmosphere"):
    try: w("CVAR %s = %s" % (cv, unreal.SystemLibrary.get_console_variable_float_value(cv)))
    except Exception as e: w("CVAR %s ? %s" % (cv, e))
open(os.path.join(unreal.Paths.project_dir(), "TaniLog.txt"), "w", encoding="utf-8").write("\n".join(out) + "\n")
unreal.log("[A9] tani bitti")
