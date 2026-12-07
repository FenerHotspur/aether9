@echo off
rem SALT OKUNUR: dal birlestirme oncesi inceleme -> Saved\A9_GitDallar.txt
cd /d "%~dp0"
set "O=Saved\A9_GitDallar.txt"
echo HEAD: > %O%
git branch --show-current >> %O% 2>&1
echo === STATUS >> %O%
git status --short >> %O% 2>&1
echo === GRAPH >> %O%
git log --oneline --graph --decorate -40 feat/aether9-cockpit feat/aether9-padsync fix/aether9-moon-stable >> %O% 2>&1
echo === BASE cockpit-padsync >> %O%
git merge-base feat/aether9-cockpit feat/aether9-padsync >> %O% 2>&1
echo === BASE padsync-moon >> %O%
git merge-base feat/aether9-padsync fix/aether9-moon-stable >> %O% 2>&1
echo === cockpit DISINDA padsync >> %O%
git log --oneline feat/aether9-cockpit..feat/aether9-padsync >> %O% 2>&1
echo === cockpit DISINDA moon >> %O%
git log --oneline feat/aether9-cockpit..fix/aether9-moon-stable >> %O% 2>&1
echo === moon DISINDA cockpit >> %O%
git log --oneline fix/aether9-moon-stable..feat/aether9-cockpit >> %O% 2>&1
echo === DOSYA cakisma adaylari cockpit vs moon >> %O%
git diff --stat feat/aether9-cockpit...fix/aether9-moon-stable >> %O% 2>&1
git diff --stat fix/aether9-moon-stable...feat/aether9-cockpit >> %O% 2>&1
echo BITTI >> %O%
