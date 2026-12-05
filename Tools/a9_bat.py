# Proje kökündeki bir .bat dosyasını editörden bağımsız başlatır. Kullanım: py a9_bat.py Olcum_Tarama2.bat
import os, sys, subprocess, unreal
PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()).rstrip("/")
bat = os.path.join(PROJ, sys.argv[1]).replace("/", "\\")
subprocess.Popen(["cmd.exe", "/c", "start", "A9 " + sys.argv[1], bat], creationflags=0x00000008 | 0x00000200, close_fds=True)
