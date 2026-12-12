"""Step 05 - Plot decoding time courses over 0-5 s, 4 panels (as in Figure 2 of the paper).

Input : results/<run>/decoding/bin-<250|50>ms/
Output: results/<run>/figures/figure2_bin-<250|50>ms.png

Steps (TODO):
  1. Plot one line per player across Decision (0-2 s), Response (2-4 s), Feedback (4-5 s).
  2. Dashed chance line at 33.3 %.
  3. Overlay the authors' curves from pair-01_player-*_decoding.mat for comparison.

No statistics: the paper's group Bayes factors need all 62 participants,
so we compare our curves with the authors' curves for the same pair instead.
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
