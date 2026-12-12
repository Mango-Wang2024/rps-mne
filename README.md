# Decoding decisions in Rock-Paper-Scissors with MNE

Python/MNE reproduction and extension of the EEG decoding analyses of Moerel et al. (2025),
*Neural decoding of competitive decision-making in Rock-Paper-Scissors*, using the
publicly available pair 01 (two participants). The analysis starts from the decoding
of current and previous decisions (Figure 2 of the paper) and is designed to be extended
with further analyses.

The same scripts can be run with two sets of settings, chosen with `--run`:

- **`authors`**: exactly the authors' settings, to reproduce their result.
- **`ours`**: the same, plus a 0.1 Hz high-pass filter and ICA artefact removal,
  to test whether extra cleaning changes the result.

All commands work on Windows, macOS and Linux. On macOS/Linux, use `python3`
instead of `python` if `python` is not found.

## Getting started

**1. Install Git and Git LFS** (once per computer)

- Windows: install [Git for Windows](https://git-scm.com/download/win) (includes Git LFS).
- macOS: `brew install git-lfs`
- Linux: install `git-lfs` with your package manager.

Then run once:

```bash
git lfs install
```

**2. Clone the repository**

```bash
git clone https://github.com/Mango-Wang2024/rps-mne.git
cd rps-mne
```

**3. Create an environment and install the packages**

```bash
python -m venv .venv
```

Activate it:

- Windows: `.venv\Scripts\activate`
- macOS/Linux: `source .venv/bin/activate`

```bash
pip install -r requirements.txt
```

**4. Get the data** (about 3.6 GB into `data/raw/`; about 7 GB free disk needed)

```bash
python data/get_data.py
```

Read access to the data repository (EEG-Rock-Paper-Scissors) is required.
The data are the example dataset of the OSF archive (DOI 10.17605/OSF.IO/YJXKN).
If a local copy already exists at `../yjxkn-osfstorage-archive` (or at the path
in `RPS_RAW_ARCHIVE`), it is used and this step can be skipped.

## Workflow

Run the steps from top to bottom; each step needs the output of the one above it.

![Workflow](docs/workflow.svg)

## Structure

```
settings.py          paths and fixed study parameters
configs/
  authors.py         MNE-BIDS-Pipeline settings: the authors' choices
  ours.py            MNE-BIDS-Pipeline settings: our changes (marked CHANGED)
  ica_decisions.tsv  your manual ICA decisions that overrule ICLabel
scripts/
  01_to_bids.py      split the hyperscanning recording into two players, write BIDS
  02a_bad_channels.py  mark bad channels
  02b_run_pipeline.py  MNE-BIDS-Pipeline: reference, filtering, resampling, ICA, epochs
  02c_ica_review.py  check ICLabel's ICA decisions by eye (`ours` only)
  03_epochs.py       Decision / Response / Feedback epochs and time bins
  04_decoding.py     LDA with pseudo-trials for the four decoding targets
  05_plot_fig.py     decoding time courses, compared with the authors' curves
  qc_plots.py        quality checks: spectra, butterfly plots, ICA, comparison with authors
docs/
  workflow.svg       workflow diagram (above)
data/
  get_data.py        download the dataset into data/raw/
                     (raw, BIDS and derivative data are not tracked)
results/             decoding results and figures (not tracked)
```

## Pipeline: authors vs. this reproduction

All scripts are in `scripts/`. Which ones are already written is shown in the workflow diagram above.

| # | Step | Script | `authors` | `ours` | Rationale |
|---|---|---|---|---|---|
| 1 | Data | `01_to_bids.py` | pair 01, 2 participants | same | Only pair 01 is publicly available |
| 2 | Bad channels | `02a_bad_channels.py` | visual inspection, interpolated (list not public, so none here) | LOF, threshold 1.5, interpolated | Reproducible, stated criterion |
| 3 | Reference | `02b_run_pipeline.py` | average (bad channels left out, repaired in step 3) | same | MNE default; keeps bad-channel noise out of the reference |
| 4 | High-pass | `02b_run_pipeline.py` | none | 0.1 Hz | Slow drift removal |
| 5 | Line noise | `02b_run_pipeline.py` | none | same | |
| 6 | Downsampling | `02b_run_pipeline.py` | 256 Hz | same | |
| 7 | Artefacts | `02b_run_pipeline.py`, `02c_ica_review.py` | none | ICA + ICLabel, non-brain components with p > 0.8 removed | No EOG channels recorded |
| 8 | Epochs | `03_epochs.py` | Decision / Response / Feedback, −200–0 ms baseline per phase | same | |
| 9 | Trials | `03_epochs.py`, `04_decoding.py` | first trial of each block removed; no-response trials removed separately for each decoding target | same | As in the authors' code |
| 10 | Time bins | `03_epochs.py` | 250 ms | 250 ms and 50 ms | Finer timing, but noisier; only 250 ms can be compared with the authors |
| 11 | Pseudo-trials | `04_decoding.py` | 20 per fold and class, 4 trials each | same | |
| 12 | Classifier | `04_decoding.py` | LDA, λ = 0.01 | same | |
| 13 | Cross-validation | `04_decoding.py` | 10-fold, random trials | 10-fold; leave-one-block-out as variant | Response mapping changes per block |

Remaining differences between the `authors` run and the paper:

- **Bad channels:** the authors' list (`participants.tsv`) is not public, so no channels are repaired.
- **Order of reference and repair:** bad channels are left out of the average reference and
  interpolated afterwards in step 3 (MNE default). The authors interpolated before re-referencing.
  Both give the same result when there are no bad channels.
- **Random pseudo-trials:** the authors' MATLAB random seeds cannot be reproduced in Python,
  so small differences between the curves are expected.

The player mapping is confirmed by the authors' code: player 1 = channels `2-*`, player 2 = channels `1-*`.

## Running the analysis

```bash
python scripts/01_to_bids.py
python scripts/02a_bad_channels.py --run authors
python scripts/02b_run_pipeline.py --run authors
python scripts/03_epochs.py --run authors
python scripts/04_decoding.py --run authors
python scripts/05_plot_fig.py --run authors
```

For `ours`, repeat from step 02a with `--run ours`, and run
`python scripts/02c_ica_review.py` after 02b. Step 01 is run only once.

### Checking the ICA (`ours` only)

ICLabel decides automatically which ICA components are noise, and it can be wrong.
`02c_ica_review.py` saves one plot per removed (or doubtful) component in
`results/ours/ica_review/sub-XXXX/`, plus a table of all components.

1. Look at the plots: map, activity over trials, spectrum.
2. If you disagree with a decision, add a row to `configs/ica_decisions.tsv`, e.g.
   `0101  4  remove  ring-shaped map, not brain-like` (separated by tabs).
3. Run `python scripts/02c_ica_review.py` again. It applies your decisions and
   re-runs only the ICA-removal step of the pipeline.
Quality-check plots: `python scripts/qc_plots.py <psd|butterfly|ica|vs_authors> --run authors`.

## Reference

Moerel, D., Grootswagers, T., Chin, J. L. L., Ciardo, F., Nijhuis, P., Quek, G. L.,
Smit, S., & Varlet, M. (2025). Neural decoding of competitive decision-making in
Rock-Paper-Scissors. *bioRxiv*. https://doi.org/10.1101/2025.01.09.632285
