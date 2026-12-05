# Olcum.bat'i editörden bağımsız başlatır (editörü kapatır, paketli oyunda a9.Bench, editörü yeniden açar).
import os, subprocess, unreal
bat = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), "Olcum.bat")
subprocess.Popen(["cmd.exe", "/c", "start", "A9 Olcum", bat], creationflags=0x00000008 | 0x00000200, close_fds=True)
