"""Step 01 - Split the hyperscanning BDF into one BIDS subject per player.

Input : paths.RAW_BDF (143 channels: '1-*' and '2-*' EEG + aux), paths.RAW_EVENTS
Output: data/bids/sub-0101 (pair 01 player 1), data/bids/sub-0102 (player 2)
Note  : --run is ignored here; both runs share the same BIDS data.

Steps (TODO):
  1. Read the BDF with mne.io.read_raw_bdf.
  2. For each subject in constants.SUBJECTS: pick its 64 channels by prefix,
     rename them to biosemi64 names (Fp1, AF7, ...) and set the montage.
  3. Build annotations 'trial' at every Decision onset from events.tsv.
  4. Write with mne_bids.write_raw_bids (task 'RPS'). Copy the behaviour
     columns (both players' responses, RTs, outcome) into events.tsv.
  5. Check the Player 1 <-> '2-' prefix mapping (see constants.py).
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
