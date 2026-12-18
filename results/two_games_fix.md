# Two games in one transcript: old vs new scores

A bug fix, not a new experiment (DECISIONS.md, 2026-12-18).

## The bug

The transcript of `YT|ONE NIGHT ULTIMATE WEREWOLF  Retro 1|Game10` holds two games back to back:

| Lines | What it is |
|---|---|
| 1-139 | an earlier game, ending with the app's "Time's up. 3, 2, 1. Vote." |
| 140-279 | its reveal ("I was a werewolf", "You got me"), chat, and a night that was dealt again |
| 280-400 | the game the labels describe |
| 401 | the app's "Time is up, everyone.", where the loader already cut |

The dataset's roles and votes belong to the second game. So the model read 267 lines from another game with the wrong labels, including talk after a vote, which AGENTS.md forbids.

It was found while writing check 3 of `verify.py`. The Phase 0 check looked for the vote only in the last 40% of each transcript, and read the endings by hand, so it never looked at the middle.

## The fix

`detect_start` in `src/loader.py`: if the app calls a vote and later starts a new night, the game begins at that night. The rule fires in this one game out of 191. Nothing else changed: same methods, folds, seeds, tuning grids and pre-registered experiments.

- This game goes from 382 lines to 115. No other game changed.
- Model lines go from 23,625 to 23,358.
- Two new tests in `tests/test_loader.py` failed before the fix and pass after it.
- No other transcript has a second night after a vote. No two recordings share more than 2 long lines, so no game appears under two names.

## Old vs new

Within-game AUROC over 163 games, out of fold, at 100% of the game. 95% CIs come from 2000 bootstrap resamples of recordings. "Minus talk" is the paired difference against talk amount.

| Method | Old AUROC [95% CI] | New AUROC [95% CI] | Change | Old minus talk [95% CI] | New minus talk [95% CI] |
|---|---|---|---|---|---|
| Random (mean of 1000 seeds) | 0.499 [0.497, 0.501] | 0.499 [0.497, 0.501] | +0.0000 | - | - |
| Talk amount | 0.570 [0.524, 0.615] | 0.566 [0.518, 0.611] | -0.0043 | - | - |
| Human votes | 0.591 [0.531, 0.645] | 0.591 [0.531, 0.645] | +0.0000 | - | - |
| TF-IDF + LR (word model) | 0.555 [0.497, 0.612] | 0.566 [0.511, 0.622] | +0.0108 | -0.015 [-0.082, +0.055] | -0.000 [-0.063, +0.070] |
| TF-IDF + LR, mean per line (diagnostic) | 0.570 [0.513, 0.632] | 0.577 [0.522, 0.636] | +0.0074 | -0.000 [-0.067, +0.076] | +0.011 [-0.055, +0.085] |
| A: averaged text + talk | 0.579 [0.536, 0.622] | 0.583 [0.540, 0.626] | +0.0034 | +0.009 [-0.007, +0.027] | +0.017 [-0.001, +0.034] |
| B: A + persuasion tags | 0.564 [0.518, 0.607] | 0.568 [0.520, 0.612] | +0.0037 | -0.006 [-0.021, +0.007] | +0.002 [-0.012, +0.016] |
| C: A + previous 2 lines | 0.589 [0.539, 0.636] | 0.590 [0.541, 0.638] | +0.0010 | +0.019 [-0.002, +0.040] | +0.024 [+0.001, +0.046] |
| D: A + accusations | 0.582 [0.542, 0.621] | 0.577 [0.534, 0.620] | -0.0041 | +0.011 [-0.006, +0.031] | +0.012 [-0.007, +0.033] |
| E: everything | 0.568 [0.528, 0.607] | 0.573 [0.532, 0.612] | +0.0049 | -0.002 [-0.020, +0.019] | +0.007 [-0.013, +0.029] |

## What it means

- **The word model's interval now clears 0.50, barely.** Its lower end went from 0.497 to 0.511. By this project's rule it now counts as better than chance. But correcting one game out of 191 was enough to flip that, so it is weak evidence, and it should be read that way.
- **It still does not beat talk amount.** The two now score the same to three decimals. SPEC's minimum bar asks for both, so the word model still misses it.
- **C's gain over talk amount clears 0 again, by 0.001.** It did so before the name fix, did not after it, and does now. A result that flips with every small data fix is what noise looks like, which is how the owner already decided to treat it. It is also one of five comparisons with no correction.
- **The demo page changed.** It shows Talk 0.566 and Words 0.566, and says "Both meters are only a little better than chance" where it used to say the Word meter was "not clearly better than chance".
- The Phase 2-5 reports and `results/name_fix.md` keep the numbers they were written with. `results/scoreboard.md` and `results/scores.json` hold the current ones.
