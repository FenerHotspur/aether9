@echo off
cd /d "%~dp0"
git branch --show-current > Saved\A9_GitCommit.txt 2>&1
git add DURUM.md Git_Kaydet_P1.bat >> Saved\A9_GitCommit.txt 2>&1
git add Tools/a9_p1_dok.py Tools/a9_p1_isik.py Tools/a9_p1_geri.py Tools/a9_p1_onceki.json >> Saved\A9_GitCommit.txt 2>&1
git add Content/_Project/Maps/A9_Demo_Kokpit.umap >> Saved\A9_GitCommit.txt 2>&1
git add Ekran_Goruntuleri/A9P1_pilot_gozu_once.png Ekran_Goruntuleri/A9P1_pilot_gozu_sonra.png Ekran_Goruntuleri/A9P1_dsky_uyari_sonra.png Ekran_Goruntuleri/A9P1_alt_panel_sonra.png >> Saved\A9_GitCommit.txt 2>&1
git commit -m "PART 1/3: kokpit ic aydinlatmasi (dolgu kisildi, soguk gri ay yansimasi, 3 dar kehribar aksan spotu; yalniz PIE, paket yok)" -m "Co-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>" -m "Claude-Session: https://claude.ai/code/session_01L4EewHpsuZAcffDj9WhqwK" >> Saved\A9_GitCommit.txt 2>&1
git status --short >> Saved\A9_GitCommit.txt 2>&1
git log --oneline -2 >> Saved\A9_GitCommit.txt 2>&1
echo BITTI >> Saved\A9_GitCommit.txt
