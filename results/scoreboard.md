Out-of-fold scores, 5 folds grouped by recording, 191 games, 66 recordings. Within-game AUROC averages the 163 games that have a wolf and a non-wolf (93 of them with no werewolf card moved). 95% CIs: 2000 bootstrap resamples of recordings. A method is only said to beat chance if its CI is above 0.50.

| Method | Within-game AUROC [95% CI] | CI above 0.50? | Brier [95% CI] | AUROC 25% | AUROC 50% | AUROC 75% | AUROC, no wolf card moved | Minion vs village AUROC |
|---|---|---|---|---|---|---|---|---|
| Random (mean of 1000 seeds) | 0.499 [0.497, 0.501] | no | n/a | 0.499 | 0.499 | 0.499 | 0.499 [0.497, 0.502] | 0.497 [0.494, 0.502] |
| Prior only | 0.500 [0.500, 0.500] | no | 0.191 [0.179, 0.204] | 0.500 | 0.500 | 0.500 | 0.500 [0.500, 0.500] | 0.500 [0.500, 0.500] |
| Talk amount | 0.570 [0.524, 0.615] | yes | 0.190 [0.178, 0.203] | 0.531 | 0.554 | 0.571 | 0.536 [0.469, 0.607] | 0.681 [0.563, 0.781] |
| Human votes | 0.591 [0.531, 0.645] | yes | n/a | n/a | n/a | n/a | 0.669 [0.580, 0.746] | 0.486 [0.385, 0.601] |
| TF-IDF + LR | 0.555 [0.499, 0.611] | no | 0.191 [0.179, 0.203] | 0.541 | 0.554 | 0.548 | 0.525 [0.469, 0.577] | 0.573 [0.443, 0.737] |
| TF-IDF + LR, mean per line (diagnostic) | 0.572 [0.516, 0.633] | yes | n/a | 0.548 | 0.551 | 0.551 | 0.552 [0.489, 0.614] | 0.561 [0.426, 0.746] |
| A: averaged text + talk | 0.579 [0.536, 0.622] | yes | 0.189 [0.178, 0.202] | 0.543 | 0.553 | 0.580 | 0.541 [0.474, 0.617] | 0.692 [0.548, 0.817] |
| B: A + persuasion tags | 0.564 [0.518, 0.607] | yes | 0.190 [0.178, 0.203] | 0.525 | 0.549 | 0.571 | 0.528 [0.462, 0.596] | 0.659 [0.550, 0.758] |
| C: A + previous 2 lines | 0.591 [0.542, 0.640] | yes | 0.189 [0.178, 0.202] | 0.528 | 0.566 | 0.586 | 0.550 [0.478, 0.628] | 0.692 [0.548, 0.817] |
| D: A + accusations | 0.582 [0.542, 0.621] | yes | 0.189 [0.178, 0.202] | 0.529 | 0.556 | 0.578 | 0.547 [0.482, 0.618] | 0.704 [0.564, 0.824] |
| E: everything | 0.579 [0.535, 0.618] | yes | 0.190 [0.179, 0.203] | 0.535 | 0.557 | 0.576 | 0.541 [0.476, 0.609] | 0.669 [0.558, 0.771] |

Random: each game's AUROC is averaged over 1000 seeds. A single random draw lands between 0.448 and 0.550 (2.5th-97.5th percentile over the 1000 seeds).

Paired differences in within-game AUROC (same bootstrap draws), 95% CI:

| Method | minus Talk amount [95% CI] | minus Human votes, no card moved [95% CI] |
|---|---|---|
| TF-IDF + LR | -0.015 [-0.080, +0.055] | -0.144 [-0.241, -0.044] |
| TF-IDF + LR, mean per line (diagnostic) | +0.002 [-0.063, +0.077] | -0.118 [-0.212, -0.021] |
| A: averaged text + talk | +0.009 [-0.007, +0.027] | -0.128 [-0.235, -0.011] |
| B: A + persuasion tags | -0.006 [-0.021, +0.007] | -0.141 [-0.247, -0.027] |
| C: A + previous 2 lines | +0.021 [+0.001, +0.042] | -0.119 [-0.233, +0.006] |
| D: A + accusations | +0.011 [-0.006, +0.031] | -0.123 [-0.231, -0.007] |
| E: everything | +0.009 [-0.009, +0.028] | -0.128 [-0.230, -0.019] |

How much each score follows talk amount (Spearman, per game, averaged):

| Method | Rank correlation of end score with own line count, within game [95% CI] | games |
|---|---|---|
| Talk amount | -0.951 [-0.969, -0.931] | 191 |
| Human votes | -0.019 [-0.084, +0.048] | 178 |
| TF-IDF + LR | -0.099 [-0.188, -0.002] | 191 |
| TF-IDF + LR, mean per line (diagnostic) | -0.069 [-0.157, +0.014] | 191 |
| A: averaged text + talk | -0.917 [-0.937, -0.896] | 191 |
| B: A + persuasion tags | -0.943 [-0.961, -0.923] | 191 |
| C: A + previous 2 lines | -0.891 [-0.917, -0.864] | 191 |
| D: A + accusations | -0.889 [-0.911, -0.866] | 191 |
| E: everything | -0.907 [-0.927, -0.885] | 191 |

Phase 4 experiments (pre-registered). Paired differences use the same bootstrap draws.

| Experiment | Uses human tags? | Within-game AUROC [95% CI] | CI above 0.50? | minus Talk amount [95% CI] | minus A [95% CI] |
|---|---|---|---|---|---|
| Talk amount | no | 0.570 [0.524, 0.615] | yes | - | - |
| TF-IDF + LR | no | 0.555 [0.499, 0.611] | no | -0.015 [-0.080, +0.055] | - |
| A: averaged text + talk | no | 0.579 [0.536, 0.622] | yes | +0.009 [-0.007, +0.027] | - |
| B: A + persuasion tags | yes | 0.564 [0.518, 0.607] | yes | -0.006 [-0.021, +0.007] | -0.015 [-0.037, +0.005] |
| C: A + previous 2 lines | no | 0.591 [0.542, 0.640] | yes | +0.021 [+0.001, +0.042] | +0.012 [-0.003, +0.027] |
| D: A + accusations | no | 0.582 [0.542, 0.621] | yes | +0.011 [-0.006, +0.031] | +0.002 [-0.011, +0.015] |
| E: everything | yes | 0.579 [0.535, 0.618] | yes | +0.009 [-0.009, +0.028] | -0.000 [-0.021, +0.019] |

| Experiment | AUROC 25% | AUROC 50% | AUROC 75% | AUROC, no wolf card moved [95% CI] | minus Human votes, no card moved [95% CI] | Brier [95% CI] | Rank corr. with line count |
|---|---|---|---|---|---|---|---|
| Talk amount | 0.531 | 0.554 | 0.571 | 0.536 [0.469, 0.607] | -0.133 [-0.241, -0.014] | 0.190 [0.178, 0.203] | -0.951 [-0.969, -0.931] |
| TF-IDF + LR | 0.541 | 0.554 | 0.548 | 0.525 [0.469, 0.577] | -0.144 [-0.241, -0.044] | 0.191 [0.179, 0.203] | -0.099 [-0.188, -0.002] |
| A: averaged text + talk | 0.543 | 0.553 | 0.580 | 0.541 [0.474, 0.617] | -0.128 [-0.235, -0.011] | 0.189 [0.178, 0.202] | -0.917 [-0.937, -0.896] |
| B: A + persuasion tags | 0.525 | 0.549 | 0.571 | 0.528 [0.462, 0.596] | -0.141 [-0.247, -0.027] | 0.190 [0.178, 0.203] | -0.943 [-0.961, -0.923] |
| C: A + previous 2 lines | 0.528 | 0.566 | 0.586 | 0.550 [0.478, 0.628] | -0.119 [-0.233, +0.006] | 0.189 [0.178, 0.202] | -0.891 [-0.917, -0.864] |
| D: A + accusations | 0.529 | 0.556 | 0.578 | 0.547 [0.482, 0.618] | -0.123 [-0.231, -0.007] | 0.189 [0.178, 0.202] | -0.889 [-0.911, -0.866] |
| E: everything | 0.535 | 0.557 | 0.576 | 0.541 [0.476, 0.609] | -0.128 [-0.230, -0.019] | 0.190 [0.179, 0.203] | -0.907 [-0.927, -0.885] |
