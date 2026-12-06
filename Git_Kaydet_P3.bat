@echo off
cd /d "%~dp0"
git branch --show-current > Saved\A9_GitCommit.txt 2>&1
git add DURUM.md Git_Kaydet_P3.bat >> Saved\A9_GitCommit.txt 2>&1
git add Tools/a9_p3_cam.py Tools/a9_p3_geri.py Tools/a9_p3_onceki.json >> Saved\A9_GitCommit.txt 2>&1
git add Content/_Project/Cockpit/v3/Malzeme >> Saved\A9_GitCommit.txt 2>&1
git add Content/_Project/Art/Materials/Kokpit/MI_A9_KadranCam.uasset Content/_Project/Art/Materials/Kokpit/MI_A9_CRT.uasset >> Saved\A9_GitCommit.txt 2>&1
git add Content/_Project/Maps/A9_Demo_Kokpit.umap >> Saved\A9_GitCommit.txt 2>&1
git add Ekran_Goruntuleri/A9P3_*.png >> Saved\A9_GitCommit.txt 2>&1
git commit -m "PART 3/3: kokpit cam golgelendiricileri (pencere/gosterge cami M_A9_Cam'a baglandi: gri perde kalkti, uzay siyah, gostergeler okunur; CRT cam tozu ve specular azaltildi; yalniz PIE, paket yok)" -m "Co-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>" -m "Claude-Session: https://claude.ai/code/session_01L4EewHpsuZAcffDj9WhqwK" >> Saved\A9_GitCommit.txt 2>&1
git status --short >> Saved\A9_GitCommit.txt 2>&1
git log --oneline -3 >> Saved\A9_GitCommit.txt 2>&1
echo BITTI >> Saved\A9_GitCommit.txt
