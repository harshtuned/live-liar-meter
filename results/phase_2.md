# Phase 2: Scoreboard before any model

## What I built
- `src/splits.py`: 5 folds grouped by recording. Recordings are shuffled with a fixed seed and then placed largest first into the fold with the fewest games, so folds are balanced: 39/38/38/38/38 games, 14/13/13/13/13 recordings. A recording is never in two folds (`check_no_overlap`).
- `src/metrics.py`: within-game AUROC (share of wolf/non-wolf pairs in a game where the wolf scores higher, ties count half, averaged over the games that have both), Brier score, calibration bins, AUROC after 25/50/75/100% of the lines, and a 95% bootstrap CI that resamples whole recordings (2,000 draws, seed 0). All methods share the same draws, so differences between methods can be paired.
- `src/baselines.py`:
  - **Random**: a random score per player, fixed for the game.
  - **Prior only**: every player gets the training wolf rate (25.7%). This is the Brier score of knowing nothing; its AUROC is exactly 0.5 because every pair ties.
  - **Talk amount**: logistic regression (standardised, fit on training folds only) on each player's lines and words so far divided by an equal share. Trained on full games, applied after every line.
  - **Human votes**: share of votes a player got from voters who did not start as wolves. Votes happen at the end, so only the 100% column is filled.
- `src/evaluate.py`: one command that cross-validates every method on the same folds and prints the table; writes `results/scoreboard.md`, `results/scores.json`, `results/calibration.png`, `results/auroc_by_fraction.png`.
- `tests/test_splits.py`, `tests/test_metrics.py`.

## Commands and real output
```
$ python -m pytest -q
..........................                                               [100%]
26 passed in 0.43s

$ python src/evaluate.py
Out-of-fold scores, 5 folds grouped by recording, 191 games, 66 recordings. Within-game AUROC averages 163 games that have a wolf and a non-wolf. 95% CIs: 2000 bootstrap resamples of recordings.

| Method | Within-game AUROC [95% CI] | Brier [95% CI] | AUROC 25% | AUROC 50% | AUROC 75% | AUROC, no wolf card moved | Minion vs village AUROC |
|---|---|---|---|---|---|---|---|
| Random | 0.487 [0.437, 0.539] | n/a | 0.487 | 0.487 | 0.487 | 0.502 [0.443, 0.565] | 0.462 [0.379, 0.588] |
| Prior only | 0.500 [0.500, 0.500] | 0.191 [0.179, 0.204] | 0.500 | 0.500 | 0.500 | 0.500 [0.500, 0.500] | 0.500 [0.500, 0.500] |
| Talk amount | 0.570 [0.524, 0.615] | 0.190 [0.178, 0.203] | 0.531 | 0.554 | 0.571 | 0.536 [0.469, 0.607] | 0.681 [0.563, 0.781] |
| Human votes | 0.591 [0.531, 0.645] | n/a | n/a | n/a | n/a | 0.669 [0.580, 0.746] | 0.486 [0.385, 0.601] |
```

## Reading the table
- Random lands at 0.487 and its CI covers 0.50, as it should.
- Talk amount already beats random: 0.570 [0.524, 0.615]. Wolves talk less: on average they speak 0.94 of an equal share of lines, non-wolves 1.02 (coefficient on the line ratio is negative). So the text model has to beat 0.57, not 0.50.
- Human votes: 0.591 over all games, 0.669 [0.580, 0.746] on the 93 games where no werewolf card moved (the main human comparison, see SPEC). Humans had faces, voices and night information.
- Talk amount also separates Minions from the village team (0.681, but only 27 Minions, so the CI is wide).
- Talk amount's Brier score (0.190) is barely better than the prior (0.191): its probabilities stay close to the base rate.

## Done when
- Random scores about 0.50: 0.487 [0.437, 0.539]. Yes.
- One command prints the results table: `python src/evaluate.py`. Yes.

## What went wrong
Nothing broke. One choice to flag: the human vote share is not a probability, so it has no Brier score.
