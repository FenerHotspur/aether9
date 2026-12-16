@echo off
cd /d "%~dp0"
rem Yanlislikla calisan Kur.bat'in kaydettigi varliklari son commit haline dondurur (yalnizca Content/_Project ve KurLog).
git restore -- Content/_Project KurLog.txt > Saved\A9_GitGeri.txt 2>&1
git status --short >> Saved\A9_GitGeri.txt 2>&1
