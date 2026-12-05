# Play'de DSKY tuşlarına şalter yolundan basar (SetPosition 1->0, pilotun bastığı gibi OnSwitchChanged
# tetiklenir) ve ekranı + alarm/ışık durumunu okur. Kullanım: py ".../a9_dsky_testi.py" VERB 1 6 NOUN 6 1 ENTR
import os, sys, unreal
PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
import traceback
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
out = []
try:
    keys = {}
    for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.load_class(None, "/Script/Aether9.CockpitDSKYKey")):
        keys[str(a.get_switch_id())] = a
    seq = sys.argv[1:]
    for k in seq:
        sw = keys.get("DSKY_" + k)
        if sw is None:
            out.append("tuş yok: " + k); continue
        sw.set_position(1, True, True)
        sw.set_position(0, True, False)
    out.append("basılan: %s (%d tuş bulundu)" % (" ".join(seq) or "-", len(keys)))
    craft = unreal.GameplayStatics.get_all_actors_of_class(w, unreal.load_class(None, "/Script/Aether9.SpacecraftActor"))[0]
    d = craft.get_guidance_computer().get_display()
    out.append("DSKY PROG %s VERB %s NOUN %s | R1 %s R2 %s R3 %s | OPR ERR %s" % (d.prog, d.verb, d.noun, d.r1, d.r2, d.r3, getattr(d, 'operator_error', getattr(d, 'b_operator_error', '?'))))
    st = craft.get_systems_component().get_state()
    out.append("  Bara A enerjili: %s" % craft.get_systems_component().is_bus_a_powered() if hasattr(craft.get_systems_component(), "is_bus_a_powered") else "  sistem durumu: %s" % st)
    for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.PointLight):
        lc = a.get_component_by_class(unreal.LocalLightComponent)
        out.append("  ışık %-24s görünür=%s yoğunluk=%.2f etiket=%s" % (a.get_actor_label(), lc.is_visible(), lc.get_editor_property("intensity"),
                   ",".join(str(t) for t in lc.get_editor_property("component_tags"))))
except Exception:
    out.append(traceback.format_exc())
with open(os.path.join(PROJ, "DskyTestLog.txt"), "a", encoding="utf-8") as f:
    f.write("\n".join(out) + "\n----\n")
