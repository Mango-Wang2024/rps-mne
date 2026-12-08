"""Step 02c - Review the ICA/ICLabel decisions made by the pipeline (Run B only).

Input : data/derivatives/mne-bids-pipeline-ours/sub-*/eeg/*_ica.fif and the
        pipeline's components.tsv (ICLabel label + probability per component)
Output: results/ours/ica/ (topographies, list of rejected components)

Steps (TODO):
  1. Load the ICA and the components table.
  2. Plot topographies + time courses of the rejected components (M3 asks for this).
  3. If a label looks wrong, edit components.tsv by hand and re-run only the
     apply-ICA step: mne_bids_pipeline --config configs/mbp_ours.py --steps preprocessing/_08a_apply_ica
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from rps import constants, paths  # noqa: E402,F401


def main(run: str) -> None:
    raise NotImplementedError("TODO: see the steps in the docstring above")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--run", choices=["authors", "ours"], default="authors")
    main(parser.parse_args().run)
