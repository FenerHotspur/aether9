@echo off
rem PADSYNC: editoru kapatir, yanlislikla degisen gunluk / ayni icerikle yeniden kaydedilen IMC dosyasini geri alir, isi feat/aether9-padsync dalina commit eder. Paket YOK.
cd /d "%~dp0.."
taskkill /IM UnrealEditor.exe /F >NUL 2>&1
timeout /t 3 /nobreak >NUL
git branch --show-current > Saved\A9_PadSync_Git2.txt 2>&1
git checkout -- PaketLog.txt >> Saved\A9_PadSync_Git2.txt 2>&1
git checkout -- Content/_Project/Input/IMC_Cockpit_Panel.uasset >> Saved\A9_PadSync_Git2.txt 2>&1
git add DURUM.md KONTROLLER.txt Source/Aether9/Public/Cockpit/A9PadSyncSubsystem.h Source/Aether9/Private/Cockpit/A9PadSyncSubsystem.cpp Source/Aether9/Public/Player/AstronautPawn.h Source/Aether9/Private/Player/AstronautPawn.cpp Source/Aether9/Public/Cockpit/BaseCockpitSwitch.h Source/Aether9/Private/Cockpit/BaseCockpitSwitch.cpp Source/Aether9/Public/UI/A9MainMenuWidget.h Source/Aether9/Private/UI/A9MainMenuWidget.cpp Tools/a9_padsync_test.py Tools/a9_padsync_ia.py PadSync_1_Git_Dal.bat PadSync_2_Derle_Test.bat PadSync >> Saved\A9_PadSync_Git2.txt 2>&1
git commit -m "PADSYNC: Xbox kumandasi <-> fiziksel kokpit eslemesi (ACA el kumandasi, TTCA gaz kolu, MASTER ALARM, DSKY RSET/PRO/okuma makrosu, panelde atlama + analog tus on-izlemesi), menu CONTROLS sayfasi; PIE testi hata 0" -m "Co-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>" -m "Claude-Session: https://claude.ai/code/session_01L4EewE9QGfzESkxYJeEiyE" >> Saved\A9_PadSync_Git2.txt 2>&1
git log --oneline -3 >> Saved\A9_PadSync_Git2.txt 2>&1
git status --short -uno >> Saved\A9_PadSync_Git2.txt 2>&1
echo BITTI>> Saved\A9_PadSync_Git2.txt
