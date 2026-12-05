@echo off
rem Aether9 - editor varliklarini (Input, MPC, Blueprint) kodla kurar. Cikti: KurLog.txt ve KurulumLog.txt
set "UE=C:\Program Files\Epic Games\UE_5.8"
taskkill /IM UnrealEditor.exe /F >NUL 2>&1
echo Varliklar kuruluyor... Bu pencere kendiliginden kapanir (ilk calisma uzun surebilir).
"%UE%\Engine\Binaries\Win64\UnrealEditor-Cmd.exe" "%~dp0Aether9.uproject" -run=pythonscript -script="%~dp0Tools\kurulum_varliklari.py" -unattended -nosplash -nullrhi -stdout > "%~dp0KurLog.txt" 2>&1
echo BITTI>> "%~dp0KurLog.txt"
