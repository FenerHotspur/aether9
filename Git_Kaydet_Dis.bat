@echo off
cd /d "%~dp0"
git add DURUM.md Source/Aether9/Public/Spacecraft/A9EnginePlume.h Source/Aether9/Private/Spacecraft/A9EnginePlume.cpp Tools/a9_dis_kur.py Tools/a9_dis_foto.py Content/_Project/FX/M_A9_Plume.uasset Content/_Project/Maps/A9_Demo_Kokpit.umap > Saved\A9_GitCommit.txt 2>&1
git commit -m "Dis gorunum: motor itki tuyu (AA9EnginePlume + M_A9_Plume), regolit tozu PIE dogrulamasi, gunes/dolgu isik dengesi, dis foto araci" -m "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" -m "Claude-Session: https://claude.ai/code/session_01L4EewEMMrt86cMEu2dLmyA" >> Saved\A9_GitCommit.txt 2>&1
git status --short >> Saved\A9_GitCommit.txt 2>&1
git log --oneline -2 >> Saved\A9_GitCommit.txt 2>&1
