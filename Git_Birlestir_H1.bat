@echo off
rem H1: uc dali tek calisma dalinda topla. Gecmis dogrusal (cockpit < padsync < moon-stable), cakisma yok.
rem Yedek: her dal ucuna etiket; eski dallar SILINMEZ. Cikti: Saved\A9_GitBirlestir.txt
cd /d "%~dp0"
set "O=Saved\A9_GitBirlestir.txt"
git tag yedek/2026-12-07/cockpit feat/aether9-cockpit > %O% 2>&1
git tag yedek/2026-12-07/padsync feat/aether9-padsync >> %O% 2>&1
git tag yedek/2026-12-07/moon-stable fix/aether9-moon-stable >> %O% 2>&1
git switch -c dev/aether9-ana >> %O% 2>&1
git merge --ff-only feat/aether9-cockpit >> %O% 2>&1
git merge --ff-only feat/aether9-padsync >> %O% 2>&1
git merge --ff-only fix/aether9-moon-stable >> %O% 2>&1
echo === CONFIG FARKI (commit EDILMEDI) >> %O%
git diff Config >> %O% 2>&1
git add CLAUDE.md DURUM.md PLAN_4HAFTA.md Git_Durum_K2.bat Git_Birlestir_H1.bat >> %O% 2>&1
git commit -m "H1 Pzt: 3 dal dev/aether9-ana dalinda toplandi (dogrusal, cakisma yok; yedek etiketler yedek/2026-12-07/*); 4 haftalik plan PLAN_4HAFTA.md, skill bolumu CLAUDE.md, salt okunur Git_Durum_K2.bat" -m "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" -m "Claude-Session: https://claude.ai/code/session_01L4EewEMMrt86cMEu2dLmyA" >> %O% 2>&1
echo === SONUC >> %O%
git branch --show-current >> %O% 2>&1
git log --oneline -3 >> %O% 2>&1
git tag -l "yedek/*" >> %O% 2>&1
git status --short >> %O% 2>&1
echo BITTI >> %O%
