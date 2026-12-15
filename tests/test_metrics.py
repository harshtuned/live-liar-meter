import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
import metrics  # noqa: E402


def test_game_auroc_perfect_and_reversed():
    assert metrics.game_auroc([0.9, 0.1, 0.2], [1, 0, 0]) == 1.0
    assert metrics.game_auroc([0.0, 0.1, 0.2], [1, 0, 0]) == 0.0


def test_game_auroc_counts_ties_as_half():
    assert metrics.game_auroc([0.5, 0.5, 0.5], [1, 0, 0]) == 0.5
    # wolf beats one, ties one: (1 + 0.5) / 2
    assert metrics.game_auroc([0.5, 0.1, 0.5], [1, 0, 0]) == 0.75


def test_game_auroc_two_wolves():
    # pairs: (0.9>0.1) (0.9>0.5) (0.3>0.1) (0.3<0.5) -> 3/4
    assert metrics.game_auroc([0.9, 0.3, 0.1, 0.5], [1, 1, 0, 0]) == 0.75


def test_game_auroc_needs_both_classes():
    assert metrics.game_auroc([0.2, 0.3], [0, 0]) is None
    assert metrics.game_auroc([0.2, 0.3], [1, 1]) is None


def _game(gid, rec, labels):
    return {"game_id": gid, "recording": rec, "scored": [True] * len(labels),
            "is_wolf": labels}


def test_within_game_auroc_averages_games_not_pairs():
    games = [_game("a", "r1", [1, 0, 0, 0]), _game("b", "r2", [1, 0])]
    trajs = {"a": np.array([[0.9, 0.1, 0.1, 0.1]]),   # 1.0
             "b": np.array([[0.1, 0.9]])}              # 0.0
    recs = metrics.per_game_table(games, trajs)
    assert metrics.mean_auroc(recs) == 0.5


def test_unscored_seats_are_ignored():
    g = _game("a", "r1", [1, 0, 0])
    g["scored"] = [True, True, False]
    recs = metrics.per_game_table([g], {"a": np.array([[0.5, 0.1, 0.99]])})
    assert recs[0]["auroc"] == 1.0
    assert recs[0]["n"] == 2


def test_brier():
    games = [_game("a", "r1", [1, 0])]
    recs = metrics.per_game_table(games, {"a": np.array([[0.8, 0.4]])})
    assert metrics.brier(recs) == pytest.approx((0.2 ** 2 + 0.4 ** 2) / 2)


def test_fraction_picks_the_right_row():
    assert metrics.row_at_fraction(8, 0.25) == 2
    assert metrics.row_at_fraction(10, 0.25) == 3  # rounds up: lines 1..3
    assert metrics.row_at_fraction(10, 1.0) == 10
    games = [_game("a", "r1", [1, 0])]
    traj = np.array([[0.5, 0.5], [0.1, 0.9], [0.9, 0.1]])
    assert metrics.mean_auroc(metrics.per_game_table(games, {"a": traj}, frac=0.5)) == 0.0
    assert metrics.mean_auroc(metrics.per_game_table(games, {"a": traj}, frac=1.0)) == 1.0


def test_bootstrap_ci_contains_point_and_is_deterministic():
    rng = np.random.default_rng(0)
    games, trajs = [], {}
    for k in range(40):
        labels = [1, 0, 0, 0]
        games.append(_game(f"g{k}", f"r{k // 2}", labels))
        trajs[f"g{k}"] = rng.uniform(size=(1, 4))
    recs = metrics.per_game_table(games, trajs)
    a = metrics.bootstrap(recs)
    b = metrics.bootstrap(recs)
    assert a["auroc_ci"] == b["auroc_ci"]
    assert a["auroc_ci"][0] <= a["auroc"] <= a["auroc_ci"][1]
    assert a["brier_ci"][0] <= a["brier"] <= a["brier_ci"][1]


def test_bootstrap_resamples_recordings_not_games():
    # Two recordings, one perfect, one reversed. Every resample draws whole
    # recordings, so the mean AUROC can only be 0, 2/3 or 1.
    games = [_game("a1", "r1", [1, 0]), _game("a2", "r1", [1, 0]),
             _game("b1", "r2", [1, 0])]
    trajs = {"a1": np.array([[0.9, 0.1]]), "a2": np.array([[0.9, 0.1]]),
             "b1": np.array([[0.1, 0.9]])}
    b = metrics.bootstrap(metrics.per_game_table(games, trajs))
    vals = set(np.round(b["auroc_boot"], 6))
    assert vals <= {0.0, round(2 / 3, 6), 1.0}


def test_calibration_bins():
    bins = metrics.calibration_bins([0.05, 0.05, 0.95, 0.95], [0, 0, 1, 1], n_bins=10)
    assert bins == [(0.05, 0.0, 2), (0.95, 1.0, 2)]
