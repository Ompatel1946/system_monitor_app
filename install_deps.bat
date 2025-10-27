@echo off
setlocal
cd /d "%~dp0"

echo Installing System Monitor Dependencies...
echo.

REM Create virtual environment if it doesn't exist
if not exist .venv (
	echo Creating virtual environment...
	py -3 -m venv .venv
)

REM Activate virtual environment
call ".venv\Scripts\activate.bat"

REM Install dependencies
echo Installing Python packages...
python -m pip install --upgrade pip
python -m pip install -r system_monitor_app\requirements.txt

echo.
echo ========================================
echo DEPENDENCIES INSTALLED!
echo ========================================
echo.
echo Now you can:
echo 1. Run: python app.py (to run directly)
echo 2. Run: build_app.bat (to create desktop executable)
echo.

pause
