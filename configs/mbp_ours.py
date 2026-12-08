"""MNE-BIDS-Pipeline config, Run B: our changed preprocessing (differences marked "CHANGED").

Ours: same as Run A, plus a 0.1 Hz high-pass, a 50 Hz notch, and ICA with
ICLabel (the recording has no EOG channels, so components are labelled by ICLabel).

Run:   bash scripts/02b_run_mne_bids_pipeline.sh ours
Docs:  https://mne.tools/mne-bids-pipeline/stable/settings/
"""

from pathlib import Path

_repo = Path(__file__).resolve().parents[1]

# ---- Dataset ------------------------------------------------------------------
bids_root = _repo / "data" / "bids"
deriv_root = _repo / "data" / "derivatives" / "mne-bids-pipeline-ours"
task = "RPS"
subjects = ["0101", "0102"]  # pair 01, player 1 / player 2
ch_types = ["eeg"]
data_type = "eeg"
eeg_template_montage = "biosemi64"

# ---- Reference ----------------------------------------------------------------
eeg_reference = "average"
# Bad channels come from channels.tsv (written by 02a). The pipeline only MARKS
# them; interpolation happens in script 03 (epochs.interpolate_bads()).

# ---- Filtering & resampling ---------------------------------------------------
l_freq = 0.1  # CHANGED: remove slow drift
h_freq = None
notch_freq = 50.0  # CHANGED: line noise (prof's comment on the M2 data slide)
raw_resample_sfreq = 256.0

# ---- Artefacts ----------------------------------------------------------------
spatial_filter = "ica"  # CHANGED
ica_algorithm = "picard-extended_infomax"
ica_l_freq = 1.0  # required by ICLabel (ICA is fit on a 1-100 Hz copy)
ica_h_freq = 100.0
ica_use_icalabel = True
ica_icalabel_include = ("brain", "other")  # drop others with prob > 0.8
ica_use_eog_detection = False  # no EOG channels in this recording
ica_use_ecg_detection = False  # no ECG channel
ica_reject = None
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
