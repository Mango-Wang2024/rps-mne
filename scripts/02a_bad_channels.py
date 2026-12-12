"""Step 02a - Write bad channels into each subject's BIDS channels.tsv.

The pipeline reads bad channels from channels.tsv (status = 'bad').
Input : data/bids/sub-*/eeg/*_channels.tsv
Output: same files, with the status column updated

Steps (TODO):
  run 'authors': use the authors' visually chosen bad channels (participants.tsv
                 is not in the example data -> take them from the authors' .mat
                 or ask the authors).
  run 'ours'   : detect bad channels automatically, with the threshold written
                 here (e.g. mne.preprocessing.find_bad_channels_lof, threshold=1.5).
  Log which channels were marked, and why, to results/<run>/bad_channels.tsv.
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import settings  # noqa: E402,F401


def main(run: str) -> None:
    raise NotImplementedError("TODO: see the steps in the docstring above")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--run",
        choices=["authors", "ours"],
        default="authors",
        help="authors = the paper's settings; ours = authors + 0.1 Hz high-pass + ICA",
    )
    main(parser.parse_args().run)
