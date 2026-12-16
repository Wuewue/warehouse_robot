@echo off
setlocal
cd /d "%~dp0"
python -B main.py --gui
if errorlevel 1 pause
