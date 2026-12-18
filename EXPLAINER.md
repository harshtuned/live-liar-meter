# How the Live Liar Meter works

Two pages in plain English, then 15 questions an interviewer might ask. The results are in [README.md](README.md).

## The idea in one paragraph

Every player starts with the same chance of being a werewolf, about 25%. The program reads the transcript one line at a time. For each line it asks: do wolves say things like this more often than other players do? If so, the speaker's chance goes up a little. If not, it goes down a little. At the end, we check whether the real wolves finished higher than the others.

## 1. Turning a line into numbers: TF-IDF

A model needs numbers, not words. TF-IDF gives every line one number per word and per pair of neighbouring words.

- **TF (term frequency):** a word that appears in the line gets a higher number.
- **IDF (inverse document frequency):** a word that appears in almost every line, like "the", is scaled down. A rarer word, like "robber", counts for more.

So "I was the seer" becomes a long list of mostly zeros, with values for "i", "was", "the", "seer", "i was", "was the" and "the seer". Player names are replaced by `PLAYER` first, so the model cannot learn that a certain person is often a wolf. Code: `make_vectorizer` in [src/model.py](src/model.py).

## 2. Turning numbers into a chance: logistic regression

Logistic regression learns one weight per word. A positive weight means wolves say it more; a negative one means they say it less. To score a line, it multiplies each word's number by its weight, adds them up, and squeezes the total into a chance between 0% and 100%.

You can read the weights directly. "me", "did you" and "werewolf" lean towards wolves. "say", "i know" and "villager" lean away. They are all small, which is the first hint that the signal is weak. Code: `fit_line_classifier` in [src/model.py](src/model.py).

## 3. Adding up the evidence: Bayes updating

Bayes' rule says how a belief should change when evidence arrives. It is simplest with **odds**. A 20% chance is odds of 1 to 4. If wolves say a line twice as often as others, the odds double to 2 to 4, which is a 33.3% chance.

Working with the **logarithm** of the odds turns that multiplying into adding, so each line just adds or subtracts a bit:

`new belief = old belief + alpha × (what the line says − what an average line says)`

**Why alpha?** Plain Bayes assumes every line is separate evidence. Lines in one conversation are not: people repeat themselves and stay on one topic. Twenty lines that are each only 1.2 times as wolf-like would take a player from 20% to 90.6%. With alpha at 0.3 they reach 42.7%, which is more sensible. The best alpha is found on the training games. Here it came out between 0.001 and 0.178, so the program learned to trust single lines very little. Code: `run_game` in [src/belief.py](src/belief.py).

## 4. Scoring it: within-game AUROC

Take one wolf and one non-wolf from the same game. Did the wolf get the higher chance? Do this for every such pair, then average over games. 0.50 is a coin flip and 1.00 is perfect.

Comparing only *within* a game matters. Otherwise a model could score well just by noticing that some games have more wolves than others. Code: `game_auroc` in [src/metrics.py](src/metrics.py).

**Error bars.** With only 163 usable games, luck matters. The bootstrap redraws the 66 recordings at random 2,000 times, with repeats, and scores each redraw. The middle 95% of those scores is the confidence interval. Whole recordings are redrawn because games in one recording share the same people.

**Fair testing.** The games are split into five groups. Each group is scored by a model trained on the other four. A recording is never split across groups, so the model is never tested on a conversation from a session it learned from. Code: `make_folds` in [src/splits.py](src/splits.py).

## 5. Can you trust the percentages? Calibration

AUROC only checks the *order* of the players. Calibration checks the *numbers*: of all the players given about 25%, did about 25% turn out to be wolves? The plot is in [results/calibration.png](results/calibration.png).

The **Brier score** puts this in one number: the average squared gap between the chance given and what happened (1 for a wolf, 0 for not). Giving everyone the average wolf rate scores 0.191. The word model scores 0.190, so its percentages are honest but tell you almost nothing new.

## What came out

| | Within-game AUROC [95% CI] |
|---|---|
| Random guess | 0.499 [0.497, 0.501] |
| Counting how much each player talks | 0.566 [0.518, 0.611] |
| The word model | 0.566 [0.511, 0.622] |
| Human votes | 0.591 [0.531, 0.645] |

Words carry a faint signal, no better than simply counting who talks less. On the 93 games where the comparison is fair, humans score 0.669 [0.580, 0.746] and the word model 0.536 [0.478, 0.589].

---

## 15 likely interview questions

**1. What did you build, and did it work?**
A program that reads a werewolf game line by line and updates each player's chance of being a wolf. It works a little: 0.566 against 0.50 for chance. It does not beat counting how much people talk, so it missed the goal I set at the start. Full table: [results/scoreboard.md](results/scoreboard.md).

**2. Why report a weak result?**
Because the question was whether words alone are enough, and "barely" is a real answer. The success bar was written in [SPEC.md](SPEC.md) before there were any results, so I could not move it afterwards.

**3. Why split by recording and not by game?**
The same people play several games in one recording. If one of their games were in training and another in testing, the model could recognise the people and not the lying. 27 of the 66 recordings are spread over more than one of the dataset's official splits, so I did not use those. See `make_folds` in [src/splits.py](src/splits.py).

**4. Why cross-validation and not one test set?**
One test set would hold about 35 games, and the error bar would be about ±0.12. That cannot tell 0.60 from a coin flip. Cross-validation uses every game as a test game once, which cuts it to about ±0.05. The reasoning is in [SPEC.md](SPEC.md).

**5. Why AUROC and not accuracy?**
Only about a quarter of players are wolves, so a program that always says "not a wolf" would be about 74% accurate and useless. AUROC asks whether wolves are ranked above the others. See `game_auroc` in [src/metrics.py](src/metrics.py).

**6. Why multiply the evidence by alpha?**
Plain Bayes treats every line as independent, which makes it far too sure after twenty lines. Alpha turns the evidence down, and it is chosen on training games only. See `tune_alpha` in [src/model.py](src/model.py) and the worked numbers in [tests/test_belief.py](tests/test_belief.py).

**7. Why did you not use `class_weight="balanced"`?**
It makes the model act as if half of all lines came from wolves, which pushes every probability up. The update rule compares each probability with the true wolf rate, so shifted probabilities would break it. See `fit_line_classifier` in [src/model.py](src/model.py).

**8. How did you stop the answer leaking into the text?**
Every game is cut at the vote, because players reveal their roles afterwards. Names are masked. Roles and votes are never model input. See `detect_cut`, `detect_start` and `mask_names` in [src/loader.py](src/loader.py), and the checks in [verify.py](verify.py).

**9. Did you ever find a leak or a data bug?**
Yes, two. Some nicknames were not masked ([results/name_fix.md](results/name_fix.md)). Later, the final check showed that one transcript held two games, so the model was reading an earlier game and its reveal under the wrong labels ([results/two_games_fix.md](results/two_games_fix.md)). I fixed both, ran everything again and published the old and new numbers side by side.

**10. How do you know the score is not a bug?**
I deal the wolf labels again at random inside each game and train everything from scratch. The score has to fall to about 0.50, and it does. If a model could see the answers, it would stay high. See `shuffled_auroc` in [verify.py](verify.py). [tests/test_verify.py](tests/test_verify.py) plants faults on purpose to show that the checks can fail.

**11. One experiment beats talk amount. Why not claim it?**
Experiment C's gain is +0.024, and its interval starts at +0.001. It is one of five experiments, and the more you run, the likelier one looks good by luck. It also crossed zero twice as small data errors were fixed. The five were written down before any was run: see "Phase 4 pre-registration" in [DECISIONS.md](DECISIONS.md).

**12. Why are humans better?**
They see faces, hear voices, know their own card and can ask questions. They also follow the logic: if two people claim to be the Seer, one is lying. My model only counts words, so it cannot spot a contradiction. See `vote_share` in [src/baselines.py](src/baselines.py) for how their votes are scored.

**13. Why compare with humans on only 93 games?**
Cards can move during the night. The humans vote for who is a wolf at the *end*, while my model predicts who *started* as one. Those match only when no werewolf card moved. See `subsets` in [src/evaluate.py](src/evaluate.py).

**14. Why not use BERT or a large language model?**
I started with a simple model because it runs on a laptop and I can read every weight. On single lines it is no better than guessing the average, and there are only 191 games, so a bigger model could easily memorise them. It is an optional next step in [ROADMAP.md](ROADMAP.md), and it would have to beat the same baselines on the same folds.

**15. What would you do next?**
Teach it to use claims: who said they were which role, and who contradicted whom. The worst games all fail because the model cannot tell a true claim from a false one, which you can see by running [src/worst_games.py](src/worst_games.py). More recordings with different people would help too, because the error bars are wide.
