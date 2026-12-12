"""Step 02b - Run MNE-BIDS-Pipeline preprocessing (reference, filtering, resampling, ICA, epochs).

Usage: python scripts/02b_run_pipeline.py --run authors|ours   (after 02a_bad_channels.py)
First writes this run's bad channels (results/<run>/bad_channels.tsv) into the BIDS
channels.tsv, then runs the pipeline with configs/<run>.py.
The pipeline also writes an HTML report per subject; it is copied to results/<run>/reports/.
"""

import argparse
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import settings  # noqa: E402


def apply_bad_channels(run: str) -> None:
    """Mark exactly this run's bad channels in each subject's BIDS channels.tsv."""
    import pandas as pd

    bad_file = settings.RESULTS / run / "bad_channels.tsv"
    if not bad_file.exists():
        sys.exit(f"{bad_file} not found. Run first: python scripts/02a_bad_channels.py --run {run}")
    bads = pd.read_csv(bad_file, sep="\t", dtype=str)
    for subject in settings.SUBJECTS:
        tsv = settings.BIDS_ROOT / f"sub-{subject}" / "eeg" / f"sub-{subject}_task-RPS_channels.tsv"
        table = pd.read_csv(tsv, sep="\t", keep_default_na=False)
        mine = bads[bads["subject"].str.zfill(4) == subject].set_index("channel")["reason"]
        new = table.copy()
        new["status"] = ["bad" if ch in mine.index else "good" for ch in new["name"]]
        new["status_description"] = [mine.get(ch, "n/a") for ch in new["name"]]
        if not new.equals(table):  # only touch the file if something changed (keeps the pipeline cache)
            new.to_csv(tsv, sep="\t", index=False)
        print(f"sub-{subject}: bad channels for '{run}': {list(mine.index) or 'none'}")


def main(run: str) -> None:
    apply_bad_channels(run)
    config = settings.REPO_ROOT / "configs" / f"{run}.py"
    cmd = [settings.pipeline_command(), "--config", str(config), "--steps", "init,preprocessing"]
    print(">", " ".join(cmd))
    subprocess.run(cmd, check=True, cwd=settings.REPO_ROOT)
    settings.save_reports(run)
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
