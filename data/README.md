# data/ (not tracked by git)

After running `scripts/01_convert_raw_to_bids_split_players.py`:

```
data/
  bids/                      BIDS dataset, one subject per player
    sub-0101/                pair 01, player 1
    sub-0102/                pair 01, player 2
  derivatives/
    mne-bids-pipeline-authors/   Run A output (authors' settings)
    mne-bids-pipeline-ours/      Run B output (our settings)
    phases-authors/              Run A phase epochs + 250 ms bins
    phases-ours/                 Run B phase epochs + bins
```

The original OSF archive is read from `../yjxkn-osfstorage-archive`
(override with the `RPS_RAW_ARCHIVE` environment variable).
