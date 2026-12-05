# Git: aktif dalda tüm değişiklikleri commit eder. Kullanım: py a9_git_commit.py "mesaj"  Çıktı: GitLog.txt
import os, sys, subprocess, unreal
PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()).rstrip("/")
GITEXE = "git"
for c in (r"C:\Program Files\Git\cmd\git.exe", r"C:\Program Files\Git\bin\git.exe"):
    if os.path.exists(c): GITEXE = c; break
def git(*a):
    r = subprocess.run([GITEXE] + list(a), cwd=PROJ, capture_output=True, text=True, creationflags=0x08000000)
    return (r.stdout + r.stderr).strip()
_stray = os.path.join(os.path.dirname(PROJ), "Tools_placeholder_ignore.txt")   # yanlışlıkla yazılan geçici dosya
if os.path.exists(_stray): os.remove(_stray)
msg = sys.argv[1] if len(sys.argv) > 1 else "A9 otonom dongu"
out = [git("add", "-A"), git("commit", "-q", "-m", msg), git("log", "--oneline", "-5"), git("branch", "--show-current"), git("status", "--short")[:2000]]
open(os.path.join(PROJ, "GitLog.txt"), "w", encoding="utf-8").write("\n---\n".join(out) + "\nBITTI\n")
