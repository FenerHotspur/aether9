@echo off
rem Yeni Dunya haritasini oynamak icin (sahip, 28 Aralik 2026 22:02). Sinama calisiyorsa bitmesini bekler, sonra acar.
cd /d "%~dp0"
title Aether9 - Yeni Dunya
if not exist Saved\A9_Gece.txt goto ac
:bekle
findstr /c:"BITTI" /c:"HATASI" Saved\A9_Gece.txt >NUL && goto ac
echo Sinama suruyor. Bitince oyun kendiliginden acilacak. Bu pencereyi kapatma.
ping -n 16 127.0.0.1 >NUL
goto bekle
:ac
echo Oyun aciliyor. Ilk acilis bir iki dakika surebilir.
echo oynuyor> Saved\OYNUYOR.txt
start "" /wait "C:\Program Files\Epic Games\UE_5.8\Engine\Binaries\Win64\UnrealEditor.exe" "%~dp0Aether9.uproject" /Game/Florida/UcKm/Harita/L_A9_Florida_3km -game -A9Menu=0 -A9Prolog=0 -fullscreen -ResX=1920 -ResY=1080 -nosplash -abslog="%~dp0Saved\Logs\A9_Oyuncu.log" -ExecCmds="a9.UcKm 1"
del Saved\OYNUYOR.txt
