"""Cross-validation folds grouped by recording.

The same people play several games in one recording, so a recording is never
split across train and test. Folds are balanced by number of games.
"""
import random

N_FOLDS = 5
SEED = 0


def make_folds(games, n_folds=N_FOLDS, seed=SEED):
    """Fold index (0..n_folds-1) for each game, in the same order as `games`."""
    sizes = {}
    for g in games:
        sizes[g["recording"]] = sizes.get(g["recording"], 0) + 1
    recordings = sorted(sizes)
    random.Random(seed).shuffle(recordings)
    # Largest recordings first, each into the fold with the fewest games so far.
    # The shuffle only decides ties, which is what the seed changes.
    order = sorted(recordings, key=lambda r: -sizes[r])
    fold_size = [0] * n_folds
    fold_of = {}
    for r in order:
        k = min(range(n_folds), key=lambda i: (fold_size[i], i))
        fold_of[r] = k
        fold_size[k] += sizes[r]
    return [fold_of[g["recording"]] for g in games]


def train_test_indices(folds, k):
    train = [i for i, f in enumerate(folds) if f != k]
    test = [i for i, f in enumerate(folds) if f == k]
    return train, test


def inner_folds(games, n_folds=4, seed=SEED):
    """Folds inside a training set, for tuning on training data only."""
    return make_folds(games, n_folds=n_folds, seed=seed + 1)


def check_no_overlap(games, folds):
    """Recordings that appear in more than one fold (should be empty)."""
    seen = {}
    bad = set()
    for g, f in zip(games, folds):
        r = g["recording"]
        if r in seen and seen[r] != f:
            bad.add(r)
        seen[r] = f
    return sorted(bad)
