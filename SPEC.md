# Live Liar Meter: Spec

## Goal
Read a One Night Werewolf transcript line by line. After each line, show the probability that each player started the game as a werewolf.

**Question we are answering:** can words alone reveal the werewolf better than chance, and how close does that get to the human players' votes?

## Data
- Source: `bolinlai/Werewolf-Among-Us` on Hugging Face (Apache-2.0). Text only, no videos.
- Use: 191 One Night Werewolf games (151 YouTube, 40 Ego4D).
- Exclude: 8 Avalon games. It is a different game.

Fields used by the authors' code:

| Field | Meaning |
|---|---|
| `playerNames` | list of players |
| `startRoles`, `endRoles` | one role per player, same order as `playerNames` |
| `votingOutcome` | index of the player each person voted for, or `NA` / `N/A` |
| `Dialogue` | list of lines, each with `Rec_Id`, `speaker`, `utterance`, `annotation` |
| `Game_ID` plus `video_name` (YouTube) or `EG_ID` (Ego4D) | identifies the game and the recording it came from |

## Decisions already made
1. **Target:** `startRoles == "Werewolf"`. That player knows from the first line that they have something to hide. Minion counts as not-wolf, but report it separately because it also lies.
2. **Each player gets their own probability.** They do not have to add up to 100%. One Night puts 3 cards in the centre, so a game can have 0, 1 or 2 wolves among the players.
3. **Update rule** (all in log-odds):

   `belief_new = belief_old + alpha * (logit(p_line) - logit(base_rate))`

   - `p_line`: classifier's probability that this line came from a wolf
   - `base_rate`: share of wolf lines in the training data
   - `alpha`: between 0 and 1, tuned on training folds only. Lines in one game are not independent, so `alpha = 1` becomes overconfident fast.
4. **Version 1 only moves the speaker's own probability.** Accusations that move the target's probability come in Phase 4.

## How we score it
- **Main metric:** within-game AUROC. Take one wolf and one non-wolf from the same game: how often does the wolf score higher? Average over games that have both.
- **Also report:** Brier score, a calibration plot, and the AUROC after 25%, 50%, 75% and 100% of the lines.
- **Splits:** 5-fold cross-validation over all 191 games, grouped by recording (`video_name` / `EG_ID`). Never put the same recording in both train and test, since the same people play several games.
- **Error bars:** 95% confidence interval by bootstrapping over recordings.

Why cross-validation and not one test set: in a simulation with 4-6 players per game, about 35 test games gave error bars of roughly ±0.12 AUROC. That cannot separate 0.60 from chance. All 191 games gave about ±0.05.

## Must beat, in this order
1. Random (0.50)
2. Talk amount: number of lines and words per player
3. TF-IDF + logistic regression (this becomes the baseline for BERT)

**Human reference:** for each player, the share of votes received. Count only votes from players who did not start as wolves, because wolves already know the answer. Humans voted on who was the wolf at the *end*, and they could see faces, hear voices and use their own night info. So make the main human comparison on games where no werewolf card moved.

## Success
- **Minimum:** the confidence interval stays above 0.50, and the model beats talk amount.
- **Good:** within-game AUROC of 0.60 or more.
- **Still a valid result:** no signal, shown honestly with clean splits and error bars.

## Not in scope
Video, audio, Avalon, LLM-vs-LLM games, live microphone input, and any claim that this detects lies in real life.
