#!/usr/bin/env bash
# Step 02b - Run MNE-BIDS-Pipeline preprocessing (reference, filter, resample, ICA, epochs).
# Usage: bash scripts/02b_run_mne_bids_pipeline.sh authors|ours
set -euo pipefail
run="${1:?give 'authors' or 'ours'}"
cd "$(dirname "$0")/.."
mne_bids_pipeline --config "configs/mbp_${run}.py" --steps init,preprocessing
# The pipeline also writes an HTML report per subject in the derivatives folder.
