# Phase 7: README, verify.py and the explainer

## What was built

| File | What it is |
|---|---|
| `verify.py` | The final check: one command, six PASS or FAIL lines, exit code 0 only if all pass. On a fresh clone it first downloads the data and builds what the tests need. |
| `README.md` | The question, the result with error bars, a demo screenshot, the three worst games, the limits, how to run it, and credit. |
| `EXPLAINER.md` | Two pages in plain English, then 15 interview questions that point to the exact file. |
| `src/readme_tables.py` | Generates the README's tables, so no score in them is typed by hand. |
| `src/worst_games.py` | Picks the three worst games by a fixed rule and prints what misled the model. |
| `tests/test_verify.py` | Plants faults and checks that `verify.py` reports them. Two more are in `tests/test_no_leak.py`. |
| `results/demo.png` | The demo at case 182, line 165 (headless Edge, 1280x800). |

## verify.py on a fresh clone

Cloned from commit `0f4a7b7` into an empty folder, with a new virtual environment installed from `requirements.txt` only:

```
$ python verify.py
Setup: downloading the text data (about 7 MB) ...
Setup: building data/processed/games.json ...
Setup: building the demo data, about a minute ...
Running six checks on 191 games. The slow part retrains every model.

PASS  1. All tests pass
      59 passed in 24.93s

PASS  2. No recording is in both train and test
      66 recordings, 5 folds and 4 tuning folds in each; no two recordings share more than 2 long lines

PASS  3. No line after the vote is in the model input
      23358 lines in 191 games, all before the vote (133 games have a cut point, 103 an app vote call in the raw transcript)

PASS  4. With shuffled wolf labels, AUROC falls to about 0.50
      mean of 20 shuffles: Talk amount 0.490 (one shuffle varies by 0.041), TF-IDF + LR 0.506 (one shuffle varies by 0.035)

PASS  5. No sudden AUROC jump at the end of the game
      AUROC at 25%, 50%, 75%, 100% of the game
         Talk amount: 0.533 0.556 0.571 0.566
         TF-IDF + LR: 0.546 0.557 0.557 0.566
         TF-IDF + LR, mean per line (diagnostic): 0.550 0.560 0.562 0.577
         A: averaged text + talk: 0.548 0.554 0.580 0.583
         B: A + persuasion tags: 0.527 0.549 0.565 0.568
         C: A + previous 2 lines: 0.536 0.568 0.583 0.590
         D: A + accusations: 0.532 0.553 0.574 0.577
         E: everything: 0.540 0.555 0.575 0.573

PASS  6. A re-run gives the numbers in README.md
      3 tables and 93 quoted scores in README.md match the re-run

6 of 6 checks passed in 10.3 minutes.
Safe to push.
```

Added after that run: this report, corrected notes (a comment in `verify.py`, two rows in `DECISIONS.md`), and the confidence intervals in one README sentence. No code or score changed. A second full run, in the project folder after the notes were corrected, also passed 6 of 6 in 8.3 minutes.

## How each check can fail

| Check | Planted fault that it reports |
|---|---|
| 1 | Any failing test. A skipped test counts as a failure too, because it has checked nothing. |
| 2 | Splitting by single game; the same video under two names |
| 3 | The line "I win." after the vote; a line from an earlier game in the same transcript |
| 4 | A model that reads the labels; a model trained on the test games |
| 5 | A rise from 0.55 to 0.65 over the last quarter |
| 6 | A changed table cell; a rounded-up score in a sentence; an out-of-date scoreboard |

## What went wrong

1. **Check 3 found a real data bug.** One transcript held two games, so the model read 267 lines of the wrong game, including talk after its vote. It is fixed, and every score was run again. The word model went from 0.555 [0.497, 0.612] to 0.566 [0.511, 0.622] and talk amount from 0.570 [0.524, 0.615] to 0.566 [0.518, 0.611]. Details and old vs new for every method: `results/two_games_fix.md`.
2. **Check 4 would have passed without testing anything.** The model cache ignored the labels, so training on shuffled labels could have returned the model fit on the real ones. The labels are now part of the cache key, and a test guards it.
3. **The first full run crashed checks 3, 5 and 6.** `evaluate.run` only added the paired differences when writing files. `verify.py` reported the crashes as FAIL. Fixed, with fast tests for that path.
4. **I assumed the wrong noise level for check 4.** One shuffle varies by about 0.04, not 0.026. The limit of 0.02 was set before the first run and was not changed. It is a little over two standard errors.

## What is still weak

- **Check 5 is a weak detector.** With the vote cut switched off completely, the AUROC at 75% and 100% was 0.554 and 0.556 for the word model, and 0.570 and 0.557 for talk amount: no jump. Too few games have talk after the vote (340 lines in 78 games) to move the average. Check 3 is the one that protects against reveals.
- **18 of the vote cuts were set by hand.** Check 3 confirms that no line follows its cut or an app's vote call. It cannot tell whether a cut made by hand is in the right place.
- **The result is fragile.** Correcting one game out of 191 moved the word model's interval from touching 0.50 to clearing it.

## Done when

`verify.py` prints PASS for everything on a fresh clone: **yes**.

Phase 6 (BERT) was not done. It is optional and needs a GPU, which needs the owner's go-ahead.
