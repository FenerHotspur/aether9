@echo off
cd /d "%~dp0"
git branch --show-current > Saved\A9_GitCommit.txt 2>&1
git add DURUM.md Git_Kaydet_P2.bat >> Saved\A9_GitCommit.txt 2>&1
git add Tools/a9_p2_dok.py Tools/a9_p2_yuzey.py Tools/a9_p2_geri.py Tools/a9_p2_onceki.json >> Saved\A9_GitCommit.txt 2>&1
git add Content/_Project/Cockpit/v3/Malzeme >> Saved\A9_GitCommit.txt 2>&1
git add Content/_Project/Art/Materials/Kokpit/MI_A9_TusGri.uasset >> Saved\A9_GitCommit.txt 2>&1
git add Content/_Project/Maps/A9_Demo_Kokpit.umap >> Saved\A9_GitCommit.txt 2>&1
git add Ekran_Goruntuleri/A9P2_pilot_gozu_once.png Ekran_Goruntuleri/A9P2_pilot_gozu_sonra.png Ekran_Goruntuleri/A9P2_pencere_cerceve_sonra.png Ekran_Goruntuleri/A9P2_dsky_tus_sonra.png >> Saved\A9_GitCommit.txt 2>&1
git commit -m "PART 2/3: kokpit ic panel ve metal cerceve yuzey kalitesi (M_A9_Boya'ya baglandi: mat boya, firca cizigi, hafif asinma, cok dokunulan bolgelerde leke; yeni doku yok; yalniz PIE, paket yok)" -m "Co-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>" -m "Claude-Session: https://claude.ai/code/session_01L4EewHpsuZAcffDj9WhqwK" >> Saved\A9_GitCommit.txt 2>&1
git status --short >> Saved\A9_GitCommit.txt 2>&1
git log --oneline -2 >> Saved\A9_GitCommit.txt 2>&1
echo BITTI >> Saved\A9_GitCommit.txt
