from __future__ import annotations
import shutil
import subprocess
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
REQUIREMENTS = BASE_DIR / "requirements.txt"
DEST = BASE_DIR / "local_packages"
VENV_PYTHON = BASE_DIR / ".venv" / "Scripts" / "python.exe" if sys.platform.startswith("win") else BASE_DIR / ".venv" / "bin" / "python"


def find_python() -> Path:
    if VENV_PYTHON.exists():
        return VENV_PYTHON
    return Path(sys.executable)


def check_git() -> bool:
    return shutil.which("git") is not None


def download_requirements() -> int:
    if not REQUIREMENTS.exists():
        print(f"ERROR: requirements file not found: {REQUIREMENTS}")
        return 1

    if not check_git():
        print("ERROR: Git is required to download git+ package dependencies.")
        return 2

    DEST.mkdir(parents=True, exist_ok=True)
    python_executable = find_python()
    command = [str(python_executable), "-m", "pip", "download", "-r", str(REQUIREMENTS), "--dest", str(DEST)]
    print("Running:", " ".join(command))
    result = subprocess.run(command)
    if result.returncode == 0:
        print("\nAll packages downloaded successfully to:", DEST)
    else:
        print("\nDownload failed with exit code", result.returncode)
    return result.returncode


if __name__ == "__main__":
    sys.exit(download_requirements())
