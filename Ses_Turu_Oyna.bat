@echo off
rem Sahibin kendi eliyle dinlemesi icin: eski us, garajin onu, saat 14. Test programi calisiyorsa acilmaz.
cd /d "%~dp0"
tasklist /FI "IMAGENAME eq UnrealEditor.exe" | find /I "UnrealEditor.exe" >NUL && (echo Su an bir Aether9 testi calisiyor. Bitince yeniden dene. & pause & exit /b 1)
> Saved\a9_sira.txt echo 2.0 a9.Hava saat 14
>> Saved\a9_sira.txt echo 3.0 a9.Mp08 koy 84 40.5 90
>> Saved\a9_sira.txt echo 4.0 a9.Fl git 80.5 37 60
start "" "C:\Program Files\Epic Games\UE_5.8\Engine\Binaries\Win64\UnrealEditor.exe" "%~dp0Aether9.uproject" /Game/Florida/EskiSehir/Harita/L_A9_FL_EskiSehir -game -A9Menu=0 -A9Prolog=0 -windowed -ResX=1600 -ResY=900 -nosplash -ExecCmds="a9.Sira a9_sira.txt"
