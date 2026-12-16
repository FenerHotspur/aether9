@echo off
cd /d "%~dp0"
git branch --show-current > Saved\A9_GitDurum.txt 2>&1
git status --short >> Saved\A9_GitDurum.txt 2>&1
git log --oneline -3 >> Saved\A9_GitDurum.txt 2>&1
