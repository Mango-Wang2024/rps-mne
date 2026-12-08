"""Step 05 - Is decoding above chance? One player at a time (n = 2, so no group test).

Input : results/<run>/decoding/
Output: results/<run>/stats/sub-*_target-<target>_pvals.npy

Steps (TODO):
  1. Repeat script 04 with shuffled labels (e.g. 1000 times) to build a null distribution.
  2. Cluster-based correction over time bins.
  Replaces the authors' group Bayes factors, which need all 62 participants.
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
