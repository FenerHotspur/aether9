@echo off
cd /d "%~dp0"
git branch --show-current > Saved\A9_GitCommit.txt 2>&1
git add DURUM.md Git_Kaydet_B3.bat Tools/a9_b3_hikaye.py Source/Aether9/Private/Mission/A9StoryLoopSubsystem.cpp Source/Aether9/Public/Mission/A9StoryLoopSubsystem.h >> Saved\A9_GitCommit.txt 2>&1
git commit -m "BATCH 3: hikaye dongusu ve flashback kokpit gostergelerine bagli (PIE dogrulandi); yeni turda MASTER ALARM, gaz kolu ve yakit sifirlaniyor" -m "Co-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>" -m "Claude-Session: https://claude.ai/code/session_01L4EewHNKyyxarEDGjP1ho2" >> Saved\A9_GitCommit.txt 2>&1
git status --short >> Saved\A9_GitCommit.txt 2>&1
git log --oneline -3 >> Saved\A9_GitCommit.txt 2>&1
echo BITTI >> Saved\A9_GitCommit.txt
