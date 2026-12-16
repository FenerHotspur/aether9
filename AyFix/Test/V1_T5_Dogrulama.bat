@echo off
rem T5 DOGRULAMA: Demo_v8 normal ayarlarla (konsoldan ayar DEGISTIRILMEZ, yalniz okunur) yorungeden acilir; a9.Bench 60 olcer.
start "" "%~dp0..\..\Aether9_Windows_Demo_v8\Windows\Aether9.exe" /Game/_Project/Maps/A9_Demo_Kokpit -A9Menu=0 -fullscreen -enablehighdpi -ResX=1920 -ResY=1080 -ExecCmds="r.SetRes 1920x1080f,r.ScreenPercentage,r.AntiAliasingMethod,sg.TextureQuality,sg.AntiAliasingQuality,sg.PostProcessQuality,sg.ShadowQuality,r.Streaming.MipBias,r.MaxAnisotropy,r.TemporalAA.Quality,r.TemporalAA.Upsampling,a9.Bench 60"
