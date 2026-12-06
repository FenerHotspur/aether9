@echo off
cd /d "%~dp0"
git branch --show-current > Saved\A9_GitCommit.txt 2>&1
git add DURUM.md Git_Kaydet_B2.bat Tools/a9_b2_dok.py Tools/a9_b2_isik.py Tools/a9_b2_geri.py Tools/a9_b2_onceki.json Content/_Project/Maps/A9_Demo_Kokpit.umap Content/_Project/Cockpit/v3/Malzeme/MI_A9_Ic_Panel_Gri.uasset >> Saved\A9_GitCommit.txt 2>&1
git commit -m "BATCH 2: sinematik isik ve parlama azaltma (dolgu isiklari kisildi, pratik isiklar, antrasit ana panel, PPV bloom/grain/vinyet; PIE dogrulandi)" -m "Co-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>" -m "Claude-Session: https://claude.ai/code/session_01L4EewH6bBeQzPQRmowKv8j" >> Saved\A9_GitCommit.txt 2>&1
git status --short >> Saved\A9_GitCommit.txt 2>&1
git log --oneline -2 >> Saved\A9_GitCommit.txt 2>&1
echo BITTI >> Saved\A9_GitCommit.txt
