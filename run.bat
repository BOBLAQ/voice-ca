@echo off
cd /d "%~dp0"
call venv\Scripts\activate.bat
:: Run without a terminal window showing
pythonw jarvis.py
