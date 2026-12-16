@echo off
rem T5 GERI AL: projedeki DefaultDeviceProfiles.ini dosyasini yedekten geri koyar ve Demo_v8 kullanici katmanini (DeviceProfiles.ini) siler.
cd /d "%~dp0..\.."
copy /b /y "Kaynak_Varliklar\Yedek\2026-12-07_T5_ayar\DefaultDeviceProfiles.ini" "Config\DefaultDeviceProfiles.ini" > Saved\A9_T5_Geri.txt 2>&1
del "Aether9_Windows_Demo_v8\Windows\Aether9\Saved\Config\Windows\DeviceProfiles.ini" >> Saved\A9_T5_Geri.txt 2>&1
echo BITTI>> Saved\A9_T5_Geri.txt
