#!/usr/bin/env bash
# Download the pair-01 dataset into data/raw/ (about 3.6 GB).
# Source: the EEG-Rock-Paper-Scissors data repository (copy of the OSF archive,
# DOI 10.17605/OSF.IO/YJXKN), stored with Git LFS.
# Requires: git-lfs (macOS: brew install git-lfs; then: git lfs install)
# Usage (from the repo root): bash data/get_data.sh
set -euo pipefail

DATA_REPO="https://github.com/Mango-Wang2024/EEG-Rock-Paper-Scissors.git"
cd "$(dirname "$0")/.."
target="data/raw"

if ! git lfs version >/dev/null 2>&1; then
    echo "git-lfs is not installed. Install it first (macOS: brew install git-lfs), then run: git lfs install" >&2
    exit 1
fi

if [ -f "$target/example_data/sub-01/eeg/sub-01_task-RPS_eeg.bdf" ]; then
    echo "Data already present in $target"
    exit 0
fi

if [ ! -d "$target/.git" ]; then
    git clone --depth 1 "$DATA_REPO" "$target"
fi
git -C "$target" lfs pull
python3 "$target/restore_raw_eeg.py"
echo "Done. Raw data: $target/example_data/sub-01/eeg/"
