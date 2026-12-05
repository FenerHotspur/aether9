# Editor acilisinda calisir: Saved/a9_siradaki.txt icindeki betik(ler)i sirayla calistirir (satir basina: dosya [arg...]).
import unreal, os, sys, runpy, shlex
PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
f = os.path.join(PROJ, "Saved", "a9_siradaki.txt")
if os.path.exists(f):
    for line in open(f, encoding="utf-8").read().splitlines():
        if not line.strip() or line.startswith("#"): continue
        parts = shlex.split(line); path = os.path.join(PROJ, "Tools", parts[0])
        sys.argv = [path] + parts[1:]; unreal.log("A9_SIRADAKI " + line)
        try: runpy.run_path(path, run_name="__main__")
        except SystemExit as e: unreal.log_warning(f"A9_SIRADAKI cikis {e}")
