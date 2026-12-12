"""Step 02c - Review the ICA/ICLabel decisions made by the pipeline (`ours` only).

Input : data/derivatives/mne-bids-pipeline-ours/sub-*/eeg/*_ica.fif and the
        pipeline's components.tsv (ICLabel label + probability per component)
Output: results/ours/ica/ (topographies, list of rejected components)

Steps (TODO):
  1. Load the ICA and the components table.
  2. Plot topographies and time courses of the rejected components.
  3. If a label looks wrong, edit components.tsv by hand and re-run only the
     apply-ICA step: mne_bids_pipeline --config configs/ours.py --steps preprocessing/_08a_apply_ica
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
