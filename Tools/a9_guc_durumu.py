# Güç durumu tanısı (pil / adaptör, güç planı). Çıktı: GucDurumu.txt
import os, subprocess, unreal
PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
ps = ("$b=Get-CimInstance Win32_Battery; 'BatteryStatus=' + $b.BatteryStatus + ' (1=pilde, 2=adaptor)'; 'Sarj=%' + $b.EstimatedChargeRemaining;"
      "'PowerOnline=' + (Get-CimInstance -Namespace root/wmi -ClassName BatteryStatus -ErrorAction SilentlyContinue | Select-Object -First 1 -ExpandProperty PowerOnline);"
      "powercfg /getactivescheme")
r = subprocess.run(["powershell", "-NoProfile", "-Command", ps], capture_output=True, text=True, creationflags=0x08000000)
open(os.path.join(PROJ, "GucDurumu.txt"), "w", encoding="utf-8").write(r.stdout + r.stderr + "\nBITTI\n")
