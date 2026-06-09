# Voice Cloning Project

This project is a local voice cloning GUI and package downloader.

## Setup

1. Install Git and make sure it is available in your `PATH`.
2. Open PowerShell in `d:\Shamim\University\Voice`.
3. Create the virtual environment and install the required packages:

```powershell
C:/Users/User/.local/bin/python3.11.exe -m venv .venv
& .\.venv\Scripts\python.exe -m pip install --upgrade pip setuptools wheel
& .\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## Download packages locally

If you want to download all dependencies into `local_packages` without installing them, run:

```powershell
& .\.venv\Scripts\python.exe download_local.py
```

## Run the GUI

```powershell
& .\.venv\Scripts\python.exe main.py
```

## Notes

- The GUI supports package download and dependency installation.
- The voice cloning tab is available and will require the installed `MeloTTS` / `OpenVoice` packages to be present.
- If `git+` dependencies are in `requirements.txt`, Git must be installed so `pip` can fetch them.
