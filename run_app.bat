@echo off
cd /d "%~dp0"

echo System Monitor App Launcher
echo.

if exist "dist\SystemMonitor.exe" (
	echo Found executable, launching...
	start "" ".\dist\SystemMonitor.exe"
) else (
	echo Executable not found. Building now...
	call build_app.bat
)
