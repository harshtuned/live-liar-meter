# Phase 4: Use the conversation

**Status: done.** All five pre-registered experiments ran, and the table below shows what each addition gained or lost. Owner's instruction: stop after Phase 4.

## What I built

**Review fixes, committed before Phase 4** (commit 2fa3746):
1. *Talk-amount direction.* `fit_talk` only ever received training-fold games, so its direction was already learned inside each fold. The line-ratio coefficient is negative in all five training folds (-0.172, -0.273, -0.190, -0.370, -0.208), and the score is unchanged at 0.570 [0.524, 0.615]. New tests in `tests/test_no_leak.py` check three things. Every fit sees only training recordings. Flipping the test-fold labels leaves the talk model's test predictions unchanged. Flipping the training labels flips its direction.
2. *Random baseline.* Each game's AUROC is now averaged over 1000 seeds: 0.499 [0.497, 0.501]. A single seed lands anywhere from 0.448 to 0.550, which is why the old one-draw row (0.487) was misleading. Every method is now judged against 0.50 through its own CI, with a "CI above 0.50?" column. The "minus Random" column is gone. I corrected the Phase 3 report: the text model's CI includes 0.50, so it does not beat chance.
3. *Cut test.* `tests/test_loader.py::test_cut_rec_id_is_the_first_line_removed` builds the games fresh from `data/raw`. It checks that in `2ba4023c...|Game10` the cut is line 130, line 129 is kept, and line 130 ("I win.") is not in the model's lines. A second test checks that no game keeps any line at or after its cut.
4. *Talk tracking and the human comparison.* The scoreboard now reports, for every method, the within-game rank correlation between a player's end score and how many lines they spoke. It also scores every model on the 93 games where no werewolf card moved, with the paired difference against human votes.

**Phase 4.** The five experiments were written in `DECISIONS.md` and committed (e2dd2f3) before any Phase 4 code ran.
- `src/loader.py` now also stores, for each line that names another player, a copy of the text with that player as `TARGET` and everyone else as `PLAYER` (`target_texts`). There are 3,523 (line, named scored player) pairs in 3,239 lines. The named player started as a wolf in 30.7% of pairs, against 25.7% of players overall.
- `src/model.py`:
  - `rows_of(game, kind)` says what a classifier scores. `"line"` is each line, about its speaker. `"target"` is each (line, named scored player who is not the speaker), about the named player. The vectorizer, tags, context and C tuning are shared by both kinds.
  - `mean_evidence` averages `logit(p) - logit(base_rate)` per player over lines 1..t.
  - `player_features` stacks [averaged text score, (averaged accused score), line ratio, word ratio].
  - `make_fit_combined(view, targets)` trains a StandardScaler + logistic regression (C = 1) on end-of-game features of the training games. The text features of the training games come from inner out-of-fold probabilities. For test games, the classifiers refit on all training games and the combiner runs after every line.
  - `EXPERIMENTS` lists A-E exactly as pre-registered, and `phase4_table` writes the table.
  - `python src/model.py phase4` prints the per-fold settings.
- New tests: E's row t does not change when the lines after t are removed (no peeking, with tags, context and accusations all on). Target rows are never about the speaker and always contain `TARGET`.

## Results

Within-game AUROC, out-of-fold, 5 folds grouped by recording, 163 games with a wolf and a non-wolf. 95% CIs come from 2000 bootstrap resamples of recordings. Differences are paired, using the same resamples. None of the intervals is corrected for running five experiments.

| Experiment | Uses human tags? | Within-game AUROC [95% CI] | CI above 0.50? | minus Talk amount [95% CI] | minus A [95% CI] |
|---|---|---|---|---|---|
| Random (mean of 1000 seeds) | no | 0.499 [0.497, 0.501] | no | - | - |
| Talk amount | no | 0.570 [0.524, 0.615] | yes | - | - |
| TF-IDF + LR (Phase 3, SPEC belief engine) | no | 0.555 [0.499, 0.611] | no | -0.015 [-0.080, +0.055] | - |
| A: averaged text + talk | no | 0.579 [0.536, 0.622] | yes | +0.009 [-0.007, +0.027] | - |
| B: A + persuasion tags | yes | 0.564 [0.518, 0.607] | yes | -0.006 [-0.021, +0.007] | -0.015 [-0.037, +0.005] |
| C: A + previous 2 lines | no | 0.591 [0.542, 0.640] | yes | +0.021 [+0.001, +0.042] | +0.012 [-0.003, +0.027] |
| D: A + accusations | no | 0.582 [0.542, 0.621] | yes | +0.011 [-0.006, +0.031] | +0.002 [-0.011, +0.015] |
| E: everything | yes | 0.579 [0.535, 0.618] | yes | +0.009 [-0.009, +0.028] | -0.000 [-0.021, +0.019] |

| Experiment | AUROC 25% | 50% | 75% | No wolf card moved [95% CI] | minus Human votes, no card moved [95% CI] | Brier [95% CI] | Rank corr. with line count [95% CI] |
|---|---|---|---|---|---|---|---|
| Talk amount | 0.531 | 0.554 | 0.571 | 0.536 [0.469, 0.607] | -0.133 [-0.241, -0.014] | 0.190 [0.178, 0.203] | -0.951 [-0.969, -0.931] |
| TF-IDF + LR | 0.541 | 0.554 | 0.548 | 0.525 [0.469, 0.577] | -0.144 [-0.241, -0.044] | 0.191 [0.179, 0.203] | -0.099 [-0.188, -0.002] |
| A | 0.543 | 0.553 | 0.580 | 0.541 [0.474, 0.617] | -0.128 [-0.235, -0.011] | 0.189 [0.178, 0.202] | -0.917 [-0.937, -0.896] |
| B | 0.525 | 0.549 | 0.571 | 0.528 [0.462, 0.596] | -0.141 [-0.247, -0.027] | 0.190 [0.178, 0.203] | -0.943 [-0.961, -0.923] |
| C | 0.528 | 0.566 | 0.586 | 0.550 [0.478, 0.628] | -0.119 [-0.233, +0.006] | 0.189 [0.178, 0.202] | -0.891 [-0.917, -0.864] |
| D | 0.529 | 0.556 | 0.578 | 0.547 [0.482, 0.618] | -0.123 [-0.231, -0.007] | 0.189 [0.178, 0.202] | -0.889 [-0.911, -0.866] |
| E | 0.535 | 0.557 | 0.576 | 0.541 [0.476, 0.609] | -0.128 [-0.230, -0.019] | 0.190 [0.179, 0.203] | -0.907 [-0.927, -0.885] |

On the games where no werewolf card moved, human votes score 0.669 [0.580, 0.746].

## What this says
- **All five beat chance, but only C beats talk amount, and only just.** C (previous 2 lines) is +0.021 [+0.001, +0.042] over talk amount. The lower end is +0.001, and this is one of five comparisons with no correction for multiple tests, so I would not lean on it. Taken literally, C meets SPEC's minimum bar (CI above 0.50 and beats talk amount). It does not reach the "good" bar of 0.60. A, D and E are within about +0.01 of talk amount, with intervals that include 0.
- **No single addition clearly helps over A.** Previous lines give +0.012 [-0.003, +0.027] and accusations +0.002 [-0.011, +0.015]. Human tags make it slightly worse, -0.015 [-0.037, +0.005]. So nothing is lost by dropping the tags, which a live version would not have anyway.
- **These scores are mostly talk amount.** Within a game, the A-E scores rank players almost the same way as their line counts (rank correlation -0.89 to -0.94). The text-only score's correlation is -0.10. In every fold and every experiment, the combiner's biggest weight is the line ratio, always negative (-0.17 to -0.37).
- **The text classifiers show no reliable signal on held-out recordings.**
  - *Line classifiers.* Their inner out-of-fold log loss is never more than 0.0002 better than always guessing the base rate, and is often worse. That holds in every fold, with or without tags or previous lines.
  - *Accusation classifier.* It is worse than the base rate in all 5 folds, for example 0.6050 against 0.6036.
  - *Combiner weights.* The weights on the text and accused scores flip sign from fold to fold. For C the text weight is +0.129, +0.112, -0.196, -0.038, +0.130.
  - *Reading C.* So C's +0.021 over talk amount is not backed by a stable text effect. I read it as most likely noise.
- **Humans are still clearly better** on the games where no wolf card moved: 0.669 against 0.53-0.55. The gap is -0.12 to -0.14. For C the interval just touches 0 (-0.119 [-0.233, +0.006]); for the others it excludes 0.
- **Leak checks.** No within-game AUROC is above 0.75. AUROC rises slowly through the game with no jump at the end; C goes 0.528, 0.566, 0.586, 0.591.

## Anything that went wrong or differs from the plan
- *Talk direction.* It was already learned inside training folds, so re-scoring changed nothing (0.570 before and after). What was wrong was a sentence in the Phase 2 report: it quoted all-games averages without saying they were description only. I corrected the report and added tests rather than changing code.
- *A test bug of mine.* The new no-peeking test first failed because it selected games with `"Ego4D"`, but the loader stores the source as `"ego4d"`. It found no games, and the classifier then had nothing to fit. I fixed the label. The test's checks are unchanged, and it passes.
- *Departure from SPEC.* A-E do not use SPEC's summed log-odds update. They use the learned per-player combiner you asked for, and accusations enter as a feature of that combiner rather than through `belief.run_game`'s target update. The Phase 3 row is still the SPEC model. If A-E is to become the main model, `SPEC.md` needs to say so.
- *Runtime.* The scoreboard now takes 14 m 42 s on the laptop CPU (it was about 70 s), because each experiment runs its own nested tuning.
- *Phase 3 wording.* The Phase 3 report claimed "beats random" against one random draw. It is corrected in place, with the old line struck through.

## Per-fold settings
`python src/model.py phase4` (10 m 49 s). Every C and coefficient below was chosen on training folds only. The line and target "constant" losses are what you get from always predicting the training base rate.
```
A: averaged text + talk
  fold 0: line C=0.03 OOF log loss 0.5702 (constant 0.5703); combiner coef text +0.078, lines -0.176, words -0.033
  fold 1: line C=0.03 OOF log loss 0.5697 (constant 0.5696); combiner coef text +0.048, lines -0.273, words +0.025
  fold 2: line C=0.01 OOF log loss 0.5676 (constant 0.5663); combiner coef text -0.200, lines -0.197, words -0.098
  fold 3: line C=0.03 OOF log loss 0.5760 (constant 0.5754); combiner coef text +0.008, lines -0.369, words +0.113
  fold 4: line C=0.03 OOF log loss 0.5652 (constant 0.5652); combiner coef text +0.070, lines -0.197, words +0.009
B: A + persuasion tags
  fold 0: line C=0.01 OOF log loss 0.5707 (constant 0.5703); combiner coef text +0.020, lines -0.174, words -0.039
  fold 1: line C=0.01 OOF log loss 0.5701 (constant 0.5696); combiner coef text -0.058, lines -0.263, words +0.016
  fold 2: line C=0.01 OOF log loss 0.5676 (constant 0.5663); combiner coef text -0.182, lines -0.181, words -0.113
  fold 3: line C=0.01 OOF log loss 0.5765 (constant 0.5754); combiner coef text -0.070, lines -0.366, words +0.109
  fold 4: line C=0.01 OOF log loss 0.5655 (constant 0.5652); combiner coef text +0.002, lines -0.208, words +0.016
C: A + previous 2 lines
  fold 0: line C=0.03 OOF log loss 0.5701 (constant 0.5703); combiner coef text +0.129, lines -0.180, words -0.030
  fold 1: line C=0.03 OOF log loss 0.5696 (constant 0.5696); combiner coef text +0.112, lines -0.274, words +0.026
  fold 2: line C=0.01 OOF log loss 0.5676 (constant 0.5663); combiner coef text -0.196, lines -0.196, words -0.100
  fold 3: line C=0.01 OOF log loss 0.5761 (constant 0.5754); combiner coef text -0.038, lines -0.370, words +0.113
  fold 4: line C=0.03 OOF log loss 0.5651 (constant 0.5652); combiner coef text +0.130, lines -0.196, words +0.007
D: A + accusations
  fold 0: line C=0.03 OOF log loss 0.5702 (constant 0.5703); target C=0.03 OOF log loss 0.6050 (constant 0.6036, target base rate 0.292); combiner coef text +0.088, accused -0.030, lines -0.178, words -0.032
  fold 1: line C=0.03 OOF log loss 0.5697 (constant 0.5696); target C=0.01 OOF log loss 0.6190 (constant 0.6178, target base rate 0.308); combiner coef text +0.096, accused -0.128, lines -0.279, words +0.025
  fold 2: line C=0.01 OOF log loss 0.5676 (constant 0.5663); target C=0.1 OOF log loss 0.6223 (constant 0.6217, target base rate 0.313); combiner coef text -0.220, accused +0.052, lines -0.198, words -0.094
  fold 3: line C=0.03 OOF log loss 0.5760 (constant 0.5754); target C=0.1 OOF log loss 0.6303 (constant 0.6290, target base rate 0.323); combiner coef text -0.013, accused +0.060, lines -0.369, words +0.111
  fold 4: line C=0.03 OOF log loss 0.5652 (constant 0.5652); target C=0.01 OOF log loss 0.6098 (constant 0.6091, target base rate 0.298); combiner coef text +0.105, accused -0.108, lines -0.192, words +0.009
E: everything
  fold 0: line C=0.03 OOF log loss 0.5705 (constant 0.5703); target C=0.03 OOF log loss 0.6051 (constant 0.6036, target base rate 0.292); combiner coef text +0.103, accused +0.076, lines -0.187, words -0.022
  fold 1: line C=0.01 OOF log loss 0.5700 (constant 0.5696); target C=0.01 OOF log loss 0.6196 (constant 0.6178, target base rate 0.308); combiner coef text +0.008, accused -0.109, lines -0.283, words +0.029
  fold 2: line C=0.01 OOF log loss 0.5676 (constant 0.5663); target C=0.01 OOF log loss 0.6233 (constant 0.6217, target base rate 0.313); combiner coef text -0.122, accused -0.095, lines -0.186, words -0.108
  fold 3: line C=0.01 OOF log loss 0.5765 (constant 0.5754); target C=0.03 OOF log loss 0.6307 (constant 0.6290, target base rate 0.323); combiner coef text -0.072, accused +0.026, lines -0.365, words +0.108
  fold 4: line C=0.01 OOF log loss 0.5655 (constant 0.5652); target C=0.01 OOF log loss 0.6099 (constant 0.6091, target base rate 0.298); combiner coef text +0.045, accused -0.040, lines -0.214, words +0.023
```

## Command output
`python -m pytest -q`: 36 passed.

`python src/evaluate.py` (full output, also in `results/scoreboard.md`):
```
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

real	14m41.674s
user	0m0.000s
sys	0m0.046s
```
