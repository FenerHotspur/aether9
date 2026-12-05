import os, unreal
PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
out = [n for n in dir(unreal) if ("Subsystem" in n and ("Library" in n or "Statics" in n)) or n.startswith("EnhancedInput")]
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
if w:
    pc = unreal.GameplayStatics.get_player_controller(w, 0)
    out.append("pc: " + ", ".join(m for m in dir(pc) if "local" in m.lower() or "subsystem" in m.lower() or "input" in m.lower()))
try:
    out.append("EIS: " + ", ".join(m for m in dir(unreal.EnhancedInputLocalPlayerSubsystem) if "inject" in m.lower() or "get" in m[:4]))
except Exception as e:
    out.append(str(e))
open(os.path.join(PROJ, "TaniLog.txt"), "w", encoding="utf-8").write("\n".join(out) + "\n")
