# Play'de pilot kamerasını aşağı (DSKY + MASTER ALARM) eğip HighResShot alır. Kullanım: py ... <pitch>
import sys, unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
p = unreal.GameplayStatics.get_player_pawn(w, 0)
v = float(sys.argv[1]) if len(sys.argv) > 1 else -40.0
p.set_editor_property("min_head_pitch", min(v - 2.0, -60.0))
p.set_editor_property("max_head_pitch", v)
if len(sys.argv) > 2:
    unreal.SystemLibrary.execute_console_command(w, "HighResShot 2")
