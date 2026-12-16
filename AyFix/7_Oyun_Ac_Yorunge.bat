@echo off
rem DEMO_v8 3/3: paketli oyunu menusuz, yorungeden baslatir (canli Ay yaklasma testi icin). 1920x1080 tam ekran.
start "" "%~dp0..\Aether9_Windows_Demo_v8\Windows\Aether9.exe" /Game/_Project/Maps/A9_Demo_Kokpit -A9Menu=0 -fullscreen -enablehighdpi -ResX=1920 -ResY=1080 -ExecCmds="r.SetRes 1920x1080f"
