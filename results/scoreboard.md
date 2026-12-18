Out-of-fold scores, 5 folds grouped by recording, 191 games, 66 recordings. Within-game AUROC averages the 163 games that have a wolf and a non-wolf (93 of them with no werewolf card moved). 95% CIs: 2000 bootstrap resamples of recordings. A method is only said to beat chance if its CI is above 0.50.

| Method | Within-game AUROC [95% CI] | CI above 0.50? | Brier [95% CI] | AUROC 25% | AUROC 50% | AUROC 75% | AUROC, no wolf card moved | Minion vs village AUROC |
|---|---|---|---|---|---|---|---|---|
| Random (mean of 1000 seeds) | 0.499 [0.497, 0.501] | no | n/a | 0.499 | 0.499 | 0.499 | 0.499 [0.497, 0.502] | 0.497 [0.494, 0.502] |
| Prior only | 0.500 [0.500, 0.500] | no | 0.191 [0.179, 0.204] | 0.500 | 0.500 | 0.500 | 0.500 [0.500, 0.500] | 0.500 [0.500, 0.500] |
| Talk amount | 0.566 [0.518, 0.611] | yes | 0.190 [0.178, 0.203] | 0.533 | 0.556 | 0.571 | 0.536 [0.464, 0.609] | 0.681 [0.563, 0.781] |
| Human votes | 0.591 [0.531, 0.645] | yes | n/a | n/a | n/a | n/a | 0.669 [0.580, 0.746] | 0.486 [0.385, 0.601] |
| TF-IDF + LR | 0.566 [0.511, 0.622] | yes | 0.190 [0.179, 0.203] | 0.546 | 0.557 | 0.557 | 0.536 [0.478, 0.589] | 0.558 [0.437, 0.725] |
| TF-IDF + LR, mean per line (diagnostic) | 0.577 [0.522, 0.636] | yes | n/a | 0.550 | 0.560 | 0.562 | 0.565 [0.506, 0.623] | 0.546 [0.415, 0.726] |
| A: averaged text + talk | 0.583 [0.540, 0.626] | yes | 0.190 [0.178, 0.202] | 0.548 | 0.554 | 0.580 | 0.547 [0.477, 0.624] | 0.692 [0.548, 0.817] |
| B: A + persuasion tags | 0.568 [0.520, 0.612] | yes | 0.190 [0.178, 0.203] | 0.527 | 0.549 | 0.565 | 0.535 [0.468, 0.607] | 0.659 [0.550, 0.758] |
| C: A + previous 2 lines | 0.590 [0.541, 0.638] | yes | 0.189 [0.178, 0.202] | 0.536 | 0.568 | 0.583 | 0.549 [0.475, 0.627] | 0.680 [0.543, 0.814] |
| D: A + accusations | 0.577 [0.534, 0.620] | yes | 0.189 [0.178, 0.202] | 0.532 | 0.553 | 0.574 | 0.547 [0.481, 0.620] | 0.704 [0.564, 0.824] |
| E: everything | 0.573 [0.532, 0.612] | yes | 0.190 [0.178, 0.202] | 0.540 | 0.555 | 0.575 | 0.529 [0.469, 0.587] | 0.669 [0.558, 0.771] |

Random: each game's AUROC is averaged over 1000 seeds. A single random draw lands between 0.448 and 0.550 (2.5th-97.5th percentile over the 1000 seeds).

Paired differences in within-game AUROC (same bootstrap draws), 95% CI:

| Method | minus Talk amount [95% CI] | minus Human votes, no card moved [95% CI] |
|---|---|---|
| TF-IDF + LR | -0.000 [-0.063, +0.070] | -0.134 [-0.233, -0.029] |
| TF-IDF + LR, mean per line (diagnostic) | +0.011 [-0.055, +0.085] | -0.105 [-0.204, -0.002] |
| A: averaged text + talk | +0.017 [-0.001, +0.034] | -0.122 [-0.234, -0.005] |
| B: A + persuasion tags | +0.002 [-0.012, +0.016] | -0.135 [-0.241, -0.021] |
| C: A + previous 2 lines | +0.024 [+0.001, +0.046] | -0.121 [-0.236, +0.002] |
| D: A + accusations | +0.012 [-0.007, +0.033] | -0.123 [-0.234, -0.004] |
| E: everything | +0.007 [-0.013, +0.029] | -0.141 [-0.239, -0.038] |

How much each score follows talk amount (Spearman, per game, averaged):

| Method | Rank correlation of end score with own line count, within game [95% CI] | games |
|---|---|---|
| Talk amount | -0.943 [-0.961, -0.922] | 191 |
| Human votes | -0.014 [-0.082, +0.053] | 178 |
| TF-IDF + LR | -0.127 [-0.209, -0.039] | 191 |
| TF-IDF + LR, mean per line (diagnostic) | -0.088 [-0.166, -0.012] | 191 |
| A: averaged text + talk | -0.913 [-0.934, -0.892] | 191 |
| B: A + persuasion tags | -0.937 [-0.956, -0.918] | 191 |
| C: A + previous 2 lines | -0.885 [-0.912, -0.858] | 191 |
| D: A + accusations | -0.892 [-0.913, -0.870] | 191 |
| E: everything | -0.897 [-0.920, -0.872] | 191 |

Phase 4 experiments (pre-registered). Paired differences use the same bootstrap draws.

| Experiment | Uses human tags? | Within-game AUROC [95% CI] | CI above 0.50? | minus Talk amount [95% CI] | minus A [95% CI] |
|---|---|---|---|---|---|
| Talk amount | no | 0.566 [0.518, 0.611] | yes | - | - |
| TF-IDF + LR | no | 0.566 [0.511, 0.622] | yes | -0.000 [-0.063, +0.070] | - |
| A: averaged text + talk | no | 0.583 [0.540, 0.626] | yes | +0.017 [-0.001, +0.034] | - |
| B: A + persuasion tags | yes | 0.568 [0.520, 0.612] | yes | +0.002 [-0.012, +0.016] | -0.015 [-0.036, +0.005] |
| C: A + previous 2 lines | no | 0.590 [0.541, 0.638] | yes | +0.024 [+0.001, +0.046] | +0.007 [-0.009, +0.024] |
| D: A + accusations | no | 0.577 [0.534, 0.620] | yes | +0.012 [-0.007, +0.033] | -0.005 [-0.026, +0.014] |
| E: everything | yes | 0.573 [0.532, 0.612] | yes | +0.007 [-0.013, +0.029] | -0.009 [-0.031, +0.010] |

| Experiment | AUROC 25% | AUROC 50% | AUROC 75% | AUROC, no wolf card moved [95% CI] | minus Human votes, no card moved [95% CI] | Brier [95% CI] | Rank corr. with line count |
|---|---|---|---|---|---|---|---|
| Talk amount | 0.533 | 0.556 | 0.571 | 0.536 [0.464, 0.609] | -0.134 [-0.244, -0.016] | 0.190 [0.178, 0.203] | -0.943 [-0.961, -0.922] |
| TF-IDF + LR | 0.546 | 0.557 | 0.557 | 0.536 [0.478, 0.589] | -0.134 [-0.233, -0.029] | 0.190 [0.179, 0.203] | -0.127 [-0.209, -0.039] |
| A: averaged text + talk | 0.548 | 0.554 | 0.580 | 0.547 [0.477, 0.624] | -0.122 [-0.234, -0.005] | 0.190 [0.178, 0.202] | -0.913 [-0.934, -0.892] |
| B: A + persuasion tags | 0.527 | 0.549 | 0.565 | 0.535 [0.468, 0.607] | -0.135 [-0.241, -0.021] | 0.190 [0.178, 0.203] | -0.937 [-0.956, -0.918] |
| C: A + previous 2 lines | 0.536 | 0.568 | 0.583 | 0.549 [0.475, 0.627] | -0.121 [-0.236, +0.002] | 0.189 [0.178, 0.202] | -0.885 [-0.912, -0.858] |
| D: A + accusations | 0.532 | 0.553 | 0.574 | 0.547 [0.481, 0.620] | -0.123 [-0.234, -0.004] | 0.189 [0.178, 0.202] | -0.892 [-0.913, -0.870] |
| E: everything | 0.540 | 0.555 | 0.575 | 0.529 [0.469, 0.587] | -0.141 [-0.239, -0.038] | 0.190 [0.178, 0.202] | -0.897 [-0.920, -0.872] |
