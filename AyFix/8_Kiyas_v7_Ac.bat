@echo off
rem KIYAS: Demo_v7 paketini v8 ile AYNI sekilde (menusuz, yorungeden) acar. Dosya degistirmez.
start "" "%~dp0..\Aether9_Windows_Demo_v7\Windows\Aether9.exe" /Game/_Project/Maps/A9_Demo_Kokpit -A9Menu=0 -fullscreen -enablehighdpi -ResX=1920 -ResY=1080 -ExecCmds="r.SetRes 1920x1080f"
