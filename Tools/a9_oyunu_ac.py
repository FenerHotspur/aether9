# Paketlenmiş oyunu pencere modunda başlatır (duman testi). "kapat" argümanıyla kapatır.
import os, sys, subprocess, unreal
proj = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
exe = os.path.join(proj, "Aether9_Windows_Test", "Windows", "Aether9.exe")
if len(sys.argv) > 1 and sys.argv[1] == "kapat":
    subprocess.run(["taskkill", "/IM", "Aether9-Win64-Development.exe", "/F"], capture_output=True)
    subprocess.run(["taskkill", "/IM", "Aether9.exe", "/F"], capture_output=True)
else:
    subprocess.Popen([exe, "-windowed", "-ResX=1280", "-ResY=720"], creationflags=0x00000008 | 0x00000200, close_fds=True)
    unreal.log("[A9] oyun başlatıldı: " + exe)
