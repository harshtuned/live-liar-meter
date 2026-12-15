Out-of-fold scores, 5 folds grouped by recording, 191 games, 66 recordings. Within-game AUROC averages 163 games that have a wolf and a non-wolf. 95% CIs: 2000 bootstrap resamples of recordings.

| Method | Within-game AUROC [95% CI] | Brier [95% CI] | AUROC 25% | AUROC 50% | AUROC 75% | AUROC, no wolf card moved | Minion vs village AUROC |
|---|---|---|---|---|---|---|---|
| Random | 0.487 [0.437, 0.539] | n/a | 0.487 | 0.487 | 0.487 | 0.502 [0.443, 0.565] | 0.462 [0.379, 0.588] |
| Prior only | 0.500 [0.500, 0.500] | 0.191 [0.179, 0.204] | 0.500 | 0.500 | 0.500 | 0.500 [0.500, 0.500] | 0.500 [0.500, 0.500] |
| Talk amount | 0.570 [0.524, 0.615] | 0.190 [0.178, 0.203] | 0.531 | 0.554 | 0.571 | 0.536 [0.469, 0.607] | 0.681 [0.563, 0.781] |
| Human votes | 0.591 [0.531, 0.645] | n/a | n/a | n/a | n/a | 0.669 [0.580, 0.746] | 0.486 [0.385, 0.601] |
| TF-IDF + LR | 0.555 [0.499, 0.611] | 0.191 [0.179, 0.203] | 0.541 | 0.554 | 0.548 | 0.525 [0.469, 0.577] | 0.573 [0.443, 0.737] |
| TF-IDF + LR, mean per line (diagnostic) | 0.572 [0.516, 0.633] | n/a | 0.548 | 0.551 | 0.551 | 0.552 [0.489, 0.614] | 0.561 [0.426, 0.746] |

Paired differences in within-game AUROC (same bootstrap draws), 95% CI:

| Method | minus Talk amount | minus Random | minus Human votes (no card moved) |
|---|---|---|---|
| TF-IDF + LR | -0.015 [-0.080, +0.055] | +0.069 [+0.005, +0.129] | -0.144 [-0.241, -0.044] |
| TF-IDF + LR, mean per line (diagnostic) | +0.002 [-0.063, +0.077] | +0.086 [+0.021, +0.149] | -0.118 [-0.212, -0.021] |
