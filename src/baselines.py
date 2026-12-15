"""Baselines every model must beat: random, prior only, talk amount, and the
human reference (votes). Each `fit_*` takes training games and returns a
function game -> trajectory of shape (n_lines + 1, n_players)."""
import zlib

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler


def wolf_rate(games):
    """Share of scored players who start as a wolf: the prior for everyone."""
    y = [w for g in games for w, s in zip(g["is_wolf"], g["scored"]) if s]
    return float(np.mean(y))


def fit_random(train_games, seed=0):
    """A random score per player, fixed for the whole game."""
    def predict(game):
        rng = np.random.default_rng([seed, zlib.crc32(game["game_id"].encode())])
        n = len(game["players"])
        return np.tile(rng.uniform(size=n), (len(game["lines"]) + 1, 1))
    return predict


def fit_prior(train_games, seed=0):
    """Everyone gets the training wolf rate. Gives the Brier score of knowing
    nothing; within-game AUROC is exactly 0.5 because every pair ties."""
    p = wolf_rate(train_games)

    def predict(game):
        return np.full((len(game["lines"]) + 1, len(game["players"])), p)
    return predict


def talk_features(game):
    """Per line t and player: lines and words spoken so far, each divided by
    what an equal share would be (1.0 = average talker)."""
    n = len(game["players"])
    T = len(game["lines"])
    lines = np.zeros((T + 1, n))
    words = np.zeros((T + 1, n))
    for t, ln in enumerate(game["lines"], 1):
        lines[t] = lines[t - 1]
        words[t] = words[t - 1]
        lines[t, ln["speaker"]] += 1
        words[t, ln["speaker"]] += len(ln["text"].split())
    tot_l = lines.sum(1, keepdims=True)
    tot_w = words.sum(1, keepdims=True)
    with np.errstate(invalid="ignore", divide="ignore"):
        rl = np.where(tot_l > 0, lines * n / tot_l, 1.0)
        rw = np.where(tot_w > 0, words * n / tot_w, 1.0)
    return np.stack([rl, rw], axis=-1)  # (T + 1, n, 2)


def fit_talk(train_games, seed=0):
    """Logistic regression on how much each player talked (lines and words,
    relative to the game average). Trained on full games, applied after every
    line of the test game."""
    X, y = [], []
    for g in train_games:
        f = talk_features(g)[-1]
        for i, s in enumerate(g["scored"]):
            if s:
                X.append(f[i])
                y.append(g["is_wolf"][i])
    clf = make_pipeline(StandardScaler(), LogisticRegression(C=1.0))
    clf.fit(np.array(X), np.array(y))

    def predict(game):
        f = talk_features(game)
        T1, n, d = f.shape
        return clf.predict_proba(f.reshape(-1, d))[:, 1].reshape(T1, n)
    predict.model = clf
    return predict


def vote_share(game):
    """Share of votes each player got from voters who did not start as a
    wolf (wolves already know the answer). Votes for the centre or missing
    votes count as no vote for anyone."""
    n = len(game["players"])
    voters = [i for i in range(n) if game["scored"][i] and not game["is_wolf"][i]]
    got = np.zeros(n)
    for i in voters:
        v = game["votes"][i]
        if v is not None:
            got[v] += 1
    return got / max(len(voters), 1)


def fit_humans(train_games, seed=0):
    """Human reference. Votes happen at the end, so the same value is used
    for every row; only the 100% column is meaningful."""
    def predict(game):
        return np.tile(vote_share(game), (len(game["lines"]) + 1, 1))
    return predict
