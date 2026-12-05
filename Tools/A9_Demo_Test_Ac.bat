@echo off
rem TEST: yeni kokpit demosu, hikaye dongusu KAPALI, tam ekran (etkilesim testi icin).
taskkill /IM Aether9.exe /F >NUL 2>&1
start "" "%~dp0..\Aether9_Windows_Demo_v4\Windows\Aether9.exe" /Game/_Project/Maps/A9_Demo_Kokpit -A9Hikaye=0 %*
