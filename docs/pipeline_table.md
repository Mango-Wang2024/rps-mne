# Revised pipeline (for M3): authors vs. ours

Run A = authors' settings (reproduction). Run B = our changes (**bold** = changed from M2).

| # | Step | Authors (Run A) | Ours (Run B) | Why |
|---|---|---|---|---|
| 1 | Data | pair 01 only, 2 players | same | Only pair 01 is public |
| 2 | Bad channels | visual inspection, interpolated | **LOF, threshold = 1.5**, interpolated | Prof: state the threshold |
| 3 | Reference | average | same | |
| 4 | High-pass | none | 0.1 Hz | Slow drift |
| 5 | Line noise | none | **50 Hz notch** | Prof: deflection is likely 50 Hz noise |
| 6 | Downsampling | 256 Hz | same | |
| 7 | Artefacts | none | **ICA + ICLabel, drop non-brain with p > 0.8** | Prof: how are components labelled? No EOG channels |
| 8 | Epochs | Decision/Response/Feedback, per-phase −200–0 ms baseline | same | |
| 9 | Trials | no-response trials and **first trial of each block** removed | same | Found in authors' code |
| 10 | Time bins | 250 ms | 250 ms, **50 ms as variant** | Prof: "try it" |
| 11 | Pseudo-trials | 20 per fold and class, 4 trials each | same | |
| 12 | Classifier | LDA, λ = 0.01 | same | |
| 13 | Cross-validation | 10-fold (random trials) | 10-fold, **leave-one-block-out as variant** | Button mapping changes per block |
| 14 | Statistics | group Bayes t-test | **permutation test per player** | n = 2, no group test possible |
