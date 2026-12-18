"""verify.py must be able to fail. Each test plants a fault and checks that the
matching check reports it. They use small made-up games, so no dataset is
needed."""
import json
import random
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src"))
import evaluate  # noqa: E402
import metrics  # noqa: E402
import model  # noqa: E402
import readme_tables  # noqa: E402
import splits  # noqa: E402
import verify  # noqa: E402

WORDS = "card night seat table claim seer robber swap trust point quiet loud".split()


def fake_games(n=60, same_video=False):
    rng = random.Random(0)
    games = []
    for k in range(n):
        wolf = [1, 0, 0, 0]
        rng.shuffle(wolf)
        lines = [{"speaker": t % 4, "text": " ".join(rng.choices(WORDS, k=6)), "mentions": [],
                  "raw_text": f"game {k} line {t} " + " ".join(rng.choices(WORDS, k=8))} for t in range(16)]
        games.append({"game_id": f"g{k}", "recording": f"r{k // 2}", "players": list("abcd"),
                      "scored": [True] * 4, "is_wolf": wolf, "lines": lines, "end_roles": ["x"] * 4})
    if same_video:
        games[-1]["lines"] = games[0]["lines"]
    return games


def test_shuffle_keeps_the_number_of_wolves_and_hides_the_answers():
    games = fake_games()
    out = verify.shuffle_labels(games, seed=1)
    assert [sum(g["is_wolf"]) for g in out] == [1] * len(games)
    assert any(a["is_wolf"] != b["is_wolf"] for a, b in zip(games, out))
    assert all("end_roles" not in g for g in out)
    assert all("end_roles" in g for g in games)  # the originals are untouched


def test_shuffle_check_catches_a_model_that_reads_the_labels():
    def cheat(train_games, seed=0):
        return lambda g: np.tile(np.array(g["is_wolf"], dtype=float), (len(g["lines"]) + 1, 1))
    games = verify.shuffle_labels(fake_games(), seed=0)
    auc = metrics.mean_auroc(metrics.per_game_table(
        games, evaluate.cross_val(games, splits.make_folds(games), cheat)))
    problems, _ = verify.check_shuffled([{name: auc for name in verify.SHUFFLE_METHODS}])
    assert auc == 1.0 and len(problems) == len(verify.SHUFFLE_METHODS)


def test_shuffle_check_catches_training_on_the_test_games():
    # The word model fit on every game, test games included, remembers the
    # shuffled labels of the lines it is scored on.
    games = verify.shuffle_labels(fake_games(), seed=0)
    feats, clf = model.fit_line_classifier(games, C=100.0)
    trajs = {}
    for g in games:
        p = model.predict_lines(feats, clf, g)
        score = [np.mean([p[t] for t, ln in enumerate(g["lines"]) if ln["speaker"] == s]) for s in range(4)]
        trajs[g["game_id"]] = np.array([score])
    auc = metrics.mean_auroc(metrics.per_game_table(games, trajs))
    problems, _ = verify.check_shuffled([{name: auc for name in verify.SHUFFLE_METHODS}])
    assert auc > 0.6 and problems


def test_shuffled_labels_never_reuse_a_cached_model():
    games = fake_games(24)
    a = model.tuned_line_model(verify.shuffle_labels(games, 0))
    b = model.tuned_line_model(verify.shuffle_labels(games, 1))
    assert a is not b
    assert not np.array_equal(a["clf"].coef_, b["clf"].coef_)


def test_shuffle_check_accepts_chance():
    problems, _ = verify.check_shuffled([{name: 0.49 for name in verify.SHUFFLE_METHODS},
                                         {name: 0.515 for name in verify.SHUFFLE_METHODS}])
    assert problems == []


def test_fold_check_catches_a_recording_in_train_and_test(monkeypatch):
    games = fake_games()
    assert verify.check_folds(games)[0] == []
    # Split by single game instead of by recording.
    monkeypatch.setattr(splits, "make_folds", lambda gs, n_folds=5, seed=0: [i % n_folds for i in range(len(gs))])
    assert any("in train and test" in p for p in verify.check_folds(games)[0])


def test_fold_check_catches_the_same_video_under_two_names():
    assert any("same video twice" in p for p in verify.check_folds(fake_games(same_video=True))[0])


def fake_scores(last):
    names = [m[0] for m in evaluate.method_list()]
    return {n: {f"auroc@{f}": {"auroc": v} for f, v in ((25, 0.54), (50, 0.55), (75, 0.55), (100, last))}
            for n in names}


def test_jump_check():
    assert verify.check_no_jump(fake_scores(0.56))[0] == []
    assert verify.check_no_jump(fake_scores(0.65))[0]


def test_scores_in_finds_three_decimal_scores_only():
    text = "0.570 [0.524, 0.615], -0.015, 0.50, 33.3%, 10.555, 0.0631, v1.0.123"
    assert readme_tables.scores_in(text) == ["0.570", "0.524", "0.615", "0.015"]


def test_a_crashing_check_is_a_failure():
    def broken():
        raise ValueError("boom")
    assert verify.attempt(broken) == (["ValueError: boom"], "crashed")


def write_readme(root, table="| A | 0.570 |", sentence="It scores 0.570."):
    (root / "results").mkdir(exist_ok=True)
    (root / "results" / "scoreboard.md").write_text("A 0.570 and B 0.600\n", encoding="utf-8")
    (root / "README.md").write_text(f"{sentence}\n<!-- results:start -->\n{table}\n<!-- results:end -->\n",
                                    encoding="utf-8")


def test_readme_check_catches_numbers_the_rerun_does_not_give(tmp_path, monkeypatch):
    monkeypatch.setattr(verify, "ROOT", tmp_path)
    rerun = {"blocks": {"results": "| A | 0.570 |"}, "scoreboard": "A 0.570 and B 0.600\n"}
    write_readme(tmp_path)
    assert verify.check_readme(rerun)[0] == []
    write_readme(tmp_path, table="| A | 0.600 |")       # a changed table
    assert verify.check_readme(rerun)[0]
    write_readme(tmp_path, sentence="It scores 0.580.")  # a rounded-up claim in the text
    assert verify.check_readme(rerun)[0] == ["README quotes 0.580, which the re-run does not give"]
    write_readme(tmp_path)
    assert verify.check_readme(rerun | {"scoreboard": "A 0.570 and B 0.601\n"})[0]


def test_readme_tables_match_the_committed_scores():
    scores = json.loads((ROOT / "results" / "scores.json").read_text(encoding="utf-8"))
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    assert readme_tables.read_block(readme, "results") == readme_tables.results_table(scores)
    assert readme_tables.read_block(readme, "humans") == readme_tables.humans_table(scores)
    assert verify.check_no_jump(scores)[0] == []
