# Decoding decisions in Rock-Paper-Scissors: reproduction with MNE

Reproduction of Figure 2 of Moerel et al. (2025), *Neural decoding of competitive
decision-making in Rock-Paper-Scissors*, in Python with MNE and MNE-BIDS-Pipeline,
using the publicly available pair 01 (two participants).

The same scripts are run twice:

- **Run A (`authors`)**: the authors' preprocessing and decoding settings.
- **Run B (`ours`)**: modified preprocessing and validation choices (table below).

## Structure

```
settings.py          paths and fixed study parameters
configs/
  authors.py         MNE-BIDS-Pipeline configuration, Run A
  ours.py            MNE-BIDS-Pipeline configuration, Run B (changes marked CHANGED)
scripts/
  00_get_data.sh     download the dataset into data/raw/
  01_to_bids.py      split the hyperscanning recording into two players, write BIDS
  02a_bad_channels.py  mark bad channels
  02b_run_pipeline.sh  MNE-BIDS-Pipeline: reference, filtering, resampling, ICA, epochs
  02c_ica_review.py  review ICLabel component decisions (Run B)
  03_epochs.py       Decision / Response / Feedback epochs and time bins
  04_decoding.py     LDA with pseudo-trials for the four decoding targets
  05_stats.py        permutation test per participant
  06_plot_fig2.py    decoding time courses (Figure 2)
  qc_plots.py        quality checks: spectra, butterfly plots, ICA, comparison with authors
data/                BIDS data and derivatives (not tracked)
results/             decoding results and figures (not tracked)
```

## Pipeline: authors vs. this reproduction

| # | Step | Run A (authors) | Run B (ours) | Rationale |
|---|---|---|---|---|
| 1 | Data | pair 01, 2 participants | same | Only pair 01 is publicly available |
| 2 | Bad channels | visual inspection, interpolated | LOF, threshold 1.5, interpolated | Reproducible, stated criterion |
| 3 | Reference | average | same | |
| 4 | High-pass | none | 0.1 Hz | Slow drift removal |
| 5 | Line noise | none | 50 Hz notch | Line noise visible in raw data |
| 6 | Downsampling | 256 Hz | same | |
| 7 | Artefacts | none | ICA + ICLabel, non-brain components with p > 0.8 removed | No EOG channels recorded |
| 8 | Epochs | Decision / Response / Feedback, −200–0 ms baseline per phase | same | |
| 9 | Trials | no-response trials and first trial of each block removed | same | As in the authors' code |
| 10 | Time bins | 250 ms | 250 ms; 50 ms as variant | Temporal resolution vs. noise |
| 11 | Pseudo-trials | 20 per fold and class, 4 trials each | same | |
| 12 | Classifier | LDA, λ = 0.01 | same | |
| 13 | Cross-validation | 10-fold, random trials | 10-fold; leave-one-block-out as variant | Response mapping changes per block |
| 14 | Statistics | Bayesian t-test across participants | permutation test per participant | Group inference not possible with n = 2 |

## Usage

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

bash   scripts/00_get_data.sh
python scripts/01_to_bids.py
python scripts/02a_bad_channels.py --run authors
bash   scripts/02b_run_pipeline.sh authors
python scripts/03_epochs.py --run authors
python scripts/04_decoding.py --run authors
python scripts/05_stats.py --run authors
python scripts/06_plot_fig2.py --run authors
```

For Run B, repeat from step 02a with `--run ours` and run `02c_ica_review.py` after 02b.

## Data

`scripts/00_get_data.sh` downloads the pair-01 dataset (about 3.6 GB) into `data/raw/`.
It requires [Git LFS](https://git-lfs.com) (macOS: `brew install git-lfs`, then
`git lfs install`) and read access to the data repository.

The data are the example dataset of the OSF archive (DOI 10.17605/OSF.IO/YJXKN).
An existing local copy is used instead if it is found at `../yjxkn-osfstorage-archive`
or at the path given in `RPS_RAW_ARCHIVE`.

## Reference

Moerel, D., Grootswagers, T., Chin, J. L. L., Ciardo, F., Nijhuis, P., Quek, G. L.,
Smit, S., & Varlet, M. (2025). Neural decoding of competitive decision-making in
Rock-Paper-Scissors. *bioRxiv*. https://doi.org/10.1101/2025.01.09.632285
