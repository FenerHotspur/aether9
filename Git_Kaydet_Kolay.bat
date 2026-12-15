@echo off
cd /d "%~dp0"
set "O=Saved\A9_GitCommit.txt"
git add PLAN_4HAFTA.md Kolay_Derle.bat Git_Kaydet_Kolay.bat Source/Aether9/Public/Core/Aether9CVars.h Source/Aether9/Private/Core/Aether9CVars.cpp Source/Aether9/Private/Spacecraft/SpacecraftFlightComponent.cpp > %O% 2>&1
git commit -m "KOLAY MOD: a9.Kolay (varsayilan 1) - cubuk serbestken arac duz tutulur, Ay yercekimi yarim; yeni tek hedef plani (A0-A4)" -m "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" -m "Claude-Session: https://claude.ai/code/session_01L4EewEMMrt86cMEu2dLmyA" >> %O% 2>&1
git log --oneline -1 >> %O% 2>&1
