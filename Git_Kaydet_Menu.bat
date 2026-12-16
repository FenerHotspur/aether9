@echo off
cd /d "%~dp0"
git add DURUM.md Source/Aether9/Public/UI Source/Aether9/Private/UI Source/Aether9/Public/Player/AstronautPawn.h Source/Aether9/Private/Player/AstronautPawn.cpp Content/_Project/UI/Menu Content/_Project/Menu Kaynak_Varliklar/Menu Tools/a9_menu_kur.py Tools/a9_menu_doku.py Tools/a9_menu_test.py Tools/a9_dis_foto.py Tools/a9_faz2_pie.py Tools/a9_b3_hikaye.py Tools/a9_b4_ses.py Ekran_Goruntuleri/Aether9_Test/A9_Ana_Menu_PIE.jpg > Saved\A9_GitCommit.txt 2>&1
git commit -m "Ana menu (UMG): C++ widget + menu alt sistemi, kokpit penceresi kadraji, Dunya, kontrol listesi ve kurgusal amblemli kupa; CONTINUE/NEW GAME/SETTINGS/CREDITS/QUIT eylemleri, klavye/fare/gamepad gezinme (PIE dogrulandi)" -m "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" -m "Claude-Session: https://claude.ai/code/session_01L4EewEMMrt86cMEu2dLmyA" >> Saved\A9_GitCommit.txt 2>&1
git status --short >> Saved\A9_GitCommit.txt 2>&1
git log --oneline -2 >> Saved\A9_GitCommit.txt 2>&1
