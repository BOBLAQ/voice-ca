@echo off
echo ============================================
echo   Jarvis Voice Assistant - Installer
echo ============================================
echo.

python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python not found. Install Python 3.11 first.
    pause
    exit /b 1
)

echo [1/4] Creating virtual environment...
python -m venv venv
call venv\Scripts\activate.bat

echo [2/4] Upgrading pip...
pip install --upgrade pip

echo [3/4] Installing dependencies...
pip install -r requirements.txt

echo [4/4] Downloading Hey Jarvis wake word model...
python -c "import openwakeword; openwakeword.utils.download_models(['hey_jarvis'])"

echo.
echo ============================================
echo  All done! Run Jarvis with: run.bat
echo  Say "Hey Jarvis" to activate it.
echo ============================================
pause
