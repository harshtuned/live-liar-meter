Out-of-fold scores, 5 folds grouped by recording, 191 games, 66 recordings. Within-game AUROC averages the 163 games that have a wolf and a non-wolf (93 of them with no werewolf card moved). 95% CIs: 2000 bootstrap resamples of recordings. A method is only said to beat chance if its CI is above 0.50.

| Method | Within-game AUROC [95% CI] | CI above 0.50? | Brier [95% CI] | AUROC 25% | AUROC 50% | AUROC 75% | AUROC, no wolf card moved | Minion vs village AUROC |
|---|---|---|---|---|---|---|---|---|
| Random (mean of 1000 seeds) | 0.499 [0.497, 0.501] | no | n/a | 0.499 | 0.499 | 0.499 | 0.499 [0.497, 0.502] | 0.497 [0.494, 0.502] |
| Prior only | 0.500 [0.500, 0.500] | no | 0.191 [0.179, 0.204] | 0.500 | 0.500 | 0.500 | 0.500 [0.500, 0.500] | 0.500 [0.500, 0.500] |
| Talk amount | 0.570 [0.524, 0.615] | yes | 0.190 [0.178, 0.203] | 0.531 | 0.554 | 0.571 | 0.536 [0.469, 0.607] | 0.681 [0.563, 0.781] |
| Human votes | 0.591 [0.531, 0.645] | yes | n/a | n/a | n/a | n/a | 0.669 [0.580, 0.746] | 0.486 [0.385, 0.601] |
| TF-IDF + LR | 0.555 [0.499, 0.611] | no | 0.191 [0.179, 0.203] | 0.541 | 0.554 | 0.548 | 0.525 [0.469, 0.577] | 0.573 [0.443, 0.737] |
| TF-IDF + LR, mean per line (diagnostic) | 0.572 [0.516, 0.633] | yes | n/a | 0.548 | 0.551 | 0.551 | 0.552 [0.489, 0.614] | 0.561 [0.426, 0.746] |

Random: each game's AUROC is averaged over 1000 seeds. A single random draw lands between 0.448 and 0.550 (2.5th-97.5th percentile over the 1000 seeds).

Paired differences in within-game AUROC (same bootstrap draws), 95% CI:

| Method | minus Talk amount [95% CI] | minus Human votes, no card moved [95% CI] |
|---|---|---|
| TF-IDF + LR | -0.015 [-0.080, +0.055] | -0.144 [-0.241, -0.044] |
| TF-IDF + LR, mean per line (diagnostic) | +0.002 [-0.063, +0.077] | -0.118 [-0.212, -0.021] |

How much each score follows talk amount (Spearman, per game, averaged):

| Method | Rank correlation of end score with own line count, within game [95% CI] | games |
|---|---|---|
| Talk amount | -0.951 [-0.969, -0.931] | 191 |
| Human votes | -0.019 [-0.084, +0.048] | 178 |
| TF-IDF + LR | -0.099 [-0.188, -0.002] | 191 |
| TF-IDF + LR, mean per line (diagnostic) | -0.069 [-0.157, +0.014] | 191 |
