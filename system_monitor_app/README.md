# System Monitor Application (OS Resource Tracker)

A Python desktop GUI app that displays real-time system metrics: CPU, RAM, Disk, GPU, Network, Processes/Threads, with a live CPU usage graph.

## Features
- Real-time CPU usage with graph (1s refresh)
- RAM usage (used/total)
- Disk storage (used/total)
- GPU details (name, load, memory, temperature) when available
- Network info (IP address, upload/download speed)
- Active processes and thread counts
- Top 5 processes by CPU usage
- Theme toggle (Light/Dark)
- Export current snapshot to CSV

## Tech
- Python
- PyQt5 (GUI)
- pyqtgraph (real-time plotting)
- psutil (system stats)
- GPUtil (GPU info)

## Installation
```bash
python -m venv .venv
# Windows PowerShell
. .venv/Scripts/Activate.ps1

pip install -r requirements.txt
```

## Run
```bash
python main.py
```

## Notes
- GPU information requires NVIDIA GPU drivers and `GPUtil`. If no supported GPU is detected, GPU fields are shown as N/A.
- Network upload/download speeds are computed as deltas between samples (bytes/sec), shown in human-friendly units.

## Project Structure
```
system_monitor_app/
├── main.py             # Entry point, launches GUI
├── system_info.py      # Functions to collect system stats
├── ui_main.py          # GUI layout and logic
├── requirements.txt    # Library list
└── README.md           # Project description
```

## One-click build (Windows)
- Double-click `build_app.bat` to create a virtual env, install dependencies, and build a single-file EXE using PyInstaller.
- After build, the app is at `dist/SystemMonitor.exe`. Double-click to run, or use `run_app.bat`.

If PyQt5 wheel fails, try re-running build after:
```powershell
python -m pip install --upgrade pip wheel setuptools
python -m pip install PyQt5==5.15.10
```
