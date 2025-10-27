@echo off
setlocal
cd /d "%~dp0"

echo Building System Monitor Desktop App...
echo.

REM Create virtual environment if it doesn't exist
if not exist .venv (
	echo Creating virtual environment...
	py -3 -m venv .venv
)

REM Activate virtual environment
call ".venv\Scripts\activate.bat"

REM Upgrade pip and install dependencies
echo Installing dependencies...
python -m pip install --upgrade pip
python -m pip install -r system_monitor_app\requirements.txt
python -m pip install pyinstaller

REM Build the executable
echo Building executable...
pyinstaller --noconsole --windowed --onefile --name SystemMonitor app.py

REM Check if build was successful
if exist "dist\SystemMonitor.exe" (
	echo.
	echo ========================================
	echo BUILD SUCCESSFUL!
	echo ========================================
	echo Executable created: dist\SystemMonitor.exe
	echo.
	echo Double-click dist\SystemMonitor.exe to run the app
	echo Or run: run_app.bat
	echo.
	start "" "dist\SystemMonitor.exe"
) else (
	echo.
	echo ========================================
	echo BUILD FAILED!
	echo ========================================
	echo Check the error messages above
)

echo.
pause
