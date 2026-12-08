"""Quality-check plots for one subject: spectra, butterfly, ICA, comparison with the authors.

Usage: python scripts/qc_plots.py <psd|butterfly|ica|vs_authors> --run authors|ours
Output: results/<run>/qc/

psd         Power spectra before vs after preprocessing (frequency-domain view).
            TODO: raw.compute_psd(fmax=120) on raw and cleaned data, one figure;
            check that the 50 Hz peak and slow drift are removed.
butterfly   Phase averages (Decision/Response/Feedback), all 64 channels overlaid.
            TODO: evoked per phase from data/derivatives/phases-<run>/, raw vs cleaned.
ica         Topographies of all ICA components with their ICLabel label (Run B).
            TODO: ica.plot_components(), label and probability in each title.
vs_authors  Agreement of our Run A decoding with the authors' pair-01 results.
            TODO: load settings.AUTHORS_DERIV/pair-01_player-*_decoding.mat
            (scipy.io.loadmat, or mat73 for v7.3 files); per player and target,
            report correlation and maximum difference; also confirm which BDF
            prefix belongs to which player.
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import settings  # noqa: E402,F401


def plot_psd(run: str) -> None:
    raise NotImplementedError


def plot_butterfly(run: str) -> None:
    raise NotImplementedError


def plot_ica(run: str) -> None:
    raise NotImplementedError


def plot_vs_authors(run: str) -> None:
    raise NotImplementedError


PLOTS = {
    "psd": plot_psd,
    "butterfly": plot_butterfly,
    "ica": plot_ica,
    "vs_authors": plot_vs_authors,
}

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("plot", choices=PLOTS)
    parser.add_argument("--run", choices=["authors", "ours"], default="authors")
    args = parser.parse_args()
    PLOTS[args.plot](args.run)
