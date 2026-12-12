"""Step 03 - Turn the pipeline's 5 s epochs into the authors' three phases and time bins.

Input : pipeline epochs (one -0.2..5 s epoch per game) + behaviour from events.tsv
Output: data/derivatives/phases-<run>/bin-<250|50>ms/sub-*_phase-<decision|response|feedback>_epo.fif
        all 480 trials, with metadata columns:
        block, trial, self, other, self_prev, other_prev, outcome (0 = no response)

Steps, following step2a_decoding.m:
  1. Interpolate bad channels (epochs.interpolate_bads()), then re-apply the average
     reference over all 64 channels (epochs.set_eeg_reference("average")). The pipeline
     computed the average without the bad channels; re-averaging after the repair gives
     the authors' order (repair first, then average over all 64).
  2. Attach behaviour metadata; for player 2, 'self' = player2_resp, 'other' = player1_resp.
     Keep every trial: removing trials is done in 04_decoding.py, per target.
  3. Crop each phase with settings.PHASES, re-zero it to its screen onset, and
     baseline -0.2..0 per phase.
  4. Average into bins of 250 ms and 50 ms: the mean of the samples strictly inside
     each window, labelled by the window's end time.
"""

import argparse
import sys
from pathlib import Path

import mne
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import settings  # noqa: E402

# Decision/Rationale: 
# 250 ms is the authors' width, 50 ms is our finer variant
# both bin widths are written for both runs
# {authors 250 ms, ours 250 ms, authors 50 ms, ours 50 ms}
BIN_WIDTHS_S = (0.25, 0.05)

def load_behaviour(sub: str) -> pd.DataFrame:
    """One row per trial with the player's own view: block, trial, self, other, ..."""
    events = pd.read_csv(
        settings.BIDS_ROOT / f"sub-{sub}" / "eeg" / f"sub-{sub}_task-RPS_events.tsv", sep="\t"
    )
    # Decision/Rationale: outcome is stored from player 1's view, so we swap the codes for player 2.
    if settings.SUBJECTS[sub]["player"] == 1:
        self_resp, other_resp = events["player1_resp"], events["player2_resp"]
        outcome = events["outcome"]
    else:
        self_resp, other_resp = events["player2_resp"], events["player1_resp"]
        # Swap 2 (player 1 wins) and 3 (player 2 wins), so 2 = this player wins.
        outcome = events["outcome"].replace({2: 3, 3: 2})

    trial = events["trial_num"]
    # Decision/Rationale: prev = the row above, as in the authors' code; the first trial
    # of each block has no real previous trial, so step 4 drops it.
    return pd.DataFrame({
        "block": (trial - 1) // settings.TRIALS_PER_BLOCK + 1,
        "trial": trial,
        "self": self_resp,
        "other": other_resp,
        "self_prev": self_resp.shift(1),
        "other_prev": other_resp.shift(1),
        "outcome": outcome,
    })


def bin_epochs(epochs: mne.Epochs, width: float) -> mne.EpochsArray:
    """Cut the phase into windows of `width` seconds, then average the samples in each window.
    Samples exactly on a window edge are left out, as in the authors' code.
    """
    # Rounding avoids floating-point noise when a sample lies exactly on a window edge.
    times = np.round(epochs.times, 6)
    starts = np.arange(0, round(times[-1] / width)) * width
    data = epochs.get_data()
    # One mean per window: trials x channels x windows.
    binned = np.stack(
        [data[:, :, (times > start) & (times < start + width)].mean(axis=2) for start in starts],
        axis=2,
    )
    # Back to MNE epochs: one value per window, labelled by the window's end time (as the authors).
    info = mne.create_info(epochs.ch_names, sfreq=1 / width, ch_types="eeg")
    binned_epochs = mne.EpochsArray(
        binned, info, tmin=width, metadata=epochs.metadata, baseline=None, verbose=False
    )
    binned_epochs.set_montage(epochs.get_montage())
    return binned_epochs


def main(run: str) -> None:
    for sub in settings.SUBJECTS:
        epochs = mne.read_epochs(
            settings.pipeline_deriv(run) / f"sub-{sub}" / "eeg" / f"sub-{sub}_task-RPS_proc-clean_epo.fif"
        )

        # Step 1: repair bad channels, then average reference over all 64 channels.
        epochs.interpolate_bads()
        epochs.set_eeg_reference("average")

        # Step 2: behaviour metadata (all 480 trials, same order as the epochs).
        epochs.metadata = load_behaviour(sub)

        for phase, window in settings.PHASES.items():
            # Step 3: cut the phase, set 0 to its screen onset, baseline -0.2..0 s.
            # The pipeline epochs start one sample after -0.2 s, so clip the decision start.
            tmin, tmax = window["crop"]
            phase_epochs = epochs.copy().crop(max(tmin, epochs.tmin), tmax)
            phase_epochs.shift_time(-window["onset"], relative=True)
            phase_epochs.apply_baseline(settings.BASELINE)

            # Step 4: one file per bin width.
            for width in BIN_WIDTHS_S:
                out_dir = settings.phases_deriv(run) / f"bin-{round(width * 1000)}ms"
                out_dir.mkdir(parents=True, exist_ok=True)
                bin_epochs(phase_epochs, width).save(
                    out_dir / f"sub-{sub}_phase-{phase}_epo.fif", overwrite=True
                )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--run",
        choices=["authors", "ours"],
        default="authors",
        help="authors = the paper's settings; ours = authors + 0.1 Hz high-pass + ICA",
    )
    main(parser.parse_args().run)
