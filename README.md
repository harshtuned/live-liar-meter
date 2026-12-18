# Live Liar Meter

One Night Werewolf is a party game where a few players are secretly werewolves and lie about it. This project reads a game's transcript line by line and, after each line, gives the chance that each player started as a werewolf.

**The question:** can words alone reveal the werewolf better than chance, and how close does that get to the human players' votes?

**The answer:** only barely, and not as well as people.

- The word model ranks a wolf above a non-wolf from the same game 57% of the time. A coin flip gets 50%. Its score is 0.566, with a 95% confidence interval of [0.511, 0.622].
- Counting how much each player talks, with no words at all, scores the same: 0.566 [0.518, 0.611]. Wolves talk a little less.
- People do clearly better. In games where it is fair to compare, their votes score 0.669 [0.580, 0.746] and the word model 0.536 [0.478, 0.589].

The goal set before the project started was to beat both chance and the talk count. The word model does not beat the talk count, so it **misses that goal**.

![The demo: six players on a cork board, each with a Word meter and a Talk meter, beside the transcript](results/demo.png)

*The demo replays a real game it was not trained on. Players get made-up names, and you guess the wolf before the reveal.*

## Results

191 games from 66 recordings. Every game is scored by a model that never saw any game from the same recording.

The score is **within-game AUROC**: take one wolf and one non-wolf from the same game, and ask how often the wolf scores higher. 0.50 is chance and 1.00 is perfect. The Brier score measures how far off the probabilities are, so lower is better; giving everyone the average wolf rate scores 0.191 [0.179, 0.204].

<!-- results:start -->
| Method | Within-game AUROC [95% CI] | CI above 0.50? | Minus talk amount [95% CI] | Brier [95% CI] |
|---|---|---|---|---|
| Random guess | 0.499 [0.497, 0.501] | no | - | n/a |
| **Talk amount** (lines and words per player) | 0.566 [0.518, 0.611] | yes | - | 0.190 [0.178, 0.203] |
| **Word meter** (TF-IDF + logistic regression) | 0.566 [0.511, 0.622] | yes | -0.000 [-0.063, +0.070] | 0.190 [0.179, 0.203] |
| Human votes (they also saw faces and heard voices) | 0.591 [0.531, 0.645] | yes | - | n/a |
| A: averaged text + talk | 0.583 [0.540, 0.626] | yes | +0.017 [-0.001, +0.034] | 0.190 [0.178, 0.202] |
| B: A + persuasion tags | 0.568 [0.520, 0.612] | yes | +0.002 [-0.012, +0.016] | 0.190 [0.178, 0.203] |
| C: A + previous 2 lines | 0.590 [0.541, 0.638] | yes | +0.024 [+0.001, +0.046] | 0.189 [0.178, 0.202] |
| D: A + accusations | 0.577 [0.534, 0.620] | yes | +0.012 [-0.007, +0.033] | 0.189 [0.178, 0.202] |
| E: everything | 0.573 [0.532, 0.612] | yes | +0.007 [-0.013, +0.029] | 0.190 [0.178, 0.202] |
<!-- results:end -->

Rows A to E are five experiments written down before any of them was run. They add talk amount, human-made persuasion tags, the previous two lines, and accusations to the word model.

None of them is a reliable gain over talk amount. C's interval clears zero by 0.001, but it is one of five comparisons, and it has already crossed zero twice as two small data errors were fixed. I treat it as noise.

### Against the human players

Players vote for who holds a werewolf card at the *end* of the game, and cards can be swapped during the night. So the fair comparison uses only the 93 games where no werewolf card moved.

<!-- humans:start -->
| Method | Within-game AUROC [95% CI] | Minus human votes [95% CI] |
|---|---|---|
| Talk amount | 0.536 [0.464, 0.609] | -0.134 [-0.244, -0.016] |
| Word meter | 0.536 [0.478, 0.589] | -0.134 [-0.233, -0.029] |
| Human votes | 0.669 [0.580, 0.746] | - |
<!-- humans:end -->

### Does it get better as the game goes on?

Slightly. There is no jump at the end, which would have suggested that role reveals were left in the text.

![Within-game AUROC after 25, 50, 75 and 100 percent of the game, with confidence bands](results/auroc_by_fraction.png)

## Three games it got badly wrong

These are the three games where the wolves ended furthest *below* everyone else on the Word meter. You can open them by case number in the demo.

<!-- worst:start -->
| Demo case | Word meter: who started as a wolf | Word meter: everyone else | Lines spoken by the wolves | Votes for a wolf |
|---|---|---|---|---|
| 126 | Mirela 22.8% | Hollis 27.0%, Bram 26.1%, Junie 23.6% | 32 of 103 | 2 of 4 |
| 53 | Bram 24.2% | Junie 26.5%, Tamsin 26.3%, Hollis 25.9% | 20 of 86 | 1 of 4 |
| 141 | Bram 22.8% | Hollis 26.7%, Osk 24.3%, Junie 24.2%, Mirela 23.9% | 41 of 149 | 1 of 5 |
<!-- worst:end -->

- **Case 126: a confident lie reads as innocent.** Mirela, the wolf, claimed to be the Seer: "I was the seer and I can verify one of their stories." The model has no idea that this was false. It only sees words that villagers use more. Hollis, a villager, rose to the top for accusing people, because "I think" and "werewolf" lean towards wolves.
- **Case 53: the wolf said "Villager?" and the model agreed.** "Villager" is one of the strongest non-wolf words, probably because it is usually true when someone says it. Here it was a lie. Junie, who was not a wolf, went up for saying "okay" and "really". The humans missed this one too: three of four voted for Hollis.
- **Case 141: the wolf talked the most.** Bram claimed to be the Hunter and spoke 41 of 149 lines. That beat the Talk meter as well, which expects wolves to be quiet. Four of five players voted for Osk, the Tanner, whose goal is to get voted out.

All three have the same cause: the model counts words. It cannot tell a true claim from a false one, and it never compares what two players say.

The gaps look small because the meter barely moves. In 108 of 191 games no player gets more than 1 point away from the starting value.

## Limits

- **The signal is weak and fragile.** Fixing one mislabelled transcript out of 191 moved the word model from just touching chance to just clearing it ([details](results/two_games_fix.md)).
- **Few groups of people.** Many recordings feature the same YouTube group, so some of what the model learns may be their habits.
- **Humans had more to go on.** They could see faces, hear voices and use what they learned in the night. This model only reads text.
- **Two of the experiments could not run live.** B and E use tags that people added by hand.
- **The vote cut was partly done by hand.** Everything after the vote is removed so the answer cannot leak, and 18 of the 191 cut points were corrected by reading the transcript.
- **This is a party game, not a lie detector.** Nothing here says anything about spotting lies in real life.

## Run it

You need Python 3.11. Everything runs on a laptop without a graphics card.

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python verify.py
```

On macOS or Linux, the second line is `source .venv/bin/activate`.

`verify.py` downloads the text data (about 7 MB, no videos), retrains every model, and prints PASS or FAIL for six checks, including that the numbers on this page can be reproduced. It takes about 10 minutes.

To play with the demo after that, double-click `app/index.html`.

| Command | What it does |
|---|---|
| `python src/evaluate.py` | Runs every method and writes `results/scoreboard.md` |
| `python src/model.py` | Shows the settings of each fold and the most wolf-like words |
| `python src/worst_games.py` | Shows what misled the model in the three games above |
| `python src/readme_tables.py` | Rewrites the tables on this page from the results |
| `python src/export_app.py` | Rebuilds the demo's data |

## Where things are

| File | What is in it |
|---|---|
| [EXPLAINER.md](EXPLAINER.md) | How it works in plain English, plus 15 interview questions |
| [SPEC.md](SPEC.md) | The goal, the update rule and how it is scored, fixed at the start |
| [DATA_CARD.md](DATA_CARD.md) | What is in the data and how it was cleaned |
| [DECISIONS.md](DECISIONS.md) | Every choice that affects the results, with dates and reasons |
| [results/](results/) | The full scoreboard, plots and a report for each phase |
| [src/](src/), [tests/](tests/), [app/](app/) | The code, its tests and the demo page |

## Credit

The data is **Werewolf Among Us** by Bolin Lai, Hongxin Zhang, Miao Liu, Aryan Pariani, Fiona Ryan, Wenqi Jia, Shirley Anugrah Hayati, James M. Rehg and Diyi Yang, published in Findings of ACL 2023 ([paper](https://aclanthology.org/2023.findings-acl.411.pdf), [dataset](https://huggingface.co/datasets/bolinlai/Werewolf-Among-Us), Apache-2.0). The dataset is not included here; `verify.py` downloads it.

```bibtex
@inproceedings{lai2023werewolf,
  title={Werewolf among us: Multimodal resources for modeling persuasion behaviors in social deduction games},
  author={Lai, Bolin and Zhang, Hongxin and Liu, Miao and Pariani, Aryan and Ryan, Fiona and Jia, Wenqi and Hayati, Shirley Anugrah and Rehg, James and Yang, Diyi},
  booktitle={Findings of the Association for Computational Linguistics: ACL 2023},
  pages={6570--6588},
  year={2023}
}
```

The demo's fonts have their own licences, listed in [app/fonts/LICENSES.md](app/fonts/LICENSES.md).
