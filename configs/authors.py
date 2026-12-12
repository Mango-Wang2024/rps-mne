"""MNE-BIDS-Pipeline config for `authors`: copy the authors' preprocessing as closely as possible.

Authors (FieldTrip): average reference -> interpolate bad channels -> NO filter
-> downsample to 256 Hz -> epoch -0.2..5 s around the Decision screen.

Run:   python scripts/02b_run_pipeline.py --run authors
Docs:  https://mne.tools/mne-bids-pipeline/stable/settings/
"""

from pathlib import Path

_repo = Path(__file__).resolve().parents[1]

# ---- Dataset ------------------------------------------------------------------
bids_root = _repo / "data" / "bids"
deriv_root = _repo / "data" / "derivatives" / "mne-bids-pipeline-authors"
task = "RPS"
subjects = ["0101", "0102"]  # pair 01, player 1 / player 2
ch_types = ["eeg"]
data_type = "eeg"
eeg_template_montage = "biosemi64"

# ---- Reference ----------------------------------------------------------------
eeg_reference = "average"
# Bad channels come from channels.tsv (chosen by 02a, written there by 02b). The pipeline only MARKS
# them; interpolation happens in script 03 (epochs.interpolate_bads()).

# ---- Filtering & resampling ---------------------------------------------------
l_freq = None  # authors: no filtering at all
h_freq = None
notch_freq = None
raw_resample_sfreq = 256.0

# ---- Artefacts ----------------------------------------------------------------
spatial_filter = None  # authors: no ICA
reject = None  # authors: no amplitude rejection

# ---- Epochs -------------------------------------------------------------------
# One long epoch per game; script 03 splits it into Decision/Response/Feedback
# and applies each phase's own -0.2..0 baseline (same as step2a_decoding.m).
conditions = ["trial"]
epochs_tmin = -0.2
epochs_tmax = 5.0
baseline = None
# TODO: attach behaviour (self/other/prev responses, block) via
# epochs_custom_metadata, or do it in script 03.

# ---- Steps we do ourselves ----------------------------------------------------
decode = False  # our own LDA + pseudo-trials in script 04
run_source_estimation = False

n_jobs = 1
on_error = "abort"
