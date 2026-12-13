"""Step 04 - Time-resolved decoding of four decision targets.

Input: Phase-specific binned EEG epochs from 03_epochs.py.
Output: Decoding accuracy per subject, target and time bin.

Method:
1. Remove the first trial of each block.
2. Remove invalid labels for the selected target.
3. Create 10 stratified cross-validation folds.
4. Generate 20 pseudotrials per class per fold by
   averaging 4 trials with balanced reuse.
5. Apply regularized LDA separately to each time bin.
6. Average balanced accuracy across folds.

The implementation approximates the authors' MATLAB
pipeline using MNE, NumPy and scikit-learn.

Differences include fold assignment, pseudotrial sampling
and LDA regularization. Leave-one-block-out CV is not
yet implemented.
"""

import argparse
import sys
from pathlib import Path
import mne
import numpy as np
from sklearn.model_selection import StratifiedKFold
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
from sklearn.metrics import balanced_accuracy_score

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import settings  # noqa: E402,F401

def filter_trials(X, metadata, target):
    valid = (
        ((metadata["trial"] - 1) % settings.TRIALS_PER_BLOCK != 0)
        & metadata[target].isin([1, 2, 3])
    )

    X = X[valid.to_numpy()]
    y = metadata.loc[valid, target].to_numpy(dtype=int)

    return X, y

def create_folds(X, y):
    cv = StratifiedKFold(
        n_splits=settings.N_FOLDS,
        shuffle=True,
        random_state=42
    )

    return list(cv.split(X, y))

def create_pseudotrials(X, y, rng):
    pseudo_X = []
    pseudo_y = []

    for label in [1, 2, 3]:
        indices = np.where(y == label)[0]
        usage = np.zeros(len(indices), dtype=int)

        for _ in range(settings.PSEUDO_TRIALS_PER_FOLD_CLASS):
            order = rng.permutation(len(indices))
            order = order[np.argsort(usage[order], kind="stable")]

            selected = order[:settings.PSEUDO_TRIAL_SIZE]
            usage[selected] += 1

            pseudo_X.append(X[indices[selected]].mean(axis=0))
            pseudo_y.append(label)

    return np.array(pseudo_X), np.array(pseudo_y)

def decode_fold(X_train, y_train, X_test, y_test):
    n_bins = X_train.shape[2]
    accuracies = np.zeros(n_bins)

    for t in range(n_bins):
        clf = LinearDiscriminantAnalysis(
            solver="lsqr",
            shrinkage=settings.LDA_REGULARISATION
        )

        clf.fit(X_train[:, :, t], y_train)

        predictions = clf.predict(X_test[:, :, t])

        accuracies[t] = balanced_accuracy_score(
            y_test, predictions
        )

    return accuracies

def decode_target(X, y):
    rng = np.random.default_rng(42)
    folds = create_folds(X, y)

    pseudo_folds = []

    for _, test_idx in folds:
        X_pseudo, y_pseudo = create_pseudotrials(
            X[test_idx], y[test_idx], rng
        )
        pseudo_folds.append((X_pseudo, y_pseudo))

    fold_accuracies = []

    for i in range(len(pseudo_folds)):
        X_test, y_test = pseudo_folds[i]

        X_train = np.concatenate([
            x for j, (x, y) in enumerate(pseudo_folds)
            if j != i
        ])

        y_train = np.concatenate([
            y for j, (x, y) in enumerate(pseudo_folds)
            if j != i
        ])

        accuracies = decode_fold(
            X_train, y_train, X_test, y_test
        )

        fold_accuracies.append(accuracies)

    return np.mean(fold_accuracies, axis=0)

def main(run: str, bin_ms: int = 250) -> None:
    input_dir = settings.phases_deriv(run) / f"bin-{bin_ms}ms"

    output_dir = (
        settings.RESULTS / run / "decoding" / f"bin-{bin_ms}ms"
    )
    output_dir.mkdir(parents=True, exist_ok=True)

    for subject in settings.SUBJECTS:
        phase_data = []
        reference_metadata = None
        reference_channels = None

        for phase in ["decision", "response", "feedback"]:
            path = input_dir / f"sub-{subject}_phase-{phase}_epo.fif"

            epochs = mne.read_epochs(
                path, preload=True, verbose=False
            )

            X = epochs.get_data()
            metadata = epochs.metadata

            if reference_metadata is None:
                reference_metadata = metadata
                reference_channels = epochs.ch_names
            else:
                assert metadata.equals(reference_metadata)
                assert epochs.ch_names == reference_channels

            phase_data.append(X)

        X = np.concatenate(phase_data, axis=2)

        for target in settings.DECODING_TARGETS:
            X_valid, y = filter_trials(X, metadata, target)

            print(f"Decoding {subject}: {target}")
            print(f"Valid trials: {len(y)}")
            print(f"Class counts: {np.bincount(y)}")

            accuracies = decode_target(X_valid, y)

            np.save(
                output_dir / f"sub-{subject}_target-{target}_acc.npy",
                accuracies
            )

            print(f"Mean accuracy: {accuracies.mean():.3f}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--run",
        choices=["authors", "ours"],
        default="authors",
        help="authors = the paper's settings; ours = authors + 0.1 Hz high-pass + ICA",
)
    parser.add_argument(
        "--bin-ms", type=int, choices=[250, 50], default=250)

    args = parser.parse_args()
    main(args.run, args.bin_ms)
