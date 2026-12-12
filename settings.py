"""Paths and fixed study parameters, shared by all scripts.

Study values are taken from Moerel et al. (2025) and the authors' step2a_decoding.m.
"""

import os
import shutil
import sys
from pathlib import Path

# ---- Paths --------------------------------------------------------------------
REPO_ROOT = Path(__file__).resolve().parent


def _find_raw_archive() -> Path:
    """Original OSF archive (raw BDF, events.tsv, authors' .mat files).

    Order: $RPS_RAW_ARCHIVE, then data/raw/ (from data/get_data.py),
    then ../yjxkn-osfstorage-archive (an existing local copy).
    """
    if "RPS_RAW_ARCHIVE" in os.environ:
        return Path(os.environ["RPS_RAW_ARCHIVE"])
    for candidate in (REPO_ROOT / "data" / "raw", REPO_ROOT.parent / "yjxkn-osfstorage-archive"):
        if (candidate / "example_data").is_dir():
            return candidate
    return REPO_ROOT / "data" / "raw"


RAW_ARCHIVE = _find_raw_archive()
RAW_BDF = RAW_ARCHIVE / "example_data" / "sub-01" / "eeg" / "sub-01_task-RPS_eeg.bdf"
RAW_EVENTS = RAW_ARCHIVE / "example_data" / "sub-01" / "eeg" / "sub-01_task-RPS_events.tsv"
AUTHORS_DERIV = RAW_ARCHIVE / "example_data" / "derivatives"  # pair-01_player-*_*.mat

DATA = REPO_ROOT / "data"
BIDS_ROOT = DATA / "bids"
DERIV = DATA / "derivatives"
RESULTS = REPO_ROOT / "results"


def pipeline_deriv(run: str) -> Path:
    """Output folder of MNE-BIDS-Pipeline for run 'authors' or 'ours'."""
    return DERIV / f"mne-bids-pipeline-{run}"


def pipeline_command() -> str:
    """Path of the mne_bids_pipeline command (also works on Windows)."""
    found = shutil.which("mne_bids_pipeline")
    if found:
        return found
    scripts_dir = Path(sys.executable).parent
    for name in ("mne_bids_pipeline", "mne_bids_pipeline.exe"):
        if (scripts_dir / name).exists():
            return str(scripts_dir / name)
    sys.exit("mne_bids_pipeline not found. Activate the virtual environment and run: pip install -r requirements.txt")


def save_reports(run: str) -> None:
    """Copy the pipeline's HTML report of each subject to results/<run>/reports/ (tracked in git)."""
    out = RESULTS / run / "reports"
    out.mkdir(parents=True, exist_ok=True)
    for subject in SUBJECTS:
        report = pipeline_deriv(run) / f"sub-{subject}" / "eeg" / f"sub-{subject}_report.html"
        if report.exists():
            shutil.copy2(report, out / report.name)
    print(f"Reports copied to {out}")


def phases_deriv(run: str) -> Path:
    """Phase-split, binned epochs (output of script 03)."""
    return DERIV / f"phases-{run}"

# ---- Study parameters ---------------------------------------------------------
PAIR = "01"
# BIDS subject label -> (player number, channel prefix in the hyperscanning BDF).
# NOTE: RPS.py maps Player 1 to the "2-" prefix. Verify against the authors' .mat
# files before trusting it (see scripts/qc_plots.py, plot "vs_authors").
SUBJECTS = {
    "0101": {"player": 1, "prefix": "2-"},
    "0102": {"player": 2, "prefix": "1-"},
}

N_TRIALS = 480
N_BLOCKS = 12
TRIALS_PER_BLOCK = 40
# Authors drop the first trial of each block (no valid "previous" trial): 468 remain.
DROP_FIRST_TRIAL_OF_BLOCK = True

SFREQ_TARGET = 256.0
LINE_FREQ = 50.0

# Phase windows relative to Decision-screen onset (s), exactly as in step2a_decoding.m.
# Each phase is re-zeroed to its own screen onset and baselined on -0.2..0.
PHASES = {
    "decision": {"crop": (-0.2, 2.0), "onset": 0.0},
    "response": {"crop": (1.8, 4.0), "onset": 2.0},
    "feedback": {"crop": (3.8, 5.0), "onset": 4.0},
}
BASELINE = (-0.2, 0.0)
BIN_WIDTH_S = 0.25  # variant: 0.05

# Response codes in events.tsv (from events.json): 0 = no response.
RESPONSES = {1: "rock", 2: "paper", 3: "scissors"}
# Outcome codes: 1 = draw, 2 = player 1 wins, 3 = player 2 wins.
DECODING_TARGETS = ("self", "other", "self_prev", "other_prev")

# Decoding settings (CoSMoMVPA in the original).
N_FOLDS = 10
PSEUDO_TRIAL_SIZE = 4
PSEUDO_TRIALS_PER_FOLD_CLASS = 20
LDA_REGULARISATION = 0.01
