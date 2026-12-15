import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
import splits  # noqa: E402


def fake_games():
    # 12 recordings of uneven size, like the real data (1 to 10 games each).
    sizes = [10, 8, 8, 7, 6, 5, 5, 3, 2, 2, 1, 1]
    games = []
    for r, n in enumerate(sizes):
        for k in range(n):
            games.append({"game_id": f"rec{r}|Game{k}", "recording": f"rec{r}"})
    return games


def test_no_recording_in_two_folds():
    games = fake_games()
    folds = splits.make_folds(games)
    assert splits.check_no_overlap(games, folds) == []
    for r in {g["recording"] for g in games}:
        assert len({f for g, f in zip(games, folds) if g["recording"] == r}) == 1


def test_every_game_in_exactly_one_test_fold():
    games = fake_games()
    folds = splits.make_folds(games)
    seen = []
    for k in range(splits.N_FOLDS):
        tr, te = splits.train_test_indices(folds, k)
        assert set(tr).isdisjoint(te)
        assert len(tr) + len(te) == len(games)
        seen += te
    assert sorted(seen) == list(range(len(games)))


def test_train_and_test_share_no_recording():
    games = fake_games()
    folds = splits.make_folds(games)
    for k in range(splits.N_FOLDS):
        tr, te = splits.train_test_indices(folds, k)
        assert {games[i]["recording"] for i in tr}.isdisjoint({games[i]["recording"] for i in te})


def test_folds_are_balanced_and_deterministic():
    games = fake_games()
    a = splits.make_folds(games, seed=0)
    b = splits.make_folds(games, seed=0)
    assert a == b
    sizes = [a.count(k) for k in range(splits.N_FOLDS)]
    assert max(sizes) - min(sizes) <= 10  # at most one big recording apart
    assert all(s > 0 for s in sizes)


def test_check_no_overlap_catches_a_split_recording():
    games = [{"recording": "a"}, {"recording": "a"}, {"recording": "b"}]
    assert splits.check_no_overlap(games, [0, 1, 1]) == ["a"]
