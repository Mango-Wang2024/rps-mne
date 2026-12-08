"""Step 06 - Plot decoding time courses over 0-5 s, 4 panels (as in Figure 2 of the paper).

Input : results/<run>/decoding/, results/<run>/stats/
Output: results/<run>/figures/figure2.png

Steps (TODO):
  1. Plot one line per player across Decision (0-2 s), Response (2-4 s), Feedback (4-5 s).
  2. Chance level at 33.3 %; mark significant bins.
  3. Overlay the authors' curves from pair-01_player-*_decoding.mat for comparison.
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
    parser.add_argument("--run", choices=["authors", "ours"], default="authors")
    main(parser.parse_args().run)
