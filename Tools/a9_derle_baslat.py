# DerleVeAc.bat'i editörden bağımsız (ayrık) bir pencerede başlatır.
import os, subprocess, unreal
bat = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), "DerleVeAc.bat")
subprocess.Popen(["cmd.exe", "/c", "start", "A9 Derle", bat], creationflags=0x00000008 | 0x00000200, close_fds=True)
unreal.log("[A9] derleme başlatıldı: " + bat)
