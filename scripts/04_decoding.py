"""Step 04 - Time-resolved decoding of the 4 targets (own, opponent, previous own, previous opponent).

Input : data/derivatives/phases-<run>/bin-<250|50>ms/ (all 480 trials, from 03_epochs.py)
Output: results/<run>/decoding/bin-<250|50>ms/sub-*_target-<target>_acc.npy (accuracy per bin)

Steps (TODO), following step2a_decoding.m (CoSMoMVPA -> scikit-learn):
  1. Drop the first trial of each block, for all targets (468 trials remain).
  2. For each target in settings.DECODING_TARGETS: drop trials with label 0 (no response).
  3. Assign trials randomly to 10 folds.
  4. In each fold, build 20 pseudo-trials per class by averaging 4 trials.
  5. Shrinkage LDA (regularisation 0.01) on the 64 channel voltages, per time bin.
  6. Accuracy averaged over the 3 classes; fix the random seed.
  Variant: leave-one-block-out CV (12 folds, using the 'block' column; pseudo-trials only in training).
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
