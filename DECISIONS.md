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
