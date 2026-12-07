@echo off
cd /d "%~dp0"
set "O=Saved\A9_GitCommit.txt"
git add DURUM.md PLAN_4HAFTA.md Tools/a9_h1_salter.py Git_Kaydet_H1.bat > %O% 2>&1
git commit -m "H1 Sal: salter envanteri ve PIE canlilik testi (9/9 salter + 19 DSKY tusu canli, gomulu dekor salterlere dokunulmadi); plan ve durum guncellendi" -m "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" -m "Claude-Session: https://claude.ai/code/session_01L4EewEMMrt86cMEu2dLmyA" >> %O% 2>&1
git branch --show-current >> %O% 2>&1
git log --oneline -2 >> %O% 2>&1
