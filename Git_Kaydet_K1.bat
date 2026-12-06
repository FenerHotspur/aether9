@echo off
cd /d "%~dp0"
type NUL > Saved\a9_siradaki.txt
git branch --show-current > Saved\A9_GitCommit.txt 2>&1
git add DURUM.md KONTROLLER.txt Git_Kaydet_K1.bat K1_Derle_Test.bat >> Saved\A9_GitCommit.txt 2>&1
git add Source/Aether9/Public/Player/AstronautPawn.h Source/Aether9/Private/Player/AstronautPawn.cpp >> Saved\A9_GitCommit.txt 2>&1
git add Tools/a9_k1_kontrol_test.py >> Saved\A9_GitCommit.txt 2>&1
git add Ekran_Goruntuleri/A9K1_*.png >> Saved\A9_GitCommit.txt 2>&1
git commit -m "KONTROL BATCH K1: panel modunda klavyeden DSKY girisi (0-9, V/N/Enter/CLR/RSET/PRO/KEY REL/+/-; fiziksel tus + ses), panel modunda V dis kamerayi dondurmez; PIE kontrol testi (gaz kolu, motor arm salteri, DSKY klavye/fare/kumanda, menu donusu); yalniz PIE, paket yok" --trailer "Co-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>" --trailer "Claude-Session: https://claude.ai/code/session_01L4EewFfGuZyxpGW32oBa6p" >> Saved\A9_GitCommit.txt 2>&1
git status --short >> Saved\A9_GitCommit.txt 2>&1
git log --oneline -3 >> Saved\A9_GitCommit.txt 2>&1
echo BITTI >> Saved\A9_GitCommit.txt
exit
