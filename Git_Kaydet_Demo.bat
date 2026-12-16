@echo off
cd /d "%~dp0"
git add DURUM.md Tools/a9_demo_kur.py Tools/a9_faz2_pie.py Content/_Project/Maps/A9_Demo_Kokpit.umap > Saved\A9_GitCommit.txt 2>&1
git commit -m "BATCH 1: kabin zemini, DSKY lamba artefakti, CRT animasyonu yeni pencerelerde, 12 uyari lambasi gorunur, 8 analog gosterge yeni ibrelerde (PIE dogrulandi)" -m "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" -m "Claude-Session: https://claude.ai/code/session_01L4EewEMMrt86cMEu2dLmyA" >> Saved\A9_GitCommit.txt 2>&1
git status --short >> Saved\A9_GitCommit.txt 2>&1
git log --oneline -2 >> Saved\A9_GitCommit.txt 2>&1
