@echo off
cd /d "%~dp0"
git add DURUM.md Config/DefaultDeviceProfiles.ini Content/_Project/Input/IMC_Cockpit_Base.uasset Source/Aether9/Public/Player/AstronautPawn.h Source/Aether9/Private/Player/AstronautPawn.cpp Tools/a9_pad_test.py Tools/a9_k2_imc.py Paketle_Demo_v6.bat Olcum_v6.bat OlcumSonuc_v6_Menu.txt OlcumSonuc_v6_Menusuz.txt OlcumSonuc_v6_Menusuz_Alcalma.txt > Saved\A9_GitCommit.txt 2>&1
git commit -m "K2: ic cozunurluk %%67->%%60, DSKY nisan yardimi sikilastirildi (ENTR'e 0.1 derece, komsu tusa kayma yok); Demo_v6 paketli olcum: menu 52.4, yorunge 54.7, alcalma 51.9 FPS, ~315 MB" -m "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" -m "Claude-Session: https://claude.ai/code/session_01L4EewEMMrt86cMEu2dLmyA" >> Saved\A9_GitCommit.txt 2>&1
git status --short >> Saved\A9_GitCommit.txt 2>&1
git log --oneline -2 >> Saved\A9_GitCommit.txt 2>&1
