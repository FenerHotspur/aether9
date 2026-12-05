# Play'de hızlı odak testi: baş öne -> odak basılı (DSKY'ye döner, FOV daralır) -> HighResShot -> bırak -> geri döner.
# Çıktı: OdakTestLog.txt
import os, unreal
PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
p = unreal.GameplayStatics.get_player_pawn(w, 0)
p.set_editor_property("min_head_pitch", -60.0); p.set_editor_property("max_head_pitch", 35.0)
cam = p.get_component_by_class(unreal.CameraComponent)
S = {"t": 0.0, "done": set(), "out": []}
def state(tag):
    r = cam.get_world_rotation(); c = p.get_attach_parent_actor().get_actor_rotation() if p.get_attach_parent_actor() else unreal.Rotator()
    S["out"].append("%-22s odak=%s  FOV %.1f  kamera yaw(araca göre) %.1f pitch %.1f" % (
        tag, p.is_quick_focus_active(), cam.get_editor_property("field_of_view"), r.yaw - c.yaw, r.pitch))
def once(tag, t, fn):
    if S["t"] >= t and tag not in S["done"]:
        S["done"].add(tag); fn()
def tick(dt):
    S["t"] += dt
    once("a", 0.0, lambda: (p.recenter_head(), None))
    once("b", 2.0, lambda: state("1 normal bakış"))
    once("c", 2.1, lambda: p.set_quick_focus_held(True))
    once("d", 4.0, lambda: (state("2 odak basılı"), unreal.SystemLibrary.execute_console_command(w, "HighResShot 2")))
    once("e", 5.0, lambda: p.set_quick_focus_held(False))
    once("f", 7.0, lambda: state("3 bırakıldı"))
    if S["t"] > 7.2:
        unreal.unregister_slate_post_tick_callback(unreal._a9_odak)
        open(os.path.join(PROJ, "OdakTestLog.txt"), "w", encoding="utf-8").write("\n".join(S["out"]) + "\n")
unreal._a9_odak = unreal.register_slate_post_tick_callback(tick)
