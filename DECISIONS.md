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
