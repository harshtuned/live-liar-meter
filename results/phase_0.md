# Phase 0: Check the data

## What I built
- `src/download.py`: downloads the text files only (split JSONs, transcripts, vote files, Ego4D timestamps, README; about 7 MB). No videos, no video features.
- `src/loader.py`: loads the 191 One Night games from the split JSONs, fixes speaker names, finds the vote and cuts everything after it, masks player names with `PLAYER`, writes `data/processed/games.json`.
- `src/cut_overrides.csv`: 18 hand-checked cut points, each with a reason.
- `src/data_report.py`: prints every number in `DATA_CARD.md` and writes `results/endings.md`.
- `DATA_CARD.md`: answers the five Phase 0 questions with numbers.
- `results/endings.md`: last 15 lines of 20 random games with the cut marked, plus the cut point of every game.

## Commands and real output
```
$ python src/download.py
Fetching 340 files: 100%|##########| 340/340
Downloaded text files to A:\Live Liar Meter\data\raw

$ python src/data_report.py
Games loaded: 191 (151 YouTube, 40 Ego4D); Avalon skipped
Starting wolves among players per game: {0: 28, 1: 105, 2: 58}
  youtube: {0: 19, 1: 83, 2: 49}
  ego4d: {0: 9, 1: 22, 2: 9}
Scored players: 861; wolves 221 (25.7%); minions 27; moderators (not scored) 3
Players per game: {3: 8, 4: 103, 5: 55, 6: 25}
Recordings: 66; in more than one official split: 27
  0a6ef9dc-a2dc-452b-a907-d6fa2ed4cae0 -> ['test', 'val'] (2 games)
  2ba4023c-a8bf-43ad-ad5a-80ba222ce990 -> ['train', 'val'] (5 games)
  324bccd2-adff-4e9a-8ff4-03491e144ac3 -> ['train', 'val'] (5 games)
  3ba069be-60fa-47fc-bd7b-f85bf649a5bd -> ['test', 'train'] (6 games)
  62c4bc58-3776-4791-ac30-4c9ca5619503 -> ['test', 'train'] (6 games)
  698f6bbe-4347-4a06-bd5d-3482f5e4fbbe -> ['test', 'train'] (3 games)
  ONE NIGHT ULTIMATE WEREWOLF  Retro 1 -> ['test', 'train', 'val'] (10 games)
  ONE NIGHT ULTIMATE WEREWOLF  Retro 2 -> ['train', 'val'] (8 games)
  ONE NIGHT ULTIMATE WEREWOLF  Retro 3 -> ['test', 'train'] (7 games)
  ONE NIGHT ULTIMATE WEREWOLF  Retro 4 -> ['test', 'train'] (8 games)
  ONE NIGHT ULTIMATE WEREWOLF  Retro 5 -> ['train', 'val'] (8 games)
  ONE NIGHT ULTIMATE WEREWOLF 28  February 17th 2018 -> ['test', 'train'] (3 games)
  ONE NIGHT ULTIMATE WEREWOLF 30  February 17th 2018 -> ['train', 'val'] (2 games)
  ONE NIGHT ULTIMATE WEREWOLF 4  July 14th 2016 -> ['train', 'val'] (3 games)
  ONE NIGHT ULTIMATE WEREWOLF 43  October 13th 2018 -> ['test', 'train'] (3 games)
  ONE NIGHT ULTIMATE WEREWOLF 44  October 13th 2018 -> ['test', 'train'] (5 games)
  ONE NIGHT ULTIMATE WEREWOLF 64  March 23rd 2019 -> ['train', 'val'] (3 games)
  ONE NIGHT ULTIMATE WEREWOLF 7  November 6th 2016 -> ['test', 'train'] (4 games)
  ONE NIGHT ULTIMATE WEREWOLF 83  October 15th 2019 -> ['test', 'train'] (2 games)
  ONE NIGHT ULTIMATE WEREWOLF 87  November 9th 2019 -> ['test', 'train'] (2 games)
  ONE NIGHT ULTIMATE WEREWOLF 89  November 30th 2019 -> ['test', 'train'] (2 games)
  ONE NIGHT ULTIMATE WEREWOLF 9  November 6th 2016 -> ['test', 'train', 'val'] (4 games)
  Retrovision  ONE NIGHT ULTIMATE WEREWOLF  Retro 7 -> ['test', 'train', 'val'] (5 games)
  The Return of the King  ONE NIGHT ULTIMATE WEREWOLF -> ['test', 'train'] (3 games)
  Visions from 2016  ONE NIGHT ULTIMATE WEREWOLF  Retro 11 -> ['test', 'train'] (5 games)
  Way Way Back  ONE NIGHT ULTIMATE WEREWOLF  Retro 10 -> ['train', 'val'] (5 games)
  Ye Olde Times  ONE NIGHT ULTIMATE WEREWOLF  Retro 8 -> ['test', 'train'] (4 games)
Dialogue lines in split JSON: 24070; speaker not in playerNames: 100 lines in 26 games
  by speaker: {'Mitch': 26, 'Mithcell': 23, 'Automated': 10, 'Matt': 9, 'Audio': 6, 'Friend': 4, 'Siri': 3, 'Kayla': 3, 'Timer': 3, 'Game Audio': 3, 'Siri Voice': 2, 'Twitch Alert': 1, 'Jus': 1, 'Voiceover': 1, 'New Speaker': 1, 'All': 1, 'Speaker 5': 1, 'Speaker 4': 1, 'Kaelan and Danieal': 1}
Lines dropped as non-player after fixing aliases (incl. moderators): 105
Games where a werewolf card moved: 73 of 191
Games with a wolf among players and no wolf card moved: 93
Vote cut: 340 lines dropped in 78 games; 18 cut points set by hand
  cut rule used: {'auto:narrator': 103, 'auto': 57, 'manual': 18, 'auto:countdown': 7, 'auto:outcome': 6}
Model lines: 23625; per game min 14, median 121, max 382
Share of model lines spoken by a starting wolf: 0.257
Valid votes for a player: 818 of 864
Wrote results/endings.md
```

## Done when
- All five questions answered with numbers: yes, see `DATA_CARD.md`.
- `results/endings.md` marks the cut point in each of the 20 sample games: yes (16 YouTube, 4 Ego4D in the sample; every game's cut is also listed in a table at the end).
- Stop-and-rethink check: 191 usable games (threshold about 150). Cut points were found for every game: by rule for 173 and by hand for 18, after reading all 40 Ego4D endings and all YouTube cuts. So no stop.

## What went wrong / what I changed on the way
- First cut rule (outcome phrases like "dies", "reveal", "I win", "3, 2, 1" in the last 20 lines of any game) cut 26 YouTube games too early. Those phrases are often rule talk ("If no player receives more than one vote, no one dies") or a role name ("I saw a Revealer"). YouTube clips end at the vote, so for YouTube only the app's "Time is up" (and a countdown in the last 3 lines) now counts.
- Reading Ego4D endings by hand found a game (`64076f60...|Game3`) whose vote is about 100 lines before the end, with "I started Werewolf" after it. The countdown was split across three lines ("Three-", "two-", "one, vote"), so the rule missed it. I then scanned the second half of every game for strong post-vote phrases ("we lose", "how are you the werewolf", "who started werewolf", "everyone died"...). No other game had a hidden post-vote section.
- One app call was transcribed as a player line ("Mitchell: Time is up everyone. Three."). A line that starts with "Time is up" now counts as the app, whoever the speaker is.
- The two players called `Jordan` cannot be told apart in the JSON; the raw transcript has `Jordan1`/`Jordan2`.
- 27 of 66 recordings span more than one official split, so the official split is not used.
