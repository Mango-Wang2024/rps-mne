"""Step 02a - Decide which channels are bad, per run, and make a plot to check them.

Usage: python scripts/02a_bad_channels.py --run authors|ours
Output: results/<run>/bad_channels.tsv               (subject, channel, reason)
        results/<run>/bad_channels/sub-XXXX_check.png (LOF score + spectrum of every channel)

authors: the authors' list (participants.tsv) is not public. Comparing our data with the
         authors' own preprocessed data (pair-01_player-*_task-RPS_eeg.mat) shows that only
         T8 of player 2 differs, so that is the channel they repaired.
ours   : Local Outlier Factor (mne.preprocessing.find_bad_channels_lof), threshold 1.5,
         on the continuous data downsampled to 256 Hz and band-passed 1-100 Hz.
         Manual changes after looking at the plot go into configs/bad_channels_manual.tsv
         (add = also bad, remove = not bad).

02b_run_pipeline.py writes the chosen list into the BIDS channels.tsv before each run, so the
two runs never overwrite each other. The pipeline only marks the channels; they are repaired
(interpolated) in 03_epochs.py.
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import settings  # noqa: E402

AUTHORS_BADS = {"0101": [], "0102": ["T8"]}
LOF_THRESHOLD = 1.5
LOF_NEIGHBOURS = 20  # MNE default
MANUAL = settings.REPO_ROOT / "configs" / "bad_channels_manual.tsv"


def load_raw(subject: str):
    """Continuous BIDS data of one player, 256 Hz, 1-100 Hz (as used for LOF and the plot)."""
    from mne_bids import BIDSPath, read_raw_bids

    path = BIDSPath(subject=subject, task="RPS", datatype="eeg", root=settings.BIDS_ROOT)
    raw = read_raw_bids(path, verbose="error")
    raw.load_data(verbose="error")
    raw.info["bads"] = []
    raw.resample(settings.SFREQ_TARGET, verbose="error")
    raw.filter(1.0, 100.0, verbose="error")
    return raw


def read_manual():
    import pandas as pd

    table = pd.read_csv(MANUAL, sep="\t", comment="#", dtype=str).fillna("")
    table["subject"] = table["subject"].str.strip().str.zfill(4)
    table["decision"] = table["decision"].str.strip().str.lower()
    wrong = table[~table["decision"].isin(["add", "remove"])]
    if len(wrong):
        sys.exit(f"{MANUAL.name}: decision must be 'add' or 'remove', got {wrong['decision'].tolist()}")
    return table


def check_plot(raw, scores, bads, subject: str, run: str, path: Path) -> None:
    import matplotlib.pyplot as plt
    import numpy as np

    names = raw.ch_names
    spec = raw.compute_psd(fmin=1, fmax=100, n_fft=1024, verbose="error")
    psd_db = 10 * np.log10(spec.get_data() * 1e12)  # (µV²/Hz) in dB
    median = np.median(psd_db, axis=0)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 5.5), gridspec_kw={"width_ratios": [1.6, 1]})
    colors = ["tab:red" if n in bads else "tab:gray" for n in names]
    ax1.bar(range(len(names)), scores, color=colors)
    ax1.axhline(LOF_THRESHOLD, color="k", ls="--", lw=1, label=f"LOF threshold {LOF_THRESHOLD}")
    ax1.set_xticks(range(len(names)), names, rotation=90, fontsize=7)
    ax1.set_ylabel("LOF score (1 = like its neighbours)")
    ax1.set_title("Outlier score per channel (red = marked bad)")
    ax1.legend(loc="upper right")

    for i, n in enumerate(names):
        if n not in bads:
            ax2.plot(spec.freqs, psd_db[i], color="0.75", lw=0.6)
    for i, n in enumerate(names):
        if n in bads:
            ax2.plot(spec.freqs, psd_db[i], color="tab:red", lw=1.4, label=n)
    ax2.plot(spec.freqs, median, color="k", lw=1.2, label="median of all channels")
    ax2.set_xlabel("Frequency (Hz)")
    ax2.set_ylabel("Power (dB, µV²/Hz)")
    ax2.set_title("Spectrum per channel (red = marked bad)")
    ax2.legend(fontsize=8, loc="upper right")

    fig.suptitle(f"sub-{subject}, run '{run}': bad channels = {', '.join(bads) or 'none'}")
    fig.tight_layout()
    fig.savefig(path, dpi=110)
    plt.close(fig)


def main(run: str) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import pandas as pd
    from mne.preprocessing import find_bad_channels_lof

    out = settings.RESULTS / run
    (out / "bad_channels").mkdir(parents=True, exist_ok=True)
    manual = read_manual() if run == "ours" else None
    rows = []
    for subject in settings.SUBJECTS:
        print(f"sub-{subject}: loading and filtering the continuous data ...")
        raw = load_raw(subject)
        lof_bads, scores = find_bad_channels_lof(
            raw, n_neighbors=LOF_NEIGHBOURS, threshold=LOF_THRESHOLD, return_scores=True, verbose="error"
        )
        scores = abs(scores)  # MNE returns negative outlier factors; it compares their size with the threshold
        if run == "authors":
            bads = {ch: "repaired by the authors (inferred from their preprocessed data)" for ch in AUTHORS_BADS[subject]}
        else:
            bads = {ch: f"LOF score {scores[raw.ch_names.index(ch)]:.2f} > {LOF_THRESHOLD}" for ch in lof_bads}
            for _, m in manual[manual["subject"] == subject].iterrows():
                ch = m["channel"].strip()
                if ch not in raw.ch_names:
                    sys.exit(f"{MANUAL.name}: sub-{subject} has no channel '{ch}'")
                if m["decision"] == "add":
                    bads[ch] = f"manual: {m['reason']}"
                else:
                    bads.pop(ch, None)
        for ch, reason in bads.items():
            rows.append({"subject": subject, "channel": ch, "reason": reason})
        check_plot(raw, scores, list(bads), subject, run, out / "bad_channels" / f"sub-{subject}_check.png")
        top = sorted(zip(scores, raw.ch_names), reverse=True)[:5]
        print(f"sub-{subject}: bad = {list(bads) or 'none'}; highest LOF scores: "
              + ", ".join(f"{n} {s:.2f}" for s, n in top))

    pd.DataFrame(rows, columns=["subject", "channel", "reason"]).to_csv(out / "bad_channels.tsv", sep="\t", index=False)
    print(f"Saved {out / 'bad_channels.tsv'} and check plots in {out / 'bad_channels'}/")
    print(f"Next: python scripts/02b_run_pipeline.py --run {run}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--run",
        choices=["authors", "ours"],
        default="authors",
        help="authors = the paper's settings; ours = authors + 0.1 Hz high-pass + ICA",
    )
    main(parser.parse_args().run)
