# Acik A9_Kokpit_Ic_Test haritasinda: etkilesim parcalarini x100 olcekle, giris kamerasini kabin icine al, kaydet, 9 kamera goruntusu al.
import unreal, math
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
if ues.get_editor_world().get_name() != "A9_Kokpit_Ic_Test": raise SystemExit("A9: yanlis harita")
n = 0; cams = []
for a in eas.get_all_level_actors():
    l = a.get_actor_label()
    if l.startswith("A9_KE_"):
        a.set_actor_scale3d(unreal.Vector(100, 100, 100)); n += 1
    elif l == "Kamera_K01_Giris":
        p = unreal.Vector(18, 0, 510); t = unreal.Vector(120, 0, 465); d = t - p
        a.set_actor_location(p, False, False)
        a.set_actor_rotation(unreal.Rotator(0, math.degrees(math.atan2(-d.z, math.hypot(d.x, d.y))) * -1, math.degrees(math.atan2(d.y, d.x))), False)
        a.camera_component.set_field_of_view(100)
for a in eas.get_all_level_actors():
    if a.get_actor_label().startswith("Kamera_K"): cams.append((a.get_actor_label()[7:], a))
cams.sort()
les.save_current_level()
unreal.log(f"A9_DUZELT olceklenen={n} kamera={len(cams)}")
st_ = {"i": 0, "f": 0}
def _tick(dt):
    st_["f"] += 1
    if st_["f"] < 60: return
    st_["f"] = 0
    if st_["i"] < len(cams):
        nm, a = cams[st_["i"]]; unreal.AutomationLibrary.take_high_res_screenshot(1920, 1080, f"A9_Kokpit_UE2_{nm}.png", a); st_["i"] += 1; return
    unreal.unregister_slate_post_tick_callback(st_["h"]); unreal.log("A9_DUZELT_BITTI")
st_["h"] = unreal.register_slate_post_tick_callback(_tick)
