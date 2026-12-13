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
  bad_channels_manual.tsv  manual changes to the automatic bad channels (`ours`)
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

Script = number of the file in `scripts/` (e.g. `03` = `03_epochs.py`). Which scripts are
already written is shown in the workflow diagram above.

| # | Step | Script | `authors` | `ours` |
|---|---|---|---|---|
| 1 | Data | `01` | pair 01, 2 players | same |
| 2 | Bad channels | `02a` | T8 of player 2, interpolated | LOF, threshold 1.5, checked by eye, interpolated |
| 3 | Reference | `02b` | average | same |
| 4 | High-pass | `02b` | none | 0.1 Hz |
| 5 | Line noise | `02b` | none | same |
| 6 | Downsampling | `02b` | 256 Hz | same |
| 7 | Artefacts | `02b`, `02c` | none | ICA + ICLabel (p > 0.8) |
| 8 | Phases | `03` | 3 phases, −200–0 ms baseline each | same |
| 9 | Trials | `04` | drop 1st trial per block; no-response trials per target | same |
| 10 | Time bins | `03` | 250 ms | 250 and 50 ms |
| 11 | Pseudo-trials | `04` | 20 per fold and class, 4 trials each | same |
| 12 | Classifier | `04` | LDA, λ = 0.01 | same |
| 13 | Cross-validation | `04` | 10-fold, random trials | same, plus leave-one-block-out |

Why `ours` differs:

- **Bad channels (2):** LOF gives a stated, repeatable criterion instead of visual inspection.
  It also flagged frontal channels, but their spectra show eye activity, not broken channels,
  so they were kept for ICA to clean (`configs/bad_channels_manual.tsv`). LOF found the same
  broken channel as the authors: T8 of player 2.
- **High-pass (4):** removes slow drift.
- **ICA (7):** no EOG channels were recorded, so ICLabel labels the components.
- **50 ms bins (10):** finer timing, but noisier; only 250 ms can be compared with the authors.
- **Leave-one-block-out (13):** the response keys change per block, so this tests whether
  decoding works on a block the classifier has never seen.

Remaining differences between the `authors` run and the paper:

- **Bad channels:** the authors' list (`participants.tsv`) is not public. Comparing our data with
  the authors' preprocessed data shows that they repaired only T8 of player 2, so we use that.
- **Order of reference and repair:** the pipeline computes the average reference without the bad
  channels; `03_epochs.py` then repairs them and re-applies the average over all 64 channels.
  The authors repaired first and then averaged over all 64, so the result is the same; only the
  route differs (the pipeline has no repair step before the reference, and ICA works better
  without the repaired channel).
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
Steps 04 and 05 take `--bin-ms 250` (default) or `--bin-ms 50`.

Comparison figure (authors 250 ms, ours 250 ms, ours 50 ms; in `results/comparison/`):
`python scripts/05_plot_fig.py --compare`

Quality-check plots (in `results/<run>/qc/`): `python scripts/qc_plots.py <psd|overlay|butterfly|ica|sources> --run ours --subject 0102`
(spectrum before/after, processed vs unprocessed, butterfly with GFP, ICA maps, ICA source spectra; `--subject` is optional).

### Manual checks (`ours` only)

Two automatic decisions are checked by eye. Disagreements go into a small table in
`configs/` (columns separated by tabs), and the script applies them when run again.

**Bad channels.** `02a_bad_channels.py --run ours` saves a check plot per player in
`results/ours/bad_channels/` (LOF score and spectrum of every channel).
Corrections go into `configs/bad_channels_manual.tsv`:

| Column | Meaning |
|---|---|
| `subject` | `0101` or `0102` |
| `channel` | channel name, e.g. `T8` |
| `decision` | `add` (LOF missed it, but it is bad) or `remove` (LOF flagged it, but it is fine) |
| `reason` | what you saw, in a few words |

Then run `02a_bad_channels.py --run ours` and `02b_run_pipeline.py --run ours` again.

**ICA components.** `02c_ica_review.py` saves one plot per removed (or doubtful) component in
`results/ours/ica_review/sub-XXXX/`, and a map of all components in `results/ours/qc/`.
Corrections go into `configs/ica_decisions.tsv`:

| Column | Meaning |
|---|---|
| `subject` | `0101` or `0102` |
| `component` | component number, as in the plots (IC 4 → `4`) |
| `decision` | `keep` (ICLabel removed it, but it is brain) or `remove` (ICLabel kept it, but it is noise) |
| `reason` | what you saw, in a few words |

Then run `02c_ica_review.py` again: it applies the decisions and re-runs only the
ICA-removal step of the pipeline. An empty table means ICLabel's choices are kept.

## Reference

Moerel, D., Grootswagers, T., Chin, J. L. L., Ciardo, F., Nijhuis, P., Quek, G. L.,
Smit, S., & Varlet, M. (2025). Neural decoding of competitive decision-making in
Rock-Paper-Scissors. *bioRxiv*. https://doi.org/10.1101/2025.01.09.632285
