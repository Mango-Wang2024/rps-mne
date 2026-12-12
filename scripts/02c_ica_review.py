"""Step 02c - Check ICLabel's ICA decisions by eye and overrule them where needed (`ours` only).

Usage: python scripts/02c_ica_review.py        (run after 02b_run_pipeline.py --run ours)

ICLabel decides automatically which ICA components are noise (eye, muscle, ...).
It can be wrong, so this script lets a person check it:

  1. For every component that will be removed, and every kept component whose most
     likely ICLabel class is not brain/other, it saves a property plot (map, activity
     over trials, spectrum), as in exercise 5: results/ours/ica_review/sub-XXXX/.
  2. You look at the plots. If you disagree, add a row to configs/ica_decisions.tsv
     (keep = ICLabel removed it but it is brain; remove = ICLabel kept it but it is noise).
  3. Run this script again: it writes your decisions into the pipeline's components
     table and re-runs only the "apply ICA" steps of the pipeline.

Your decisions live in configs/ica_decisions.tsv (tracked in git), so they are
re-applied every time this script runs, also after a fresh 02b run.
If the ICA itself is re-fitted with other settings, component numbers can change:
check the decisions file again.

Output: results/ours/ica_review/sub-XXXX/ic-NN_<removed|kept>.png
        results/ours/ica_review/sub-XXXX_components.tsv (ICLabel vs final decision, all components)
"""

import argparse
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import settings  # noqa: E402

RUN = "ours"
DECISIONS = settings.REPO_ROOT / "configs" / "ica_decisions.tsv"
MANUAL_TAG = "Manual review"
ICLABEL_OK = ("brain", "other")  # same as ica_icalabel_include in configs/ours.py
# Pipeline steps that use the components table (apply ICA, then amplitude rejection).
APPLY_STEPS = "preprocessing/_08a_apply_ica,preprocessing/_09_ptp_reject"


def read_decisions():
    import pandas as pd

    table = pd.read_csv(DECISIONS, sep="\t", comment="#", dtype=str).fillna("")
    table["subject"] = table["subject"].str.strip().str.zfill(4)
    table["component"] = table["component"].astype(int)
    table["decision"] = table["decision"].str.strip().str.lower()
    wrong = table[~table["decision"].isin(["keep", "remove"])]
    if len(wrong):
        sys.exit(f"{DECISIONS.name}: decision must be 'keep' or 'remove', got {wrong['decision'].tolist()}")
    return table


def review_subject(subject: str, decisions, plot: bool) -> bool:
    """Apply the manual decisions for one subject; return True if the components table changed."""
    import matplotlib.pyplot as plt
    import mne
    import pandas as pd
    from mne_icalabel import label_components

    folder = settings.pipeline_deriv(RUN) / f"sub-{subject}" / "eeg"
    ica_file = folder / f"sub-{subject}_proc-ica_ica.fif"
    if not ica_file.exists():
        sys.exit(f"No ICA found for sub-{subject}. Run first: python scripts/02b_run_pipeline.py --run ours")
    table_file = folder / f"sub-{subject}_proc-ica_components.tsv"
    # Untouched copy of the pipeline's (ICLabel) decisions, so manual changes can be undone.
    auto_file = folder / f"sub-{subject}_proc-ica_desc-iclabel_components.tsv"

    current = pd.read_csv(table_file, sep="\t", dtype={"status_description": str})
    if not current["status_description"].fillna("").str.startswith(MANUAL_TAG).any():
        current.to_csv(auto_file, sep="\t", index=False, na_rep="n/a")  # fresh from the pipeline
    auto = pd.read_csv(auto_file, sep="\t", dtype={"status_description": str})

    ica = mne.preprocessing.read_ica(ica_file, verbose="error")
    epochs = mne.read_epochs(folder / f"sub-{subject}_proc-icafit_epo.fif", verbose="error")
    iclabel = label_components(epochs, ica, method="iclabel")

    final = auto.copy()
    reasons = [""] * len(final)
    for _, row in decisions[decisions["subject"] == subject].iterrows():
        k = row["component"]
        if not 0 <= k < len(final):
            sys.exit(f"{DECISIONS.name}: sub-{subject} has no component {k}")
        final.loc[k, "status"] = "bad" if row["decision"] == "remove" else "good"
        final.loc[k, "status_description"] = f"{MANUAL_TAG}: {row['decision']} ({row['reason']})"
        reasons[k] = row["reason"]

    changed = not final["status"].equals(current["status"]) or not final["status_description"].fillna("").equals(
        current["status_description"].fillna("")
    )
    if changed:
        final.to_csv(table_file, sep="\t", index=False, na_rep="n/a")

    # Summary of all components: ICLabel's guess vs the final decision.
    summary = pd.DataFrame(
        {
            "component": final["component"],
            "iclabel_label": iclabel["labels"],
            "iclabel_prob": [round(float(p), 2) for p in iclabel["y_pred_proba"]],
            "iclabel_decision": auto["status"].map({"bad": "remove", "good": "keep"}),
            "final_decision": final["status"].map({"bad": "remove", "good": "keep"}),
            "reason": reasons,
        }
    )
    out = settings.RESULTS / RUN / "ica_review"
    out.mkdir(parents=True, exist_ok=True)
    summary.to_csv(out / f"sub-{subject}_components.tsv", sep="\t", index=False)

    overruled = summary["iclabel_decision"] != summary["final_decision"]
    doubtful = (summary["final_decision"] == "keep") & ~summary["iclabel_label"].isin(ICLABEL_OK)
    to_check = summary[(summary["final_decision"] == "remove") | overruled | doubtful]

    n_removed = int((summary["final_decision"] == "remove").sum())
    print(f"\nsub-{subject}: {n_removed} of {len(summary)} components removed, {int(overruled.sum())} overruled by you")
    print(to_check.to_string(index=False))

    if plot:
        plot_dir = out / f"sub-{subject}"
        plot_dir.mkdir(exist_ok=True)
        for old in plot_dir.glob("ic-*.png"):
            old.unlink()
        for _, row in to_check.iterrows():
            k = int(row["component"])
            fig = ica.plot_properties(epochs, picks=[k], psd_args={"fmax": 100}, show=False, verbose="error")[0]
            status = "removed" if row["final_decision"] == "remove" else "kept"
            note = " (overruled ICLabel)" if row["iclabel_decision"] != row["final_decision"] else ""
            fig.suptitle(
                f"sub-{subject}  IC {k}: ICLabel '{row['iclabel_label']}' p = {row['iclabel_prob']:.2f}  ->  {status}{note}",
                fontsize=10,
                y=1.04,
                color="tab:red" if status == "removed" else "black",
            )
            fig.savefig(plot_dir / f"ic-{k:02d}_{status}.png", dpi=100, bbox_inches="tight")
            plt.close(fig)
        print(f"Plots: {plot_dir}")
    return changed


def main(plot: bool) -> None:
    import matplotlib

    matplotlib.use("Agg")
    decisions = read_decisions()
    changed = [review_subject(subject, decisions, plot) for subject in settings.SUBJECTS]
    if any(changed):
        config = settings.REPO_ROOT / "configs" / f"{RUN}.py"
        cmd = [settings.pipeline_command(), "--config", str(config), "--steps", APPLY_STEPS]
        print("\nDecisions changed, re-applying ICA:\n>", " ".join(cmd))
        subprocess.run(cmd, check=True, cwd=settings.REPO_ROOT)
        settings.save_reports(RUN)
    else:
        print("\nNo changes to apply.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--no-plots", action="store_true", help="only apply decisions, skip the plots")
    main(plot=not parser.parse_args().no_plots)
