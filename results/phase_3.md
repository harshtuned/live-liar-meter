# Phase 3: First real liar meter

## What I built
- `src/model.py`: a line classifier, TF-IDF (word 1-2 grams, one-letter tokens kept so "I" counts, min_df 2, sublinear tf) + logistic regression, predicting "this line was said by a starting wolf". No `class_weight`, so its output stays a probability.
- It feeds the belief engine from Phase 1. Each player starts at the training wolf rate; each line moves only its speaker by `alpha * (logit(p_line) - logit(base_rate))`.
- Fit on training folds only, per outer fold: TF-IDF vocabulary, base rate (share of wolf lines), prior (share of wolf players), C, alpha.
  - C is chosen from {0.01, 0.03, 0.1, 0.3, 1} by out-of-fold line log loss in a 4-fold grouped CV inside the training folds.
  - alpha is chosen from 61 values between 0.001 and 1 by log loss of the end-of-game beliefs, using those inner out-of-fold line probabilities (so the classifier never scored lines it was trained on).
- A diagnostic row, "mean per line": the same classifier, but each player's score is the *average* evidence of their lines instead of the sum. It ignores how much someone talked.
- `src/evaluate.py` now also prints paired bootstrap differences between the model and the baselines.

## Commands and real output
```
$ python src/model.py
Per-fold settings (chosen on training folds only):
  fold 0: C=0.03 alpha=0.17783 base_rate=0.257 prior=0.253 inner line log loss C=0.01: 0.5703, C=0.03: 0.5702, C=0.1: 0.5705, C=0.3: 0.5727, C=1.0: 0.5812 (constant: 0.5703)
  fold 1: C=0.03 alpha=0.0631 base_rate=0.257 prior=0.257 inner line log loss C=0.01: 0.5698, C=0.03: 0.5697, C=0.1: 0.5701, C=0.3: 0.5723, C=1.0: 0.5808 (constant: 0.5696)
  fold 2: C=0.01 alpha=0.001 base_rate=0.254 prior=0.253 inner line log loss C=0.01: 0.5676, C=0.03: 0.5677, C=0.1: 0.5683, C=0.3: 0.5709, C=1.0: 0.5798 (constant: 0.5663)
  fold 3: C=0.03 alpha=0.001 base_rate=0.262 prior=0.268 inner line log loss C=0.01: 0.5761, C=0.03: 0.5760, C=0.1: 0.5766, C=0.3: 0.5791, C=1.0: 0.5883 (constant: 0.5754)
  fold 4: C=0.03 alpha=0.1122 base_rate=0.253 prior=0.251 inner line log loss C=0.01: 0.5652, C=0.03: 0.5652, C=0.1: 0.5657, C=0.3: 0.5682, C=1.0: 0.5773 (constant: 0.5652)

Top 20 wolf n-grams (model fit on all games, C=0.03, for reading only):
  me                     +0.278   in the top 20 of 5/5 fold models
  t know                 +0.199   in the top 20 of 5/5 fold models
  did you                +0.179   in the top 20 of 5/5 fold models
  werewolf               +0.177   in the top 20 of 5/5 fold models
  okay                   +0.146   in the top 20 of 4/5 fold models
  interesting            +0.133   in the top 20 of 4/5 fold models
  you switched           +0.132   in the top 20 of 3/5 fold models
  i don                  +0.126   in the top 20 of 4/5 fold models
  look at                +0.122   in the top 20 of 3/5 fold models
  rob from               +0.119   in the top 20 of 3/5 fold models
  who d                  +0.118   in the top 20 of 3/5 fold models
  if                     +0.117   in the top 20 of 2/5 fold models
  maybe                  +0.115   in the top 20 of 3/5 fold models
  sick                   +0.114   in the top 20 of 3/5 fold models
  i was                  +0.113   in the top 20 of 2/5 fold models
  really                 +0.111   in the top 20 of 2/5 fold models
  into                   +0.111   in the top 20 of 2/5 fold models
  ooh                    +0.110   in the top 20 of 2/5 fold models
  confused               +0.108   in the top 20 of 2/5 fold models
  at                     +0.108   in the top 20 of 4/5 fold models

Top 20 non-wolf n-grams:
  say                    -0.184
  i know                 -0.154
  villager               -0.152
  minion                 -0.150
  werewolves             -0.146
  want to                -0.136
  i switched             -0.135
  you re                 -0.124
  not                    -0.122
  doppelganger           -0.119
  no no                  -0.119
  the                    -0.118
  nope                   -0.116
  god                    -0.114
  am                     -0.112
  do you                 -0.105
  the minion             -0.104
  what d                 -0.102
  or                     -0.100
  re                     -0.099

$ python src/evaluate.py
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
```

## Top 20 wolf words: check for player names and leaks
- **Player names:** none in either list. Names were replaced by `PLAYER` and `player` is not in either top 20. (Remaining capitalised words were checked in Phase 0.)
- **Leaks:** no outcome words (win, dies, killed, flip, town). `werewolf` is the one game word on the wolf side. Lines containing it are spoken by a wolf 25%, 23%, 28%, 29% of the time in the four quarters of the game (base rate 26%): no spike at the end, so it is not a leftover reveal.
- **Style, not leaks:** `sick` is mostly one player's catchphrase (Justin said 20 of 32). The same YouTube group plays in many recordings, so the model can partly learn people's habits. Roles are dealt at random, so this adds noise rather than a leak.
- The lists are plausible for the game: wolves say "me", "I don't know", "did you", "you switched", "rob from", "maybe", "confused"; non-wolves say "I know", "I switched", "villager", "minion", "nope".

## Reading the results
- ~~The meter beats random (+0.069 [+0.005, +0.129])~~ Corrected after review: its CI includes 0.50 (0.555 [0.499, 0.611]), so it does **not** beat chance. The +0.069 was a difference against one random draw that happened to be low (0.487). It also does **not beat talk amount** (-0.015 [-0.080, +0.055]). So SPEC's minimum success bar (CI above 0.50 and beats talk amount) is **not met** in Phase 3.
- Single lines carry very little signal across recordings. The best inner-CV line log loss is no better than predicting the base rate for every line (fold 2: 0.5676 vs 0.5663 for a constant; fold 3: 0.5760 vs 0.5754). In those folds alpha is tuned to 0.001, i.e. the meter barely moves. The Brier score equals the prior's (0.191).
- Averaging instead of summing gives 0.572: about the same as talk amount. Summing lets players who talk a lot drift further in whatever direction their lines lean, which hides part of the "wolves talk less" signal.
- AUROC is flat across the game (0.541, 0.554, 0.548, 0.555 at 25/50/75/100%). No sudden jump at the end, which supports that the vote cut removed role reveals.
- No AUROC near 0.75, so no leak alarm.

## Done when
- Score with an error bar next to every baseline: yes (table above).
- Top 20 wolf words listed and checked for names and leaks: yes.

## What went wrong
- With C in {0.1, ..., 3}, every fold chose the smallest value, so I extended the grid down to 0.01 (folds now pick 0.01 or 0.03). With alpha in [0.01, 1], two folds picked the edge, so I extended it down to 0.001. Both choices are made on training folds only and are recorded in DECISIONS.md.
- I first built the feature matrix with `scipy.sparse`. scipy is not on the allowed package list (it comes with scikit-learn), so I switched to scikit-learn's `ColumnTransformer`.
- The diagnostic first used a fixed C = 1. I changed it to share the tuned classifier, so the only difference from the main row is sum vs average.

## Update after review (2026-12-15)
- Random is now averaged over 1000 seeds (0.499). Every method is compared with 0.50 through its own CI, and "beats random" is no longer used. The text model's CI is 0.555 [0.499, 0.611], which includes 0.50.
- **Does the text score just track talk amount?** Hardly. The within-game rank correlation between a player's end score and how many lines they spoke is -0.099 [-0.188, -0.002] for TF-IDF + LR. For the per-line average it is -0.069 [-0.157, +0.014]. For the talk-amount model it is -0.951, by construction.
- **Against the humans:** on the 93 games with a wolf where no werewolf card moved, the text model scores 0.525 [0.469, 0.577] and the human votes score 0.669 [0.580, 0.746]. The paired difference is -0.144 [-0.241, -0.044], so the humans are clearly better.
