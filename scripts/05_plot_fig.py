"""Step 05 - Plot time-resolved decoding accuracy.

Input: Decoding accuracy arrays from 04_decoding.py.
Output: Four-panel figures for each pipeline and bin width.

Each panel represents one decoding target and shows
the accuracy of both players across the three phases:
Decision, Response and Feedback.

The dashed horizontal line indicates chance level (33.33%).
Vertical dotted lines indicate phase boundaries.

All figures use the same axis limits for comparison.
No statistical significance testing is performed.
The authors-style pipeline represents our Python
reproduction, not the original MATLAB results.
"""
import argparse
import sys
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import settings  # noqa: E402,F401


def main(run: str, bin_ms: int = 250) -> None:
    input_dir = settings.RESULTS / run / "decoding" / f"bin-{bin_ms}ms"

    output_dir = settings.RESULTS / run / "figures"
    output_dir.mkdir(parents=True, exist_ok=True)

    fig, axes = plt.subplots(
        2, 2, figsize=(12, 8), sharex=True, sharey=True
    )

    titles = {
        "self": "Own current decision",
        "other": "Opponent's current decision",
        "self_prev": "Own previous decision",
        "other_prev": "Opponent's previous decision"
    }

    for ax, target in zip(axes.flat, settings.DECODING_TARGETS):

        for subject in settings.SUBJECTS:
            path = input_dir / f"sub-{subject}_target-{target}_acc.npy"
            accuracy = np.load(path)

            times = np.arange(1, len(accuracy) + 1) * bin_ms / 1000

            ax.plot(times, accuracy * 100, label=f"Player {subject[-1]}")

        ax.axhline(100 / 3, color="gray", linestyle="--")
        ax.axvline(2, color="gray", linestyle=":")
        ax.axvline(4, color="gray", linestyle=":")

        ax.set_title(titles[target])
        ax.set_xlabel("Time (s)")
        ax.set_ylabel("Accuracy (%)")
        ax.set_xlim(0, 5)
        ax.set_ylim(15, 60)
        ax.legend()
        ax.text(1, 58, "Decision", ha="center", fontsize=9)
        ax.text(3, 58, "Response", ha="center", fontsize=9)
        ax.text(4.5, 58, "Feedback", ha="center", fontsize=9)

    pipeline_name = "Authors-style" if run == "authors" else "Our"
    fig.suptitle(f"{pipeline_name} pipeline - {bin_ms} ms bins")    
    fig.tight_layout()

    path = output_dir / f"figure2_bin-{bin_ms}ms.png"
    fig.savefig(path, dpi=300)

    print(f"Figure saved to {path}")
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--run",
        choices=["authors", "ours"],
        default="authors",
        help="authors = the paper's settings; ours = authors + 0.1 Hz high-pass + ICA",
    )
    parser.add_argument(
        "--bin-ms", type=int, choices=[250, 50], default=250
    )

    args = parser.parse_args()
    main(args.run, args.bin_ms)