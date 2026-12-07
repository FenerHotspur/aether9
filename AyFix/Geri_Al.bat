@echo off
rem AYFIX GERI AL: editoru kapatir, ozgun malzemeyi yedekten geri koyar ve C++ dosyasini onceki commit'e dondurur (sonra Derle.bat calistirin).
cd /d "%~dp0.."
taskkill /IM UnrealEditor.exe /F >NUL 2>&1
timeout /t 3 /nobreak >NUL
copy /b /y "Kaynak_Varliklar\Yedek\2026-12-07_ay\M_A9_Ay_Yorunge.uasset.orig" "Content\_Project\Orbit\M_A9_Ay_Yorunge.uasset" > Saved\A9_AyFix_Geri.txt 2>&1
git checkout feat/aether9-padsync -- Source/Aether9/Private/Mission/A9StoryLoopSubsystem.cpp >> Saved\A9_AyFix_Geri.txt 2>&1
echo BITTI>> Saved\A9_AyFix_Geri.txt
