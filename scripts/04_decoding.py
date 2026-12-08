"""Step 04 - Time-resolved decoding of the 4 targets (Figure 2 A-D).

Input : data/derivatives/phases-<run>/
Output: results/<run>/decoding/sub-*_target-<target>_acc.npy (accuracy per bin)

Steps (TODO), following step2a_decoding.m (CoSMoMVPA -> scikit-learn):
  1. For each target in constants.DECODING_TARGETS: drop trials with label 0 (no response).
  2. Assign trials randomly to 10 folds.
  3. In each fold, build 20 pseudo-trials per class by averaging 4 trials.
  4. Shrinkage LDA (regularisation 0.01) on the 64 channel voltages, per time bin.
  5. Accuracy averaged over the 3 classes; fix the random seed.
  Variant (Run B): leave-one-block-out CV (12 folds; pseudo-trials only in training).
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
