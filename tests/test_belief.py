import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
import belief  # noqa: E402

BASE = 0.25  # any base rate works: only the ratio to it matters


def test_one_line_twice_as_likely_from_wolves():
    p = belief.p_line_from_ratio(2.0, BASE)
    assert belief.update(0.20, p, BASE, alpha=1.0) == pytest.approx(1 / 3, abs=5e-4)
    assert round(100 * belief.update(0.20, p, BASE, alpha=1.0), 1) == 33.3


def test_twenty_lines_at_1_2x_alpha_1():
    p = belief.p_line_from_ratio(1.2, BASE)
    b = 0.20
    for _ in range(20):
        b = belief.update(b, p, BASE, alpha=1.0)
    assert round(100 * b, 1) == 90.6


def test_twenty_lines_at_1_2x_alpha_0_3():
    p = belief.p_line_from_ratio(1.2, BASE)
    b = 0.20
    for _ in range(20):
        b = belief.update(b, p, BASE, alpha=0.3)
    assert round(100 * b, 1) == 42.7


def test_line_at_base_rate_changes_nothing():
    assert belief.update(0.37, BASE, BASE, alpha=1.0) == pytest.approx(0.37)


def test_alpha_zero_changes_nothing():
    assert belief.update(0.2, 0.9, BASE, alpha=0.0) == pytest.approx(0.2)


def test_extreme_p_line_stays_finite():
    assert np.isfinite(belief.update(0.2, 1.0, BASE, alpha=1.0))
    assert np.isfinite(belief.update(0.2, 0.0, BASE, alpha=1.0))


def test_run_game_moves_only_the_speaker():
    p_wolfish = belief.p_line_from_ratio(2.0, BASE)
    traj = belief.run_game(0.2, 3, speakers=[1, 1], p_lines=[p_wolfish, p_wolfish],
                           base_rate=BASE, alpha=1.0)
    assert traj.shape == (3, 3)
    assert np.allclose(traj[:, 0], 0.2) and np.allclose(traj[:, 2], 0.2)
    assert traj[1, 1] == pytest.approx(1 / 3, abs=5e-4)
    assert traj[2, 1] == pytest.approx(0.5, abs=5e-4)  # odds 0.25 * 2 * 2 = 1


def test_run_game_matches_repeated_update():
    rng = np.random.default_rng(0)
    p = rng.uniform(0.05, 0.95, size=30)
    spk = rng.integers(0, 4, size=30)
    traj = belief.run_game(0.3, 4, spk, p, BASE, 0.4)
    b = np.full(4, 0.3)
    for t in range(30):
        b[spk[t]] = belief.update(b[spk[t]], p[t], BASE, 0.4)
        assert np.allclose(traj[t + 1], b)


def test_row_t_uses_only_lines_up_to_t():
    rng = np.random.default_rng(1)
    p = rng.uniform(0.05, 0.95, size=20)
    spk = rng.integers(0, 4, size=20)
    full = belief.run_game(0.3, 4, spk, p, BASE, 0.5)
    for t in range(21):
        part = belief.run_game(0.3, 4, spk[:t], p[:t], BASE, 0.5)
        assert np.allclose(full[: t + 1], part)


def test_targets_move_with_target_alpha():
    p_wolfish = belief.p_line_from_ratio(2.0, BASE)
    traj = belief.run_game(0.2, 3, speakers=[0], p_lines=[BASE], base_rate=BASE, alpha=1.0,
                           targets=[[2]], p_targets=[p_wolfish], target_alpha=1.0)
    assert traj[1, 0] == pytest.approx(0.2)
    assert traj[1, 2] == pytest.approx(1 / 3, abs=5e-4)
    assert traj[1, 1] == pytest.approx(0.2)
