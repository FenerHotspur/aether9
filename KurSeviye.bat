@echo off
rem Aether9 - test seviyesini (L_Test) kodla kurar. Cikti: KurSeviyeLog.txt ve SeviyeLog.txt
set "UE=C:\Program Files\Epic Games\UE_5.8"
taskkill /IM UnrealEditor.exe /F >NUL 2>&1
echo Test seviyesi kuruluyor... Bu pencere kendiliginden kapanir.
"%UE%\Engine\Binaries\Win64\UnrealEditor-Cmd.exe" "%~dp0Aether9.uproject" -run=pythonscript -script="%~dp0Tools\kurulum_test_seviyesi.py" -unattended -nosplash -nullrhi -stdout > "%~dp0KurSeviyeLog.txt" 2>&1
echo BITTI>> "%~dp0KurSeviyeLog.txt"
