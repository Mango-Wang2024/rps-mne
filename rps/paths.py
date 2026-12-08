"""All file locations in one place, so no script hard-codes a path."""

import os
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]

# Original OSF archive (raw BDF, events.tsv, authors' .mat files).
RAW_ARCHIVE = Path(
    os.environ.get("RPS_RAW_ARCHIVE", REPO_ROOT.parent / "yjxkn-osfstorage-archive")
)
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


def phases_deriv(run: str) -> Path:
    """Phase-split, binned epochs (output of script 03)."""
    return DERIV / f"phases-{run}"
