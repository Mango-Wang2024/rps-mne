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
  01_convert_raw_to_bids_split_players.py
  02a_mark_bad_channels_in_bids.py
  02b_run_mne_bids_pipeline.sh        filter, notch, resample, ICA (the pipeline)
  02c_review_ica_components_iclabel.py
  03_split_epochs_into_phases_and_bins.py
  04_decode_choices_lda_pseudotrials.py
  05_permutation_test_per_player.py
  06_plot_figure2_decoding_timecourse.py
qc/                 one-subject checks for M3 (spectra, butterfly, ICA, match with authors)
data/               not in git (BIDS + derivatives)
results/            not in git (figures, decoding results)
```

## Run order

```bash
python scripts/01_convert_raw_to_bids_split_players.py
python scripts/02a_mark_bad_channels_in_bids.py --run authors
bash   scripts/02b_run_mne_bids_pipeline.sh authors
python scripts/03_split_epochs_into_phases_and_bins.py --run authors
python scripts/04_decode_choices_lda_pseudotrials.py --run authors
python scripts/05_permutation_test_per_player.py --run authors
python scripts/06_plot_figure2_decoding_timecourse.py --run authors
```
Repeat from 02a with `--run ours` (plus 02c after 02b).

## Who does what

| Part | Scripts | Interface it produces |
|---|---|---|
| Data + preprocessing | 01, 02a-c, configs, qc_power_spectrum, qc_ica | pipeline epochs in `data/derivatives/` |
| Epochs + decoding | 03, 04, qc_compare_with_authors | `phases-<run>/*_epo.fif`, accuracy arrays |
| Stats + figures | 05, 06, qc_butterfly | figures in `results/` |

Decoding and stats work can start on the authors' preprocessed `.mat` files
before our pipeline is ready.

## Setup

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```
