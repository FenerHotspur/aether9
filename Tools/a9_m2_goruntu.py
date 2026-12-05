# A9_Dis_Test kameralarindan sirali ekran goruntusu (shader derlemesi bittikten sonra). Onek: argv[1]
import unreal, sys
pre = sys.argv[1] if len(sys.argv) > 1 else "A9_M2b"
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
cams = sorted([(a.get_actor_label(), a) for a in eas.get_all_level_actors() if a.get_actor_label().startswith("Kamera_UE_")])
st = {"i": 0, "f": 0}
def _t(dt):
    st["f"] += 1
    if st["f"] < 45: return
    st["f"] = 0
    if st["i"] >= len(cams):
        unreal.unregister_slate_post_tick_callback(st["h"]); unreal.log("A9_GORUNTU_BITTI"); return
    lab, a = cams[st["i"]]
    unreal.AutomationLibrary.take_high_res_screenshot(1920, 1080, f"{pre}_{lab.replace('Kamera_UE_', '')}.png", a)
    st["i"] += 1
st["h"] = unreal.register_slate_post_tick_callback(_t)
