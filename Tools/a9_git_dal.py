# Git: yeni dal acar (mevcut calisan durum once kaydedilir). Kullanim: py a9_git_dal.py <dal_adi>
import os, sys, subprocess, unreal
PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()).rstrip("/")
GITEXE = "git"
for c in (r"C:\Program Files\Git\cmd\git.exe", r"C:\Program Files\Git\bin\git.exe"):
    if os.path.exists(c): GITEXE = c; break
def git(*a):
    r = subprocess.run([GITEXE] + list(a), cwd=PROJ, capture_output=True, text=True, creationflags=0x08000000)
    return (r.stdout + r.stderr).strip()
dal = sys.argv[1]
out = ["onceki_dal: " + git("branch", "--show-current"), "onceki_commit: " + git("rev-parse", "--short", "HEAD"),
       git("status", "--short")[:1500], git("add", "-A"), git("commit", "-q", "-m", "Durum kaydi: " + dal + " oncesi calisan hal"),
       git("tag", dal.split("/")[-1] + "-oncesi"), git("checkout", "-b", dal), "aktif_dal: " + git("branch", "--show-current"),
       git("log", "--oneline", "-3")]
open(os.path.join(PROJ, "GitLog.txt"), "w", encoding="utf-8").write("\n---\n".join(out) + "\nBITTI\n")
