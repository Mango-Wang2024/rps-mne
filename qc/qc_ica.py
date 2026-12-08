"""QC - Topographies of all ICA components with their ICLabel label (Run B).

Input : pipeline ICA file + components.tsv
Output: results/ours/qc/sub-*_ica_topos.png

Steps (TODO):
  1. ica.plot_components() with the label and probability in each title.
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
