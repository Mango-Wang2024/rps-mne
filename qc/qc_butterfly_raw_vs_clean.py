"""QC - Butterfly plots of the phase averages, raw vs cleaned.

Input : data/derivatives/phases-<run>/
Output: results/<run>/qc/sub-*_butterfly.png

Steps (TODO):
  1. Average all trials per phase (evoked) and plot all 64 channels on top of each other.
  2. Show the same thing for raw and cleaned data side by side.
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
