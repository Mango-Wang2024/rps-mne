"""QC - Power spectra before vs after preprocessing (the frequency-domain view).

Input : data/bids/ (raw) and the pipeline output for <run>
Output: results/<run>/qc/sub-*_psd_raw_vs_clean.png

Steps (TODO):
  1. raw.compute_psd(fmax=120) on the raw and the cleaned data.
  2. Plot both in one figure: does the 50 Hz peak disappear? Is slow drift gone?
     (the 'did-our-filter-work' plot from the M3 template).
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
