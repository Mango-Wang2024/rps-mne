"""QC - Does our Run A match the authors' result for pair 01?

Input : results/authors/decoding/ and paths.AUTHORS_DERIV/pair-01_player-*_decoding.mat
Output: results/authors/qc/compare_with_authors.png + a printed correlation / max difference

Steps (TODO):
  1. Load the authors' decoding_accuracy (scipy.io.loadmat or mat73 for v7.3 files).
  2. Correlate their time course with ours per player and target.
  3. Also use this to confirm which BDF prefix belongs to which player.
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
