# Play'de pilot başını DSKY'ye (sol, yaw ~-70) çevirir: LookAction girdisi enjekte edilir, sonra HighResShot.
import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
p = unreal.GameplayStatics.get_player_pawn(w, 0)
p.set_editor_property("min_head_pitch", -20.0); p.set_editor_property("max_head_pitch", -18.0)
act = p.get_editor_property("look_action")
sub = None
for o in unreal.ObjectIterator(unreal.EnhancedInputLocalPlayerSubsystem):
    sub = o
S = {"t": 0.0}
def tick(dt):
    S["t"] += dt
    if S["t"] < 0.62:
        sub.inject_input_vector_for_action(act, unreal.Vector(-1.0, 0.0, 0.0), [], [])
    elif S["t"] > 1.6:
        unreal.SystemLibrary.execute_console_command(w, "HighResShot 2")
        unreal.unregister_slate_post_tick_callback(unreal._a9_bak)
old = getattr(unreal, "_a9_bak", None)
if old is not None:
    try: unreal.unregister_slate_post_tick_callback(old)
    except Exception: pass
unreal._a9_bak = unreal.register_slate_post_tick_callback(tick)
