"""Step 02b - Run MNE-BIDS-Pipeline preprocessing (reference, filtering, resampling, ICA, epochs).

Usage: python scripts/02b_run_pipeline.py --run authors|ours
The pipeline also writes an HTML report per subject in the derivatives folder.
"""

import argparse
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import settings  # noqa: E402


def main(run: str) -> None:
    config = settings.REPO_ROOT / "configs" / f"{run}.py"
    cmd = [settings.pipeline_command(), "--config", str(config), "--steps", "init,preprocessing"]
    print(">", " ".join(cmd))
    subprocess.run(cmd, check=True, cwd=settings.REPO_ROOT)
    if run == "ours":
        print("\nNext: python scripts/02c_ica_review.py (check the removed ICA components)")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--run",
        choices=["authors", "ours"],
        default="authors",
        help="authors = the paper's settings; ours = authors + 0.1 Hz high-pass + ICA",
    )
    main(parser.parse_args().run)
