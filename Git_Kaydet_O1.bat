@echo off
cd /d "%~dp0"
type NUL > Saved\a9_siradaki.txt
git branch --show-current > Saved\A9_GitCommit.txt 2>&1
git add DURUM.md KONTROLLER.txt O1_Derle_Test.bat Git_Kaydet_O1.bat Config/DefaultGame.ini >> Saved\A9_GitCommit.txt 2>&1
git add Source/Aether9/Public/Mission/A9StoryLoopSubsystem.h Source/Aether9/Private/Mission/A9StoryLoopSubsystem.cpp >> Saved\A9_GitCommit.txt 2>&1
git add Source/Aether9/Public/Spacecraft/SpacecraftTelemetryComponent.h Source/Aether9/Private/Spacecraft/SpacecraftTelemetryComponent.cpp >> Saved\A9_GitCommit.txt 2>&1
git add Source/Aether9/Public/Spacecraft/GuidanceComputerComponent.h Source/Aether9/Private/Spacecraft/GuidanceComputerComponent.cpp >> Saved\A9_GitCommit.txt 2>&1
git add Source/Aether9/Private/Aether9ConsoleCommands.cpp >> Saved\A9_GitCommit.txt 2>&1
git add Tools/a9_o1_ay_kur.py Tools/a9_o1_ay_doku_uret.py Tools/a9_o1_test.py >> Saved\A9_GitCommit.txt 2>&1
git add Kaynak_Varliklar/09_Yorunge Content/_Project/Orbit >> Saved\A9_GitCommit.txt 2>&1
git add Ekran_Goruntuleri/A9O1_*.png >> Saved\A9_GitCommit.txt 2>&1
git commit -m "YORUNGE BATCH O1: NEW GAME Ay yorungesinde baslar (P62, 15 km), pencerede Ay kuresi, fren ile yumusak alcalma, kure kesintisiz uzak ufka donusur, 2500 m'de P63; DSKY N60/N63 + yeni N67 inis bolgesi, guvenli/guvensiz bolge tonlari; PIE yorunge->temas testi 0 hata; yalniz PIE, paket yok" --trailer "Co-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>" --trailer "Claude-Session: https://claude.ai/code/session_01L4EewDwWurJNUJajEgwcFV" >> Saved\A9_GitCommit.txt 2>&1
git status --short >> Saved\A9_GitCommit.txt 2>&1
git log --oneline -3 >> Saved\A9_GitCommit.txt 2>&1
echo BITTI >> Saved\A9_GitCommit.txt
exit
