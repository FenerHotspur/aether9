@echo off
rem AYFIX 1/4: ayri dal (fix/aether9-moon-stable) acar ve M_A9_Ay_Yorunge malzemesinin ozgun dosyasini yedekler. Baska hicbir sey degismez.
cd /d "%~dp0.."
if not exist Saved mkdir Saved
git branch --show-current > Saved\A9_AyFix_1.txt 2>&1
git status --short -uno >> Saved\A9_AyFix_1.txt 2>&1
git checkout -b fix/aether9-moon-stable >> Saved\A9_AyFix_1.txt 2>&1
git branch --show-current >> Saved\A9_AyFix_1.txt 2>&1
if not exist "Kaynak_Varliklar\Yedek\2026-12-07_ay" mkdir "Kaynak_Varliklar\Yedek\2026-12-07_ay"
if not exist "Kaynak_Varliklar\Yedek\2026-12-07_ay\M_A9_Ay_Yorunge.uasset.orig" copy /b "Content\_Project\Orbit\M_A9_Ay_Yorunge.uasset" "Kaynak_Varliklar\Yedek\2026-12-07_ay\M_A9_Ay_Yorunge.uasset.orig" >> Saved\A9_AyFix_1.txt 2>&1
certutil -hashfile "Content\_Project\Orbit\M_A9_Ay_Yorunge.uasset" SHA1 >> Saved\A9_AyFix_1.txt 2>&1
certutil -hashfile "Kaynak_Varliklar\Yedek\2026-12-07_ay\M_A9_Ay_Yorunge.uasset.orig" SHA1 >> Saved\A9_AyFix_1.txt 2>&1
echo BITTI>> Saved\A9_AyFix_1.txt
