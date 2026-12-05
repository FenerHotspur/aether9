import unreal, subprocess, os
PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
r = subprocess.run(["git", "status", "--porcelain"], cwd=PROJ, capture_output=True, text=True).stdout
r2 = subprocess.run(["git", "branch", "--show-current"], cwd=PROJ, capture_output=True, text=True).stdout
open(os.path.join(PROJ, "Saved", "A9_GitDurum.txt"), "w", encoding="utf-8").write(r2 + "\n" + r)
