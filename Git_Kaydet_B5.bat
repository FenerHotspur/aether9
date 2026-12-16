@echo off
cd /d "%~dp0"
git add DURUM.md KONTROLLER.txt Paketle_Demo_v5.bat Olcum_v5.bat OlcumSonuc_v5_Menu.txt OlcumSonuc_v5_Menusuz.txt Config/DefaultDeviceProfiles.ini Config/DefaultGame.ini Source/Aether9/Private/Core/A9PadTest.cpp Source/Aether9/Private/UI/A9MenuSubsystem.cpp Tools/a9_pad_test.py > Saved\A9_GitCommit.txt 2>&1
git commit -m "BATCH 5: Xbox kumanda dogrulamasi (a9.Pad ile enjekte), menu isigi 2.5, Series S/X profilleri Lumen/Nanite/VSM kapali, Demo_v5 paketi ve paketli olcum (menu 45.3 / menusuz 45.2 FPS, ~366/303 MB)" -m "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" -m "Claude-Session: https://claude.ai/code/session_01L4EewEMMrt86cMEu2dLmyA" >> Saved\A9_GitCommit.txt 2>&1
git status --short >> Saved\A9_GitCommit.txt 2>&1
git log --oneline -2 >> Saved\A9_GitCommit.txt 2>&1
