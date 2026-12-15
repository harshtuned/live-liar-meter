# Decisions

Choices that affect results. Newest at the bottom.

| date | choice | reason |
|---|---|---|
| 2026-12-15 | Use the authors' split JSONs as the source of every line; read raw transcripts only for narrator cues and the two `Jordan` seats. | The JSONs are what the authors' code uses and already drop the app narrator. |
| 2026-12-15 | Ignore the official train/val/test split. | 27 of 66 recordings appear in more than one official split, so it mixes the same people across train and test. SPEC asks for grouped 5-fold CV anyway. |
| 2026-12-15 | Cut every game at the vote: app call ("Time is up", "Vote") for both sources; for Ego4D also a player countdown or outcome remark in the last 20 lines; then hand-check every Ego4D ending and every YouTube cut. 18 corrections in `src/cut_overrides.csv`. | Ego4D recordings continue into role reveals. Phrase rules alone cut YouTube games too early ("no one dies" in rule talk, the "Revealer" role), and missed one Ego4D vote that was 100 lines before the end. |
| 2026-12-15 | When unsure whether a line is before or after the vote, cut early. | Losing a few real lines costs little; a reveal line in the input makes the result worthless. |
| 2026-12-15 | Map `Mitch`/`Mithcell` to Mitchell and `Jus` to Justin; drop machines and unlisted people (`Matt`, `Kayla`, `Friend`, ...). | Variants are unambiguous; unlisted people have no role to score. |
| 2026-12-15 | `Jordan1` and `Jordan2` in the raw transcript map to the first and second `Jordan` seat. | The only way to tell the two players apart. Order is an assumption; it does not touch labels of other seats. |
| 2026-12-15 | Moderator seats (3) are not scored and their lines are dropped. | They do not play. |
| 2026-12-15 | Doppelganger counts as not-wolf, even if it copied a Werewolf. | SPEC decision 1: target is the start role. |
| 2026-12-15 | Mask all player names in the dataset plus nicknames with `PLAYER`, case-sensitive. `Hunter` only in games with a player called Hunter. | Project data rule; `Hunter` is also a role card. |
| 2026-12-15 | Werewolf card "moved" = set of seats holding a werewolf card differs between start and end roles. | Simple and reads only the role lists. Used to pick games for the main human comparison. |
| 2026-12-15 | Folds: recordings shuffled with seed 0, then placed largest first into the fold with the fewest games (39/38/38/38/38). | Balanced folds without splitting a recording. |
| 2026-12-15 | Bootstrap: 2,000 resamples of recordings (seed 0), shared by every method so differences are paired. | SPEC: CI by bootstrapping over recordings. |
| 2026-12-15 | Random baseline = one uniform random score per player; Brier is reported for "Prior only" (training wolf rate for everyone). | A constant has AUROC exactly 0.5 with no spread; random scores show the noise level. |
| 2026-12-15 | Talk amount = logistic regression on each player's lines and words divided by an equal share, trained on full games and applied after every line. | Normalising by an equal share makes games of different size and length comparable. |
| 2026-12-15 | Human votes: share of votes from non-wolf voters; centre votes and missing votes count as no vote. No Brier (not a probability). | SPEC human reference. |
| 2026-12-15 | Line classifier: TF-IDF word 1-2 grams with one-letter tokens, min_df 2, sublinear tf; logistic regression without class_weight. | Keeps "I"; ROADMAP forbids class_weight. |
| 2026-12-15 | C from {0.01, 0.03, 0.1, 0.3, 1} by inner 4-fold grouped CV line log loss; alpha from 61 log-spaced values in [0.001, 1] by log loss of end-of-game beliefs on inner out-of-fold lines. Grids were widened once each after the first run picked the edge. | Tuning on training folds only. Within-game AUROC does not depend on alpha in version 1 (one alpha scales every player), so alpha only affects calibration. |
| 2026-12-15 | Diagnostic "mean per line" row uses the same tuned classifier as the main row. | So the only difference is sum vs average. |
| 2026-12-15 | Random row = each game's AUROC averaged over 1000 seeds (no single draw). Every method is compared with 0.50 through its own 95% CI; "beats random/chance" is only said when the CI is above 0.50. The "minus Random" column is removed. | Owner review: one random draw (0.487) made the text model look better than chance when its CI included 0.50. |
| 2026-12-15 | Report the within-game rank correlation between each method's end score and the player's line count, and report every model on the "no werewolf card moved" games next to the human votes. | Owner review: shows how much a score is just talk amount, and gives a like-for-like human comparison. |
| 2026-12-15 | Phase 4 runs exactly the five experiments A-E below, as the owner asked, and nothing else. They were written down and committed before any Phase 4 score was computed. | Prevents picking experiments after seeing results. |

## Phase 4 pre-registration (2026-12-15, before running)

These five experiments are fixed now. No other Phase 4 experiment will be added after the scores are seen.

**Common to all five**
- *Averaged text score* of player i after line t: the mean, over i's lines among 1..t, of `logit(p_line) - logit(base_rate)`. It is 0 before i's first line. `p_line` comes from a TF-IDF + logistic regression line classifier built as in Phase 3: same vectorizer, no class_weight, C from {0.01, 0.03, 0.1, 0.3, 1} by inner 4-fold grouped out-of-fold line log loss. C is chosen separately for each experiment and each classifier.
- *Talk features*: the player's lines and words so far, each divided by an equal share (same as the talk-amount baseline).
- *Combiner*: StandardScaler + LogisticRegression (C = 1, no class_weight) on the player features. It is trained on the scored players of the training-fold games, with features at the end of each game. For training players the text features come from the inner out-of-fold line probabilities, so the combiner never sees text scores from a classifier that was trained on those same lines. For test games, the classifiers are refit on all training games and the combiner is applied after every line t, using lines 1..t only.
- Everything is fit and tuned on training folds only, on the same 5 outer folds as Phases 2-3.
- This replaces SPEC's summed log-odds update with a learned per-player combination, as the owner asked. The Phase 3 belief engine stays in the table as the SPEC model.

**The experiments**
- **A**: features = [averaged text score, line ratio, word ratio]. The line classifier reads the line's own text only.
- **B**: A, but the line classifier also reads the line's 7 persuasion tags as 0/1 features. The tags were made by humans, so B (and E) would not be available live.
- **C**: A, but the line classifier also reads the text of the 2 previous lines (any speaker, separate TF-IDF vocabulary), plus a marker token when one of those lines names the current speaker.
- **D**: A plus a 4th feature, the *averaged accused score*. A second TF-IDF + logistic regression classifier reads each (line, named player) pair, where a line names another scored player who is not the speaker. In that line the named player's name is replaced by `TARGET` and the other names by `PLAYER`. The label is whether the named player started as a wolf. Its evidence is `logit(p) - logit(target base rate)`, where the target base rate is the share of wolves among named players in the training pairs. The feature is the mean of that evidence over the lines naming the player so far (0 if never named). Only names count: "you" and "he" are not resolved.
- **E**: everything together. Both classifiers read the tags and the 2 previous lines, and the features are [averaged text score, averaged accused score, line ratio, word ratio].

**Reported for each**: within-game AUROC with 95% CI, whether the CI is above 0.50, the paired difference against talk amount with its 95% CI, and the paired difference against A (for B-E). Also: AUROC at 25/50/75%, AUROC on games where no werewolf card moved with the paired difference against human votes, Brier, and the rank correlation with line count. With tags: B and E. Without tags: A, C and D.
| 2026-12-15 | Phase 4 results are reported exactly as pre-registered, with intervals not corrected for the five comparisons. The report says so next to C, the only experiment whose interval against talk amount excludes 0 (lower end +0.001). | No correction method was pre-registered. Adding one after seeing the scores would itself be a post-hoc choice, so the caveat is stated in words instead. |
