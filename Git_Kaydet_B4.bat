@echo off
cd /d "%~dp0"
git add DURUM.md Source/Aether9/Public/Cockpit/BaseCockpitSwitch.h Source/Aether9/Private/Cockpit/BaseCockpitSwitch.cpp Source/Aether9/Public/Audio/SpacecraftAudioComponent.h Source/Aether9/Public/Mission/A9StoryLoopSubsystem.h Source/Aether9/Private/Mission/A9StoryLoopSubsystem.cpp Tools/a9_b4_ses.py > Saved\A9_GitCommit.txt 2>&1
git commit -m "BATCH 4: ses ve atmosfer - salter/role/DSKY bip geri bildirimi, itkiye bagli motor+govde gumburtusu+RCS, filtreli kabin ortami, vakum/dis gorunum boguklugu (PIE dogrulandi)" -m "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" -m "Claude-Session: https://claude.ai/code/session_01L4EewEMMrt86cMEu2dLmyA" >> Saved\A9_GitCommit.txt 2>&1
git status --short >> Saved\A9_GitCommit.txt 2>&1
git log --oneline -2 >> Saved\A9_GitCommit.txt 2>&1
