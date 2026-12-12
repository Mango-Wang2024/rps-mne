"""Quality-check plots: spectra, raw vs processed, butterfly, ICA, comparison with the authors.

Usage: python scripts/qc_plots.py <psd|overlay|butterfly|ica|sources|vs_authors> --run authors|ours [--subject 0102]
Output: results/<run>/qc/sub-XXXX_<plot>.png

psd         "Did our filter work?": mean spectrum (0.1-100 Hz, log axis) of the unprocessed data,
            after the high-pass, and after ICA (`ours` only).
overlay     Unprocessed (black) vs processed (red) continuous data, 10 s and 9 channels, in
            one plot. The window is the 10 s with the most blinks (detected on Fp1) (`ours` only).
butterfly   Average of all 480 preprocessed trials, every channel one line, plus the RMS over
            channels (global field power). Bad channels are interpolated, baseline -0.2..0 s.
            All trials (rock, paper, scissors) are averaged: this shows the response to the
            screens, not the information that is decoded.
ica         Topographies of all ICA components with their ICLabel label (`ours` only).
sources     Spectrum of every ICA component's time course, removed ones in red (`ours` only).
            Shows what each component is: eye = low frequencies, muscle = high, brain = alpha.
vs_authors  Agreement of our `authors` decoding with the authors' pair-01 results.
            TODO: load settings.AUTHORS_DERIV/pair-01_player-*_decoding.mat
            (scipy.io.loadmat, or h5py for v7.3 files); per player and target,
            report correlation and maximum difference.

"Unprocessed" = the recording only downsampled to 256 Hz and average-referenced
(the `authors` pipeline output), so it can be compared sample by sample.
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import settings  # noqa: E402

# Overlay channels: front (blinks), sides (eye movements, muscle), midline, back (alpha), and T8
OVERLAY_CHANNELS = ["Fp1", "Fp2", "F7", "F8", "Fz", "Cz", "T8", "Pz", "Oz"]


def qc_dir(run: str) -> Path:
    out = settings.RESULTS / run / "qc"
    out.mkdir(parents=True, exist_ok=True)
    return out


def pipeline_file(run: str, subject: str, name: str) -> Path:
    path = settings.pipeline_deriv(run) / f"sub-{subject}" / "eeg" / f"sub-{subject}_task-RPS_{name}.fif"
    if not path.exists():
        sys.exit(f"{path.name} not found. Run first: python scripts/02b_run_pipeline.py --run {run}")
    return path


def load_continuous(run: str, subject: str, name: str, interpolate: bool = True):
    """Continuous pipeline data, average-referenced; bad channels interpolated (as in step 3)."""
    import mne

    raw = mne.io.read_raw_fif(pipeline_file(run, subject, name), preload=True, verbose="error")
    raw.set_eeg_reference("average", projection=False, verbose="error")
    if interpolate and raw.info["bads"]:
        raw.interpolate_bads(verbose="error")
    return raw


def require_ours(run: str, plot: str) -> None:
    if run != "ours":
        sys.exit(f"'{plot}' compares unprocessed with processed data and is made for --run ours.")


def plot_psd(run: str, subjects: list[str]) -> None:
    """Mean spectrum over channels: unprocessed, after high-pass, after ICA (drawn by MNE)."""
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D

    require_ours(run, "psd")
    for subject in subjects:
        stages = [
            ("unprocessed (256 Hz, average reference)", "authors", "proc-filt_raw", "0.6"),
            ("after 0.1 Hz high-pass", "ours", "proc-filt_raw", "tab:blue"),
            ("after high-pass + ICA (final)", "ours", "proc-clean_raw", "tab:red"),
        ]
        fig, ax = plt.subplots(figsize=(9, 5))
        for label, src, name, color in stages:
            raw = load_continuous(src, subject, name)
            # 40 s windows -> 0.025 Hz resolution, needed to see the 0.1 Hz high-pass
            spec = raw.compute_psd(method="welch", fmin=0.05, fmax=100, n_fft=int(40 * raw.info["sfreq"]), verbose="error")
            # MNE draws the mean over channels (line) and its standard deviation (band)
            spec.plot(average=True, dB=True, xscale="log", color=color, ci="sd", ci_alpha=0.12,
                      axes=ax, show=False)
        # MNE colours its lines black by default; re-colour the mean lines it drew, in order
        lines = [ln for ln in ax.get_lines() if len(ln.get_xdata()) > 10]
        for ln, (_, _, _, color), width in zip(lines, stages, (4.0, 1.4, 1.4)):
            ln.set_color(color)
            ln.set_linewidth(width)  # grey drawn wide: above 0.1 Hz it lies under the blue line
        ax.legend([Line2D([], [], color=c, lw=w) for (*_, c), w in zip(stages, (4, 2, 2))], [s[0] for s in stages],
                  loc="lower left", fontsize=9)
        for f, txt in ((0.1, "0.1 Hz high-pass"), (10, "alpha"), (50, "50 Hz line noise (not filtered)")):
            ax.axvline(f, color="k", ls=":", lw=0.8)
            ax.text(f * 1.05, ax.get_ylim()[1] - 2, txt, fontsize=8, va="top")
        ax.set_xlabel("Frequency (Hz, log scale)")
        ax.set_title(f"Did our filter work? sub-{subject} (mean over channels ± SD)")
        fig.tight_layout()
        path = qc_dir(run) / f"sub-{subject}_psd.png"
        fig.savefig(path, dpi=130)
        plt.close(fig)
        print(f"Saved {path}")


def plot_overlay(run: str, subjects: list[str]) -> None:
    """Unprocessed (black) and processed (red) data in one plot, 10 s with the most blinks."""
    import matplotlib.pyplot as plt
    import mne
    import numpy as np

    require_ours(run, "overlay")
    window = 10.0
    for subject in subjects:
        before = load_continuous("authors", subject, "proc-filt_raw")
        after = load_continuous("ours", subject, "proc-clean_raw")
        blinks = mne.preprocessing.find_eog_events(before, ch_name="Fp1", verbose="error")[:, 0] / before.info["sfreq"]
        blinks = blinks - before.first_time
        counts = [((blinks >= b) & (blinks < b + window)).sum() for b in blinks]
        start = max(0.0, float(blinks[int(np.argmax(counts))]) - 1.0)
        stop = start + window

        picks = [ch for ch in OVERLAY_CHANNELS if ch in before.ch_names]
        b = before.copy().crop(start, stop).pick(picks).get_data() * 1e6
        a = after.copy().crop(start, stop).pick(picks).get_data() * 1e6
        b -= b.mean(1, keepdims=True)
        a -= a.mean(1, keepdims=True)
        times = np.arange(b.shape[1]) / before.info["sfreq"] + start
        step = 100.0  # µV between channels; blinks reach ~150 µV

        fig, ax = plt.subplots(figsize=(12, 8))
        for i, ch in enumerate(picks):
            off = -i * step
            ax.plot(times, b[i] + off, color="k", lw=0.7, label="unprocessed" if i == 0 else None)
            ax.plot(times, a[i] + off, color="tab:red", lw=0.7, label="processed (ours)" if i == 0 else None)
        ax.set_yticks([-i * step for i in range(len(picks))], picks)
        ax.set_ylim(-(len(picks) - 0.3) * step, 2.5 * step)
        ax.set_xlim(start, stop)
        ax.set_xlabel("Time in the recording (s)")
        ax.set_ylabel(f"channels, {step:.0f} µV apart")
        ax.set_title(f"Processed vs unprocessed, sub-{subject} (10 s with the most blinks on Fp1; "
                     f"bad channels interpolated)", fontsize=10)
        ax.legend(loc="upper left", ncol=2, fontsize=9)
        fig.tight_layout()
        path = qc_dir(run) / f"sub-{subject}_overlay.png"
        fig.savefig(path, dpi=130)
        plt.close(fig)
        print(f"Saved {path}")


def plot_butterfly(run: str, subjects: list[str]) -> None:
    """Average of all trials: every channel one line, plus the RMS over channels (GFP)."""
    import matplotlib.pyplot as plt
    import mne

    for subject in subjects:
        epochs = mne.read_epochs(pipeline_file(run, subject, "proc-clean_epo"), verbose="error")
        epochs.load_data().apply_proj(verbose="error")
        if epochs.info["bads"]:
            epochs.interpolate_bads(verbose="error")
        evoked = epochs.average().apply_baseline((-0.2, 0.0), verbose="error")
        fig = evoked.plot(gfp=True, spatial_colors=True, show=False, time_unit="s", verbose="error")
        ax = fig.axes[0]
        for t0, name in ((0.0, "Decision"), (2.0, "Response"), (4.0, "Feedback")):
            ax.axvline(t0, color="k", ls="--", lw=0.8)
            ax.text(t0 + 0.05, ax.get_ylim()[1] * 0.92, name, fontsize=9)
        ax.set_title(f"Butterfly plot, sub-{subject}, run '{run}': average of {len(epochs)} trials "
                     "(GFP = RMS over channels)", fontsize=10)
        fig.set_size_inches(12, 5)
        path = qc_dir(run) / f"sub-{subject}_butterfly.png"
        fig.savefig(path, dpi=130, bbox_inches="tight")
        plt.close(fig)
        print(f"Saved {path}")


def plot_ica(run: str, subjects: list[str]) -> None:
    """Grid of all ICA component maps, titled with ICLabel label and probability.

    Components removed by the pipeline (status 'bad' in components.tsv) are titled in red.
    """
    import matplotlib.pyplot as plt
    import mne
    import pandas as pd
    from mne_icalabel import label_components

    deriv = settings.pipeline_deriv(run)
    out = qc_dir(run)

    for subject in subjects:
        folder = deriv / f"sub-{subject}" / "eeg"
        ica_file = folder / f"sub-{subject}_proc-ica_ica.fif"
        if not ica_file.exists():
            sys.exit(f"No ICA found for sub-{subject} (ICA exists only for --run ours).")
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


def plot_sources(run: str, subjects: list[str]) -> None:
    """Spectrum of every ICA component's time course (source), drawn by MNE; removed ones in red."""
    import matplotlib.pyplot as plt
    import mne
    import pandas as pd
    from matplotlib.lines import Line2D

    require_ours(run, "sources")
    for subject in subjects:
        folder = settings.pipeline_deriv(run) / f"sub-{subject}" / "eeg"
        ica = mne.preprocessing.read_ica(folder / f"sub-{subject}_proc-ica_ica.fif", verbose="error")
        status = pd.read_csv(folder / f"sub-{subject}_proc-ica_components.tsv", sep="\t")["status"]
        raw = load_continuous(run, subject, "proc-filt_raw", interpolate=False)
        sources = ica.get_sources(raw)  # one 'misc' channel per component
        spec = sources.compute_psd(method="welch", fmin=1, fmax=100, n_fft=int(2 * raw.info["sfreq"]),
                                   picks="all", verbose="error")
        fig, ax = plt.subplots(figsize=(9, 5))
        spec.plot(picks="all", average=False, dB=True, amplitude=False, axes=ax, show=False)
        lines = [ln for ln in ax.get_lines() if len(ln.get_xdata()) > 10]
        removed = (status == "bad").to_numpy()
        for idx, ln in enumerate(lines):  # kept in grey behind, removed in red on top
            ln.set_color("tab:red" if removed[idx] else "0.7")
            ln.set_linewidth(1.0 if removed[idx] else 0.6)
            ln.set_zorder(3 if removed[idx] else 2)
        ax.legend([Line2D([], [], color="tab:red", ls="--"), Line2D([], [], color="0.7")],
                  [f"removed ({removed.sum()})", f"kept ({(~removed).sum()})"], loc="upper right", fontsize=9)
        ax.set_title(f"Source power spectrum: ICA components, sub-{subject}")
        fig.tight_layout()
        path = qc_dir(run) / f"sub-{subject}_ica_sources_psd.png"
        fig.savefig(path, dpi=130)
        plt.close(fig)
        print(f"Saved {path}")


def plot_vs_authors(run: str, subjects: list[str]) -> None:
    raise NotImplementedError


PLOTS = {
    "psd": plot_psd,
    "overlay": plot_overlay,
    "butterfly": plot_butterfly,
    "ica": plot_ica,
    "sources": plot_sources,
    "vs_authors": plot_vs_authors,
}

if __name__ == "__main__":
    import matplotlib

    matplotlib.use("Agg")
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("plot", choices=PLOTS)
    parser.add_argument(
        "--run",
        choices=["authors", "ours"],
        default="authors",
        help="authors = the paper's settings; ours = authors + 0.1 Hz high-pass + ICA",
    )
    parser.add_argument("--subject", choices=list(settings.SUBJECTS), help="one player only (default: both)")
    args = parser.parse_args()
    PLOTS[args.plot](args.run, [args.subject] if args.subject else list(settings.SUBJECTS))
