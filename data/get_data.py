"""Download the pair-01 dataset into data/raw/ (about 3.6 GB; needs about 7 GB free disk).

Source: the EEG-Rock-Paper-Scissors data repository, a copy of the OSF archive
(DOI 10.17605/OSF.IO/YJXKN), stored with Git LFS.

Requires Git and Git LFS:
  Windows: Git for Windows (https://git-scm.com) includes Git LFS
  macOS:   brew install git-lfs
  then once: git lfs install

Usage (from the repository root, any operating system):
  python data/get_data.py
"""

import subprocess
import sys
from pathlib import Path

DATA_REPO = "https://github.com/Mango-Wang2024/EEG-Rock-Paper-Scissors.git"
TARGET = Path(__file__).resolve().parent / "raw"
RAW_BDF = TARGET / "example_data" / "sub-01" / "eeg" / "sub-01_task-RPS_eeg.bdf"


def run(*cmd: str) -> None:
    print(">", " ".join(cmd))
    subprocess.run(cmd, check=True)


def main() -> None:
    if RAW_BDF.exists():
        print(f"Data already present in {TARGET}")
        return

    try:
        subprocess.run(["git", "lfs", "version"], check=True, capture_output=True)
    except (FileNotFoundError, subprocess.CalledProcessError):
        sys.exit(
            "Git LFS is not installed.\n"
            "  Windows: install Git for Windows (https://git-scm.com)\n"
            "  macOS:   brew install git-lfs\n"
            "Then run once: git lfs install"
        )

    if not (TARGET / ".git").is_dir():
        run("git", "clone", "--depth", "1", DATA_REPO, str(TARGET))
    run("git", "-C", str(TARGET), "lfs", "pull")
    run(sys.executable, str(TARGET / "restore_raw_eeg.py"))
    print(f"Done. Raw data: {RAW_BDF.parent}")


if __name__ == "__main__":
    main()
