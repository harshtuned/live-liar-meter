"""Every method is fit on training folds only."""
import copy
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
import baselines  # noqa: E402
import evaluate  # noqa: E402
import loader  # noqa: E402
import splits  # noqa: E402

pytestmark = pytest.mark.skipif(
    not (loader.RAW / "Ego4D" / "split" / "train.json").exists(),
    reason="dataset not downloaded")


@pytest.fixture(scope="module")
def games():
    return loader.load_games()


def test_fit_only_sees_training_recordings(games):
    folds = splits.make_folds(games)
    seen = []

    def spy_fit(train_games, seed=0):
        seen.append({g["recording"] for g in train_games})
        return baselines.fit_prior(train_games)

    evaluate.cross_val(games, folds, spy_fit)
    assert len(seen) == splits.N_FOLDS
    for k, train_recs in enumerate(seen):
        test_recs = {g["recording"] for g, f in zip(games, folds) if f == k}
        assert train_recs.isdisjoint(test_recs)


def test_talk_direction_is_learned_from_training_labels_only(games):
    # Flip every test-fold label: the talk-amount model and its predictions
    # for the test fold must not change.
    folds = splits.make_folds(games)
    tr, te = splits.train_test_indices(folds, 0)
    flipped = copy.deepcopy(games)
    for i in te:
        flipped[i]["is_wolf"] = [1 - w for w in flipped[i]["is_wolf"]]
    a = baselines.fit_talk([games[i] for i in tr])
    b = baselines.fit_talk([flipped[i] for i in tr])
    for i in te:
        assert np.allclose(a(games[i]), b(flipped[i]))


def test_talk_direction_follows_training_labels(games):
    # Sanity check the other way round: flipping the training labels must
    # flip the learned direction, so it really comes from training data.
    folds = splits.make_folds(games)
    tr, _ = splits.train_test_indices(folds, 0)
    train = [games[i] for i in tr]
    flipped = copy.deepcopy(train)
    for g in flipped:
        g["is_wolf"] = [1 - w for w in g["is_wolf"]]
    a = baselines.fit_talk(train).model[-1].coef_[0][0]
    b = baselines.fit_talk(flipped).model[-1].coef_[0][0]
    assert np.sign(a) == -np.sign(b)


def test_phase4_rows_use_only_lines_so_far(games):
    # Experiment E reads everything (tags, previous lines, accusations). Row t
    # of a test game must not change when the lines after t are removed.
    import model
    train = [g for g in games if g["source"] == "ego4d"][:30]
    fit = model.make_fit_combined({"tags": True, "context": model.CONTEXT_LINES}, targets=True)
    predict = fit(train)
    test = next(g for g in games if g["source"] == "youtube" and len(g["lines"]) > 60
                and any(ln["mentions"] for ln in g["lines"][:40]))
    full = predict(test)
    for t in (1, 20, 40, len(test["lines"]) - 1):
        cut = dict(test, lines=test["lines"][:t])
        assert np.allclose(predict(cut)[t], full[t])


def test_target_rows_never_about_the_speaker(games):
    import model
    for g in games:
        for t, j in model.rows_of(g, "target"):
            assert j != g["lines"][t]["speaker"]
            assert g["scored"][j]
            assert "TARGET" in g["lines"][t]["target_texts"][str(j)]
