"""Fixed study facts, taken from the paper and the authors' step2a_decoding.m."""

PAIR = "01"
# BIDS subject label -> (player number, channel prefix in the hyperscanning BDF).
# NOTE: RPS.py maps Player 1 to the "2-" prefix. Verify against the authors' .mat
# files before trusting it (see qc/qc_compare_with_authors_decoding.py).
SUBJECTS = {
    "0101": {"player": 1, "prefix": "2-"},
    "0102": {"player": 2, "prefix": "1-"},
}

N_TRIALS = 480
N_BLOCKS = 12
TRIALS_PER_BLOCK = 40
# Authors drop the first trial of each block (no valid "previous" trial): 468 remain.
DROP_FIRST_TRIAL_OF_BLOCK = True

SFREQ_TARGET = 256.0
LINE_FREQ = 50.0

# Phase windows relative to Decision-screen onset (s), exactly as in step2a_decoding.m.
# Each phase is re-zeroed to its own screen onset and baselined on -0.2..0.
PHASES = {
    "decision": {"crop": (-0.2, 2.0), "onset": 0.0},
    "response": {"crop": (1.8, 4.0), "onset": 2.0},
    "feedback": {"crop": (3.8, 5.0), "onset": 4.0},
}
BASELINE = (-0.2, 0.0)
BIN_WIDTH_S = 0.25  # Run B variant: 0.05

# Response codes in events.tsv (from events.json): 0 = no response.
RESPONSES = {1: "rock", 2: "paper", 3: "scissors"}
# Outcome codes: 1 = draw, 2 = player 1 wins, 3 = player 2 wins.
DECODING_TARGETS = ("self", "other", "self_prev", "other_prev")

# Decoding settings (CoSMoMVPA in the original).
N_FOLDS = 10
PSEUDO_TRIAL_SIZE = 4
PSEUDO_TRIALS_PER_FOLD_CLASS = 20
LDA_REGULARISATION = 0.01
