"""Step 03 - Turn the pipeline's 5 s epochs into the authors' three phases and time bins.

Input : pipeline epochs (one -0.2..5 s epoch per game) + behaviour from events.tsv
Output: data/derivatives/phases-<run>/sub-*_phase-<decision|response|feedback>_epo.fif
        with metadata columns: block, trial, self, other, self_prev, other_prev, outcome

Steps (TODO), following step2a_decoding.m:
  1. Interpolate bad channels (epochs.interpolate_bads()).
  2. Attach behaviour metadata; for player 2, 'self' = player2_resp, 'other' = player1_resp.
  3. Drop the first trial of each block (468 trials remain).
  4. Crop each phase with settings.PHASES, re-zero it to its screen onset, and
     baseline -0.2..0 per phase.
  5. Average into bins of settings.BIN_WIDTH_S (250 ms; 50 ms as a variant).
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
