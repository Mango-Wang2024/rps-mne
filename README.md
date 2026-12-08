# RPS decoding: reproduce Figure 2 of Moerel et al. (2025) with MNE

Pair 01 only (2 players). Two runs through the same scripts:
**Run A `authors`** copies the authors' settings, **Run B `ours`** adds our changes
(see [docs/pipeline_table.md](docs/pipeline_table.md)).

## Structure

```
configs/
  mbp_authors.py    MNE-BIDS-Pipeline config, Run A
  mbp_ours.py       MNE-BIDS-Pipeline config, Run B (changes marked CHANGED)
rps/                shared code: paths.py (all file locations), constants.py (study facts)
scripts/            the analysis, run in order
  01_to_bids.py              split the BDF into 2 players, write BIDS
  02a_bad_channels.py        mark bad channels
  02b_run_pipeline.sh        MNE-BIDS-Pipeline: filter, notch, resample, ICA
  02c_ica_review.py          check ICLabel decisions (Run B)
  03_epochs.py               Decision/Response/Feedback epochs + time bins
  04_decoding.py             LDA + pseudo-trials, 4 targets
  05_stats.py                permutation test per player
  06_plot_fig2.py            our Figure 2
qc/                 one-subject checks for M3 (spectra, butterfly, ICA, match with authors)
data/               not in git (BIDS + derivatives)
results/            not in git (figures, decoding results)
```

## Run order

```bash
python scripts/01_to_bids.py
python scripts/02a_bad_channels.py --run authors
bash   scripts/02b_run_pipeline.sh authors
python scripts/03_epochs.py --run authors
python scripts/04_decoding.py --run authors
python scripts/05_stats.py --run authors
python scripts/06_plot_fig2.py --run authors
```
Repeat from 02a with `--run ours` (plus 02c after 02b).

## Who does what

| Part | Scripts | Interface it produces |
|---|---|---|
| Data + preprocessing | 01, 02a-c, configs, qc_psd, qc_ica | pipeline epochs in `data/derivatives/` |
| Epochs + decoding | 03, 04, qc_vs_authors | `phases-<run>/*_epo.fif`, accuracy arrays |
| Stats + figures | 05, 06, qc_butterfly | figures in `results/` |

Decoding and stats work can start on the authors' preprocessed `.mat` files
before our pipeline is ready.

## Setup

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```
