@echo off
:: Adds Jarvis to Windows startup so it runs on every login
set STARTUP=%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup
set SCRIPT_DIR=%~dp0

echo Creating startup shortcut...

:: Create a VBScript to make the shortcut silently
set VBS=%TEMP%\make_shortcut.vbs
(
echo Set oWS = WScript.CreateObject("WScript.Shell"^)
echo sLinkFile = "%STARTUP%\Jarvis.lnk"
echo Set oLink = oWS.CreateShortcut(sLinkFile^)
echo oLink.TargetPath = "%SCRIPT_DIR%run.bat"
echo oLink.WorkingDirectory = "%SCRIPT_DIR%"
echo oLink.WindowStyle = 7
echo oLink.IconLocation = "shell32.dll,13"
echo oLink.Save
) > "%VBS%"

cscript //nologo "%VBS%"
del "%VBS%"

echo.
echo ============================================
echo  Done! Jarvis will now start automatically
echo  every time you log into Windows.
echo
echo  To remove it, run remove_from_startup.bat
echo ============================================
pause
