# Live Liar Meter: Roadmap

Do every phase in order. Do not start a phase until the previous one's "Done when" is true.

## Phase 0: Check the data
- **Build:** download the text files only (no videos), write a loader, write `DATA_CARD.md`
- **Answer these in the data card, with numbers:**
  1. How many games load, and how many have 0, 1 and 2 starting wolves?
  2. Do transcripts continue past the vote? Print the last 15 lines of 20 random games to `results/endings.md`. If players reveal roles, find the cut point for every game and drop what follows.
  3. Does any recording appear in more than one official split?
  4. How many lines have a speaker who is not in `playerNames`?
  5. In how many games did a werewolf card move?
- **Done when:** all five are answered and `results/endings.md` marks the cut point in each sample game
- **Stop and rethink if:** fewer than about 150 games are usable, or the cut point cannot be found reliably

## Phase 1: Belief engine
- **Build:** `belief.py` with the update rule from `SPEC.md`, plus tests
- **Done when:** these tests pass
  - start at 20%, see a line wolves say 2x as often: 33.3%
  - start at 20%, see 20 lines at 1.2x each with `alpha = 1`: 90.6%
  - the same 20 lines with `alpha = 0.3`: 42.7%

## Phase 2: Scoreboard before any model
- **Build:** grouped 5-fold splits, within-game AUROC, Brier score, bootstrap intervals; then score random, talk amount and human votes
- **Done when:** random scores about 0.50 and one command prints the results table

## Phase 3: First real liar meter
- **Build:** TF-IDF + logistic regression (scikit-learn), connected to the belief engine
- **Watch out:** do not use `class_weight="balanced"`. It shifts the probabilities and breaks the update rule.
- **Done when:** it has a score with an error bar next to every baseline, and the top 20 wolf words are listed and checked for player names and leaks

## Phase 4: Use the conversation
- **Build:** add persuasion tags and the previous lines as features; let an accusation move the accused player's probability
- **Test one change at a time**, so it is clear which one helped
- **Note:** the tags were made by humans. A truly live version would have to predict them, so report results with and without tags.
- **Done when:** a table shows what each addition gained or lost

## Phase 5: Demo
- **Build:** a static web page in `app/` (plain HTML, CSS and JS, no libraries) in the owner's "casefile" design. It replays a held-out game line by line with moving bars, shows which words moved them, and reveals the wolf at the end. Its data (`app/data.js`) holds out-of-fold predictions only and is not committed.
- **Done when:** after a clean install, `python src/export_app.py` writes `app/data.js`, and `app/index.html` opens with a double-click

## Phase 6: BERT, optional (needs a Kaggle T4, so ask first)
- **Build:** frozen sentence embeddings + logistic regression first; fine-tune only if that helps
- **Done when:** it is compared with Phase 3 on the same folds

## Phase 7: Finish
- **Build:**
  - `README.md`: the question, the result with error bars, a demo screenshot, 3 games it got badly wrong and why, the limits, how to run it, and credit to the dataset authors (Lai et al., ACL Findings 2023)
  - `verify.py`: one command that prints PASS or FAIL for each of:
    1. All tests pass
    2. No recording appears in both train and test in any fold
    3. No line after the vote is in the model input
    4. With wolf labels shuffled inside each game, within-game AUROC falls to about 0.50
    5. AUROC by share of the game read (25%, 50%, 75%, 100%) has no sudden jump at the end, which would suggest role reveals were left in
    6. Re-running the main experiment gives the same numbers as the README
  - `EXPLAINER.md`: two pages in plain English covering Bayes updating, TF-IDF, logistic regression, AUROC and calibration as used in this project, then 15 likely interview questions with answers that point to the exact file
- **Done when:** `verify.py` prints PASS for everything on a fresh clone
