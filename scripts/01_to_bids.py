"""Step 01 - Split the hyperscanning BDF into one BIDS subject per player.

Input : settings.RAW_BDF (143 channels: '1-*' and '2-*' EEG + aux), settings.RAW_EVENTS
Output: data/bids/sub-0101 (pair 01 player 1), data/bids/sub-0102 (player 2)
Note  : --run is ignored here; both runs share the same BIDS data.

For each player: pick its 64 EEG channels, rename them to the standard BioSemi-64
names (Fp1, AF7, ...), mark every Decision-screen onset as a 'trial' event, and
write the data as BIDS (BrainVision format). The behaviour columns of the original
events.tsv (both players' responses, RTs, outcome) are added to the BIDS events.tsv.

The Player 1 <-> '2-' prefix mapping still needs to be confirmed (see settings.py).
"""

import argparse
import re
import sys
from pathlib import Path

import mne
import pandas as pd
from mne_bids import BIDSPath, write_raw_bids

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import settings  # noqa: E402

TASK = "RPS"


def player_channels(ch_names: list[str], prefix: str) -> list[str]:
    """The 64 EEG channels of one player, in BioSemi order A1..A32, B1..B32."""
    pattern = re.compile(rf"^{re.escape(prefix)}([AB])(\d+)$")
    found = [(m.group(1), int(m.group(2)), name) for name in ch_names if (m := pattern.match(name))]
    found.sort()
    if len(found) != 64:
        raise ValueError(f"Expected 64 channels with prefix {prefix!r}, found {len(found)}")
    return [name for _, _, name in found]


def convert_player(subject: str, prefix: str, rounds: pd.DataFrame) -> None:
    raw = mne.io.read_raw_bdf(settings.RAW_BDF, preload=False, verbose="error")
    picks = player_channels(raw.ch_names, prefix)
    raw.pick(picks).load_data(verbose="error")

    montage = mne.channels.make_standard_montage("biosemi64")
    raw.rename_channels(dict(zip(picks, montage.ch_names)))
    raw.set_channel_types({ch: "eeg" for ch in raw.ch_names})
    raw.set_montage(montage)
    raw.info["line_freq"] = settings.LINE_FREQ

    raw.set_annotations(
        mne.Annotations(
            onset=rounds["onset"].to_numpy(),
            duration=rounds["duration"].to_numpy(),
            description=["trial"] * len(rounds),
            orig_time=raw.annotations.orig_time,
        )
    )

    bids_path = BIDSPath(subject=subject, task=TASK, datatype="eeg", root=settings.BIDS_ROOT)
    write_raw_bids(
        raw,
        bids_path,
        format="BrainVision",
        allow_preload=True,
        overwrite=True,
        verbose="error",
    )

    # Add the behaviour columns to the BIDS events.tsv (same 480 rounds, same order).
    events_tsv = bids_path.copy().update(suffix="events", extension=".tsv").fpath
    events = pd.read_csv(events_tsv, sep="\t")
    if len(events) != len(rounds):
        raise ValueError(f"{events_tsv.name}: {len(events)} events, expected {len(rounds)}")
    behaviour = rounds.drop(columns=["onset", "duration", "onset_sample"]).reset_index(drop=True)
    pd.concat([events, behaviour], axis=1).to_csv(events_tsv, sep="\t", index=False, na_rep="n/a")
    print(f"sub-{subject}: {len(raw.ch_names)} channels, {len(events)} trials -> {events_tsv.parent}")


def main(run: str) -> None:
    rounds = pd.read_csv(settings.RAW_EVENTS, sep="\t").sort_values("onset")
    for subject, info in settings.SUBJECTS.items():
        convert_player(subject, info["prefix"], rounds)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--run", choices=["authors", "ours"], default="authors")
    main(parser.parse_args().run)
