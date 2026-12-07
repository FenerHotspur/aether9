@echo off
rem PADSYNC 1/3: Apollo malzeme durumunu feat/aether9-cockpit dalina commit eder, sonra kumanda isi icin AYRI dal acar (feat/aether9-padsync).
cd /d "%~dp0"
if not exist Saved mkdir Saved
git branch --show-current > Saved\A9_PadSync_Git.txt 2>&1
git add DURUM.md Content/_Project/Cockpit/Apollo Content/_Project/Maps/A9_Demo_Kokpit.umap Kaynak_Varliklar/07_Dokular/Apollo Tools/a9_apollo_dsky.py Tools/a9_apollo_geri.py Tools/a9_apollo_tumu.py Tools/a9_apollo_tumu_geri.py Tools/a9_apollo_tumu_onceki.json A9_Apollo_Harita_Geri.bat Paketle_Demo_v7.bat Olcum_v7.bat OlcumSonuc_v7_Menu.txt OlcumSonuc_v7_Menusuz.txt OlcumSonuc_v7_Menusuz_Alcalma.txt >> Saved\A9_PadSync_Git.txt 2>&1
git commit -m "APOLLO: kokpit malzemeleri 42 yuva / 13 aktor (A 0.38/0.375/0.355), ince ayar (alu cizgileri, gunes alan boya); Demo_v7: menu 51.1, yorunge 54.2, alcalma 51.3 FPS, ~321 MB" -m "Co-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>" -m "Claude-Session: https://claude.ai/code/session_01L4EewE9QGfzESkxYJeEiyE" >> Saved\A9_PadSync_Git.txt 2>&1
git checkout -b feat/aether9-padsync >> Saved\A9_PadSync_Git.txt 2>&1
git branch --show-current >> Saved\A9_PadSync_Git.txt 2>&1
git log --oneline -3 >> Saved\A9_PadSync_Git.txt 2>&1
echo BITTI>> Saved\A9_PadSync_Git.txt
