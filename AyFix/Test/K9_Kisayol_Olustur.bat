@echo off
rem Masaustunde "Aether9 Lunar Demo" klasoru + iki kisayol olusturur (Windows'un kendi kisayol araci ile). Hedef: Demo_v9 Aether9.exe
set "EXE=%~dp0..\..\Aether9_Windows_Demo_v9\Windows\Aether9.exe"
for %%I in ("%EXE%") do set "EXE=%%~fI"
for %%I in ("%EXE%") do set "WD=%%~dpI"
powershell -NoProfile -ExecutionPolicy Bypass -Command "$d=[Environment]::GetFolderPath('Desktop'); $f=Join-Path $d 'Aether9 Lunar Demo'; New-Item -ItemType Directory -Force -Path $f | Out-Null; $w=New-Object -ComObject WScript.Shell; foreach($p in @((Join-Path $d 'Aether9 Lunar Demo.lnk'),(Join-Path $f 'Aether9 Lunar Demo.lnk'))){ $s=$w.CreateShortcut($p); $s.TargetPath='%EXE%'; $s.WorkingDirectory='%WD%'; $s.Description='Aether9 Lunar Demo (Demo_v9)'; $s.Save() }; 'TAMAM ' + $d" > "%~dp0K9_Sonuc.txt" 2>&1
