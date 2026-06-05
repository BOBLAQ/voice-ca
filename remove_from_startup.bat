@echo off
set STARTUP=%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup
del "%STARTUP%\Jarvis.lnk" >nul 2>&1
echo Jarvis removed from startup.
pause
