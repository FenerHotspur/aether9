# Aether-9: kokpit içi bakış görüntüleri (Play'de, araç yerde). Baş açısı sınır hilesiyle sabitlenir,
# yaw için bakış girdisi (IA_Look) sınıra kadar enjekte edilir. Her poz: 3 sn bekle -> HighResShot 2.
#  1 ön (yaw 0, pitch -14)  2 şalter rafı + kadranlar (yaw 0, pitch -34)  3 sol konsol (yaw -78, pitch -40)
#  4 sağ konsol (yaw +78, pitch -40)        Çıktı: KokpitBakisLog.txt
import os, unreal
PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
IA = unreal.load_asset("/Game/_Project/Input/IA_Look")
G = {"ready": False, "wait": 0.0}
POSES = [("on", 0.0, -14.0), ("raf_kadran", 0.0, -34.0), ("sol_konsol", -75.0, -18.0), ("sag_konsol", 75.0, -18.0),
         ("sol_duvar_ust", -82.0, 14.0), ("sag_tavan_kenar", 70.0, 30.0)]
S = {"t": 0.0, "i": 0, "t0": 0.0, "shot": False, "out": []}
def setpose(yaw, pitch):
    p.set_editor_property("min_head_pitch", pitch); p.set_editor_property("max_head_pitch", pitch)
    p.set_editor_property("max_head_yaw", abs(yaw))
def tick(dt):
    global w, p, sub
    if not G["ready"]:
        w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
        if not w: return
        G["wait"] += dt
        if G["wait"] < 3.0: return
        p = unreal.GameplayStatics.get_player_pawn(w, 0)
        subs = [x for x in unreal.ObjectIterator(unreal.EnhancedInputLocalPlayerSubsystem)
                if not x.get_path_name().startswith("/Script") and "Default__" not in x.get_name()]
        sub = subs[-1]; G["ready"] = True
    S["t"] += dt
    if S["i"] >= len(POSES):
        unreal.unregister_slate_post_tick_callback(unreal._a9_bakis)
        p.set_editor_property("min_head_pitch", -60.0); p.set_editor_property("max_head_pitch", 35.0); p.set_editor_property("max_head_yaw", 110.0)
        open(os.path.join(PROJ, "KokpitBakisLog.txt"), "w", encoding="utf-8").write("\n".join(S["out"]) + "\nBITTI\n"); return
    name, yaw, pitch = POSES[S["i"]]
    if S["t0"] == 0.0:
        S["t0"] = S["t"]; setpose(yaw, pitch); S["shot"] = False
    el = S["t"] - S["t0"]
    if yaw != 0.0 and el < 2.2:
        sub.inject_input_vector_for_action(IA, unreal.Vector(1.0 if yaw > 0 else -1.0, 0, 0), [], [])
    if el > 3.0 and not S["shot"]:
        S["shot"] = True
        unreal.SystemLibrary.execute_console_command(w, "HighResShot 2")
        S["out"].append("%s: yaw %.0f pitch %.0f" % (name, yaw, pitch))
    if el > 4.2:
        S["i"] += 1; S["t0"] = 0.0
unreal._a9_bakis = unreal.register_slate_post_tick_callback(tick)
