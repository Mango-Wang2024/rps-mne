"""Quality-check plots for one subject: spectra, butterfly, ICA, comparison with the authors.

Usage: python scripts/qc_plots.py <psd|butterfly|ica|vs_authors> --run authors|ours
Output: results/<run>/qc/

psd         Power spectra before vs after preprocessing (frequency-domain view).
            TODO: raw.compute_psd(fmax=120) on raw and cleaned data, one figure;
            check that slow drift is removed (50 Hz line noise is not filtered).
butterfly   Phase averages (Decision/Response/Feedback), all 64 channels overlaid.
            TODO: evoked per phase from data/derivatives/phases-<run>/, raw vs cleaned.
ica         Topographies of all ICA components with their ICLabel label (`ours` only).
            Implemented: all components, label and probability in each title.
vs_authors  Agreement of our `authors` decoding with the authors' pair-01 results.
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
    """Grid of all ICA component maps, titled with ICLabel label and probability.

    Components removed by the pipeline (status 'bad' in components.tsv) are titled in red.
    """
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import mne
    import pandas as pd
    from mne_icalabel import label_components

    deriv = settings.pipeline_deriv(run)
    out = settings.RESULTS / run / "qc"
    out.mkdir(parents=True, exist_ok=True)

    for subject in settings.SUBJECTS:
        folder = deriv / f"sub-{subject}" / "eeg"
        ica_file = folder / f"sub-{subject}_proc-ica_ica.fif"
        if not ica_file.exists():
            sys.exit(f"No ICA found for sub-{subject}. Run: python scripts/02b_run_pipeline.py --run {run}")
        ica = mne.preprocessing.read_ica(ica_file, verbose="error")
        epochs = mne.read_epochs(folder / f"sub-{subject}_proc-icafit_epo.fif", verbose="error")
        status = pd.read_csv(folder / f"sub-{subject}_proc-ica_components.tsv", sep="\t")["status"]

        # ICLabel label + probability for every component (the table only lists removed ones).
        labels = label_components(epochs, ica, method="iclabel")

        picks = list(range(ica.n_components_))
        fig = ica.plot_components(picks=picks, ncols=8, nrows="auto", show=False)
        for idx, ax in zip(picks, fig.axes):
            removed = status.iloc[idx] == "bad"
            ax.set_title(
                f"IC {idx}\n{labels['labels'][idx]} {labels['y_pred_proba'][idx]:.2f}",
                fontsize=7,
                color="tab:red" if removed else "black",
            )
        n_removed = int((status == "bad").sum())
        fig.suptitle(
            f"ICA components, sub-{subject} (red = removed, {n_removed} of {len(picks)})",
            fontsize=11,
        )
        fig.set_size_inches(12, 13)
        path = out / f"sub-{subject}_ica_components.png"
        fig.savefig(path, dpi=120, bbox_inches="tight")
        plt.close(fig)
        print(f"Saved {path}")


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
    parser.add_argument(
        "--run",
        choices=["authors", "ours"],
        default="authors",
        help="authors = the paper's settings; ours = authors + 0.1 Hz high-pass + ICA",
    )
    args = parser.parse_args()
    PLOTS[args.plot](args.run)
