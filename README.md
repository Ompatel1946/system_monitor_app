# System Monitor Desktop App

A Python desktop GUI application that displays real-time system metrics with a live CPU usage graph.

## Quick Start (One-Click Desktop App)

### Option 1: Build Desktop Executable
1. **Double-click `build_app.bat`** - This will:
   - Create a virtual environment
   - Install all dependencies
   - Build a single-file desktop executable
   - Launch the app automatically

2. **Run the app**: After building, double-click `dist\SystemMonitor.exe` anytime

### Option 2: Install Dependencies First
1. **Double-click `install_deps.bat`** - Installs all Python dependencies
2. **Run**: `python app.py` (runs directly from source)

### Option 3: Manual Installation
```bash
# Create virtual environment
python -m venv .venv

# Activate (Windows)
.venv\Scripts\activate

# Install dependencies
pip install -r system_monitor_app\requirements.txt

# Run the app
python app.py
```

## Features
- **Real-time CPU usage** with live graph (updates every 1 second)
- **Memory (RAM)** usage with used/total display
- **Disk storage** information
- **GPU details** (NVIDIA GPUs supported)
- **Network activity** (IP address, upload/download speeds)
- **Process/Thread counts**
- **Top 5 processes** by CPU usage
- **Dark/Light theme** toggle
- **Export data** to CSV

## Files Created After Build
- `dist\SystemMonitor.exe` - Single-file desktop application
- `.venv\` - Python virtual environment
- `build\` - Build temporary files

## Troubleshooting

### If PyQt5 installation fails:
```bash
.venv\Scripts\activate
pip install --upgrade pip wheel setuptools
pip install PyQt5==5.15.10
```

### If GPU info shows "N/A":
- Install NVIDIA drivers
- GPU info is optional - app works without it

### If network speeds show "--":
- Wait 1-2 seconds for initial measurement
- Network speeds are calculated from data deltas

## Project Structure
```
OS Project/
├── app.py                    # Main entry point
├── build_app.bat            # Build desktop executable
├── run_app.bat              # Launch built app
├── install_deps.bat         # Install dependencies
├── system_monitor_app/
│   ├── main.py              # Module entry point
│   ├── ui_main.py           # GUI interface
│   ├── system_info.py       # System data collection
│   └── requirements.txt     # Dependencies
└── README.md                # This file
```

## Requirements
- Python 3.7+
- Windows 10/11
- 100MB free disk space for build
