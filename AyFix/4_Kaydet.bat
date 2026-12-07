@echo off
rem AYFIX 4/4: editoru kapatir ve isi fix/aether9-moon-stable dalina commit eder. Paket YOK.
cd /d "%~dp0.."
taskkill /IM UnrealEditor.exe /F >NUL 2>&1
timeout /t 3 /nobreak >NUL
echo # bos (AyFix testi bitti)> Saved\a9_siradaki.txt
git branch --show-current > Saved\A9_AyFix_4.txt 2>&1
findstr /b /c:"fix/aether9-moon-stable" Saved\A9_AyFix_4.txt >NUL
if errorlevel 1 exit /b 1
git add DURUM.md Source/Aether9/Private/Mission/A9StoryLoopSubsystem.cpp Content/_Project/Orbit/M_A9_Ay_Yorunge.uasset Kaynak_Varliklar/Yedek/2026-12-07_ay Tools/a9_ay_detay_sabit.py Tools/a9_ay_test.py AyFix >> Saved\A9_AyFix_4.txt 2>&1
git commit -m "AYFIX: yorunge Ay'i ayrinti dokusu artik kaymaz (iki sabit doseme + capraz gecis); gorunum, isik, cozunurluk ayni" -m "Co-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>" -m "Claude-Session: https://claude.ai/code/session_01L4EewE9QGfzESkxYJeEiyE" >> Saved\A9_AyFix_4.txt 2>&1
git log --oneline -3 >> Saved\A9_AyFix_4.txt 2>&1
git status --short -uno >> Saved\A9_AyFix_4.txt 2>&1
echo BITTI>> Saved\A9_AyFix_4.txt
