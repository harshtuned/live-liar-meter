# Data card: Werewolf Among Us (One Night games, text only)

Source: [`bolinlai/Werewolf-Among-Us`](https://huggingface.co/datasets/bolinlai/Werewolf-Among-Us) on Hugging Face,
Apache-2.0. Lai et al., *Werewolf Among Us: Multimodal Resources for Modeling Persuasion Behaviors in
Social Deduction Games*, Findings of ACL 2023.

Every number below is printed by `python src/data_report.py`. `results/phase_0.md` keeps the output from
Phase 0, before the two-games fix described under question 2.

## What was downloaded
`python src/download.py` fetches only text: the split JSONs, transcripts, vote files, Ego4D game
timestamps and the README (about 7 MB). Videos and the MViT video features are skipped.

The split JSONs (`Youtube/split/*.json`, `Ego4D/split/{train,val,test}.json`) are the source of truth.
They hold `playerNames`, `startRoles`, `endRoles`, `votingOutcome` and a `Dialogue` list with
`Rec_Id`, `speaker`, `timestamp`, `utterance` and `annotation` (persuasion tags). They are the raw
transcripts minus the app narrator lines. `Rec_Id` is the 1-based line number in the raw
transcript, so the two can be matched. `Ego4D/split/avalon.json` (8 Avalon games) is not loaded.

## The five Phase 0 questions

**1. How many games load, and how many have 0, 1 and 2 starting wolves?**
191 One Night games load: 151 YouTube and 40 Ego4D. They come from 66 recordings.

| starting wolves among players | games | YouTube | Ego4D |
|---|---|---|---|
| 0 | 28 | 19 | 9 |
| 1 | 105 | 83 | 22 |
| 2 | 58 | 49 | 9 |

There are 861 scored players (3 to 6 a game; median 4). 221 started as a Werewolf (25.7%) and 27 as
a Minion. 3 seats are a Moderator who does not play; they are not scored. Within-game AUROC needs a
wolf and a non-wolf in the same game, so the 28 zero-wolf games drop out of it, leaving 163.

**2. Do transcripts continue past the vote?**
Yes, sometimes. YouTube clips were trimmed by the authors at about the vote, so they end at the
app's "Time is up" or a few lines after it. Ego4D recordings often keep going into the reveal
("That's the Seer. I'm the Minion. Jess is the Werewolf.", "I started Werewolf."). One Ego4D game
(`64076f60…|Game3`) has about 100 lines of post-vote talk.

Every game is cut at the vote and everything after it is dropped. The rule is in
`src/loader.py` (`detect_cut`):
- the app calling the vote (raw transcript narrator line, narrator speaker in the JSON, or a player
  reading it aloud);
- Ego4D only: a player countdown or an outcome remark ("town wins", "bad news", "I knew it") in
  the last 20 lines.

I then read all 40 Ego4D endings and every YouTube cut by hand. 18 cut points were corrected in
`src/cut_overrides.csv`, each with a reason. Result: 340 lines dropped in 78 games. The last 15
lines of 20 random games, with the cut marked, and the cut point of every game are in
`results/endings.md`.

One transcript has the opposite problem. `ONE NIGHT ULTIMATE WEREWOLF  Retro 1|Game10` holds **two games
back to back**: a vote at line 139, the reveal ("I was a werewolf", "You got me"), then a new night at
line 280. Its roles and votes belong to the second game. `detect_start` in `src/loader.py` drops the 267
lines before that new night. It looks for the app calling a vote and later starting a night again; no
other game has that. This was found in Phase 7 and fixed there (`results/two_games_fix.md`).

**3. Does any recording appear in more than one official split?**
Yes. 27 of the 66 recordings have games in two or three of the official train/val/test splits
(full list in `results/phase_0.md`). The same people play several games in one recording, so the
official split mixes people across train and test. This project never uses the official split. It
uses 5-fold cross-validation grouped by recording (`src/splits.py`).

**4. How many lines have a speaker who is not in `playerNames`?**
100 of 24,070 dialogue lines (in 26 games):
- spelling variants of a player: `Mitch` 26, `Mithcell` 23, `Jus` 1. These are mapped back.
- machines: `Automated` 10, `Audio` 6, `Siri` 3, `Timer` 3, `Game Audio` 3, `Siri Voice` 2,
  `Twitch Alert` 1, `Voiceover` 1. Dropped, but used to find the vote.
- people who are not a listed seat: `Matt` 9 (plays in one game but has no role listed), `Kayla` 3,
  `Friend` 4, `New Speaker` 1, `Speaker 4` 1, `Speaker 5` 1, `All` 1, `Kaelan and Danieal` 1.
  Dropped.

After the fixes, 105 lines are dropped as non-player (this count also includes the Moderator seats).
One more speaker problem: the YouTube "Drinking Play Through" games list two players called
`Jordan`. The JSON cannot tell them apart, but the raw transcript names them `Jordan1` and
`Jordan2`, which are mapped to the first and second `Jordan` seat.

**5. In how many games did a werewolf card move?**
73 of 191. "Moved" means the set of seats holding a werewolf card changed overnight (Robber,
Troublemaker or Drunk). 93 games have a starting wolf and no werewolf card moved; those are the
games for the main human comparison, because there the humans' end-of-game target and ours agree.

## Processed data
`python src/loader.py` writes `data/processed/games.json` (not in Git). Per game: players, which
seats are scored, `is_wolf` (start role is Werewolf), `is_minion`, the votes, start/end roles (for
analysis only, never model input), the start and cut points, and the model lines. Per line: `rec_id`,
`speaker` (seat index), `text` with every player name and known nickname replaced by `PLAYER`,
the original text (for the demo display only), the persuasion tags and which seats the line names.

23,358 model lines remain (14 to 340 a game, median 120). 25.6% of them are spoken by a starting
wolf.

## Known limits
- `Hunter` is both a player name (Ego4D) and a role. It is masked only in games where a player is
  called Hunter, so in those games the role word is masked too.
- A Doppelganger who copies a Werewolf counts as not-wolf, because the target is the start role
  (SPEC decision 1). 6 seats started as Doppelganger.
- Votes: 818 of 864 votes point at a player; the rest are `NA` (voted the centre or did not vote).
- Some pre-vote lines are strong on their own: wolves sometimes admit "I started as a werewolf"
  (for example after being swapped). That is part of the game, not a leak, but it is why the
  results also report AUROC by share of the game read.
- Transcription is imperfect (names misspelled, several speakers merged into one line).
