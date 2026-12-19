@echo off
rem Double-click to send every changed file in this folder to GitHub (TW-ai-app/golf-gps).
rem The live app at https://tw-ai-app.github.io/golf-gps/ updates about a minute later.
cd /d "%~dp0"
set GIT="C:\Program Files\Git\cmd\git.exe"
echo Sending Golf GPS changes to GitHub...
echo.
%GIT% add -A
%GIT% diff --cached --quiet
if errorlevel 1 (
  %GIT% status --short
  %GIT% commit -q -m "Update %date% %time:~0,5%"
) else (
  echo No new changes to send.
)
rem pick up anything changed on the GitHub website first, then send ours
%GIT% pull -q --rebase origin main
if errorlevel 1 goto failed
%GIT% push -q origin main
if errorlevel 1 goto failed
echo.
echo Done. The live app updates in about a minute:
echo https://tw-ai-app.github.io/golf-gps/
echo.
pause
exit /b 0
:failed
echo.
echo Upload failed - see the message above. Nothing on the live app has changed.
echo.
pause
exit /b 1
