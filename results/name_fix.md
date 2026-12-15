# Name-masking bug fix: old vs new scores

A bug fix, not a new experiment (DECISIONS.md, 2026-12-16).

## The bug

The loader's name lists missed five forms of player names, found while building the Phase 5 demo:
- Meg (Meghan)
- Cait (Caitlynn)
- Mithell and mithell (Mitchell)
- Michelle (Mitchell)
- Lauren (Laura)

They reached the model's text 9 times, in 7 of 191 games (23,625 lines). The fix adds them to `TEXT_NAME_ALIASES` and `seat_name_forms` in `src/loader.py`, beside the nicknames already there. Nothing else changed: methods, folds, seeds, tuning grids and the pre-registered experiments are all the same.

## How it was run

1. `python src/evaluate.py` on the old `games.json` first. It reproduced `scores.json` and `scoreboard.md` byte for byte (379 s), so the differences below are the fix's effect and not run-to-run noise.
2. `python src/loader.py` with the fix. Against the old file:
   - 9 lines now mask a name as PLAYER
   - 5 lines gain a mention they had missed
   - no other field of any game changed
   - no unmasked form is left
3. `python src/evaluate.py` again (353 s).

## Old vs new

Within-game AUROC over 163 games, out of fold, at 100% of the game. 95% CIs come from 2000 bootstrap resamples of recordings. "Minus talk" is the paired difference against talk amount.

| Method | Old AUROC [95% CI] | New AUROC [95% CI] | Change | Old minus talk [95% CI] | New minus talk [95% CI] |
|---|---|---|---|---|---|
| Random (mean of 1000 seeds) | 0.499 [0.497, 0.501] | 0.499 [0.497, 0.501] | +0.0000 | - | - |
| Human votes | 0.591 [0.531, 0.645] | 0.591 [0.531, 0.645] | +0.0000 | - | - |
| Talk amount | 0.570 [0.524, 0.615] | 0.570 [0.524, 0.615] | +0.0000 | - | - |
| TF-IDF + LR (text model) | 0.555 [0.499, 0.611] | 0.555 [0.497, 0.612] | -0.0005 | -0.015 [-0.080, +0.055] | -0.015 [-0.082, +0.055] |
| A: averaged text + talk | 0.579 [0.536, 0.622] | 0.579 [0.536, 0.622] | +0.0000 | +0.009 [-0.007, +0.027] | +0.009 [-0.007, +0.027] |
| B: A + persuasion tags | 0.564 [0.518, 0.607] | 0.564 [0.518, 0.607] | +0.0000 | -0.006 [-0.021, +0.007] | -0.006 [-0.021, +0.007] |
| C: A + previous 2 lines | 0.591 [0.542, 0.640] | 0.589 [0.539, 0.636] | -0.0025 | +0.021 [+0.001, +0.042] | +0.019 [-0.002, +0.040] |
| D: A + accusations | 0.582 [0.542, 0.621] | 0.582 [0.542, 0.621] | +0.0000 | +0.011 [-0.006, +0.031] | +0.011 [-0.006, +0.031] |
| E: everything | 0.579 [0.535, 0.618] | 0.568 [0.528, 0.607] | -0.0105 | +0.009 [-0.009, +0.028] | -0.002 [-0.020, +0.019] |

Other columns that moved, from `results/scoreboard.md`:

| Method | Measure | Old | New |
|---|---|---|---|
| TF-IDF + LR | AUROC at 50% of the game | 0.554 | 0.557 |
| TF-IDF + LR | rank correlation with line count | -0.099 [-0.188, -0.002] | -0.098 [-0.188, -0.000] |
| C | no wolf card moved | 0.550 [0.478, 0.628] | 0.546 [0.473, 0.624] |
| C | minus human votes, no card moved | -0.119 [-0.233, +0.006] | -0.124 [-0.238, +0.002] |
| E | no wolf card moved | 0.541 [0.476, 0.609] | 0.534 [0.472, 0.597] |
| E | minus human votes, no card moved | -0.128 [-0.230, -0.019] | -0.136 [-0.236, -0.030] |
| E | minus A | -0.000 [-0.021, +0.019] | -0.011 [-0.031, +0.008] |
| TF-IDF + LR, mean per line (diagnostic) | AUROC | 0.572 [0.516, 0.633] | 0.570 [0.513, 0.632] |
| TF-IDF + LR, mean per line (diagnostic) | minus talk | +0.002 [-0.063, +0.077] | -0.000 [-0.067, +0.076] |

At 25%, 50% and 75% of the game, A to D moved by at most 0.004 and E by up to 0.007 (0.557 to 0.550 at 50%). The full tables are in `results/scoreboard.md`.

## What it means

- **The demo page does not change.** Talk 0.570, Words 0.555 and Humans 0.591 are the same. `src/export_app.py` checks this against `scores.json`, and `app/data.js` was rebuilt from the fixed data.
- **C's gain over talk amount no longer clears 0.** Before, the lower end of its interval was +0.001; now it is -0.002. It was already treated as noise (DECISIONS.md), and this supports that.
- **E drops by 0.011 because of one tuning flip.** In fold 0, E's accusation classifier chose C=0.03 before the fix and C=0.01 after. Its combiner weight on accused evidence fell from +0.076 to +0.014. Every other fold made the same choices, and C made the same choices in all five folds; only their weights moved, in the third decimal. So E's score hangs on a near-tie in its inner tuning, and its edge over talk amount was not real either way.
- **The Phase 2-4 reports keep the numbers they were written with.** `results/scoreboard.md` and `results/scores.json` hold the current ones.
