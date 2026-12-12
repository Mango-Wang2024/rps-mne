"""Step 02b - Run MNE-BIDS-Pipeline preprocessing (reference, filtering, resampling, ICA, epochs).

Usage: python scripts/02b_run_pipeline.py --run authors|ours
The pipeline also writes an HTML report per subject in the derivatives folder.
"""

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]


def find_pipeline() -> str:
    """Path of the mne_bids_pipeline command (also works on Windows)."""
    found = shutil.which("mne_bids_pipeline")
    if found:
        return found
    scripts_dir = Path(sys.executable).parent
    for name in ("mne_bids_pipeline", "mne_bids_pipeline.exe"):
        if (scripts_dir / name).exists():
            return str(scripts_dir / name)
    sys.exit("mne_bids_pipeline not found. Activate the virtual environment and run: pip install -r requirements.txt")


def main(run: str) -> None:
    config = REPO_ROOT / "configs" / f"{run}.py"
    cmd = [find_pipeline(), "--config", str(config), "--steps", "init,preprocessing"]
    print(">", " ".join(cmd))
    subprocess.run(cmd, check=True, cwd=REPO_ROOT)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--run",
        choices=["authors", "ours"],
        default="authors",
        help="authors = the paper's settings; ours = authors + 0.1 Hz high-pass + ICA",
    )
    main(parser.parse_args().run)
