# data/ (not tracked)

Download the dataset from the repository root with `python data/get_data.py`.
The folders below are created by that script and the analysis scripts:

```
data/
  raw/                           original dataset (from get_data.py)
  bids/                          BIDS dataset, one subject per player (from 01)
    sub-0101/                    pair 01, player 1
    sub-0102/                    pair 01, player 2
  derivatives/
    mne-bids-pipeline-authors/   Run A pipeline output
    mne-bids-pipeline-ours/      Run B pipeline output
    phases-authors/              Run A phase epochs and time bins
    phases-ours/                 Run B phase epochs and time bins
```
