@echo off
rem Apollo DSKY testi: A9_Demo_Kokpit haritasini test oncesi yedekten BAYT-BAYT geri yukler. Unreal Editor KAPALI olmali.
cd /d "%~dp0"
tasklist | find /i "UnrealEditor" >nul && (echo Unreal Editor acik. Once kapat. & pause & exit /b 1)
if not exist "Kaynak_Varliklar\Yedek\2026-12-07_apollo\A9_Demo_Kokpit.umap.orig" (echo Yedek bulunamadi. & pause & exit /b 1)
copy /y "Kaynak_Varliklar\Yedek\2026-12-07_apollo\A9_Demo_Kokpit.umap.orig" "Content\_Project\Maps\A9_Demo_Kokpit.umap"
echo Harita geri yuklendi. Yeni varliklari silmek icin editorde: py Tools/a9_apollo_geri.py
pause
