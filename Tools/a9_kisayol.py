# Masaüstüne "Aether-9" kısayolu (paketli oyun, pencere/tam ekran 1920x1080). Çıktı: KisayolLog.txt
import os, subprocess, unreal
PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()).rstrip("/").replace("/", "\\")
WD = PROJ + r"\Aether9_Windows_Test\Windows"
ps = ("$d=[Environment]::GetFolderPath('Desktop');$s=(New-Object -ComObject WScript.Shell).CreateShortcut(\"$d\\Aether-9.lnk\");"
      "$s.TargetPath='%s\\Aether9.exe';$s.WorkingDirectory='%s';$s.Arguments='-ResX=1920 -ResY=1080';"
      "$s.IconLocation='%s\\Aether9.exe,0';$s.Description='Aether-9 test surumu';$s.Save();Write-Output \"$d\\Aether-9.lnk\"") % (WD, WD, WD)
r = subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", ps], capture_output=True, text=True)
open(os.path.join(PROJ, "KisayolLog.txt"), "w", encoding="utf-8").write(r.stdout + r.stderr + "\nBITTI\n")
