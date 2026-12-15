"""The liar meter: a line classifier (TF-IDF + logistic regression) fed into
the belief engine.

    python src/model.py     # per-fold settings and the top wolf words

Everything is fit on training folds only: the TF-IDF vocabulary, C, the base
rate, the prior and alpha. C and alpha are chosen with an inner grouped CV
inside the training folds, so the lines used to tune alpha were scored by a
classifier that had not seen them.

A "view" says what the line classifier reads (Phase 4 adds to it):
  own      the line's own text (always on)
  tags     the human persuasion tags of the line
  context  the text of the previous `context` lines
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression

sys.path.insert(0, str(Path(__file__).resolve().parent))
import baselines  # noqa: E402
import belief  # noqa: E402
import splits  # noqa: E402

C_GRID = (0.01, 0.03, 0.1, 0.3, 1.0)
ALPHA_GRID = tuple(np.round(np.geomspace(0.001, 1.0, 61), 5))
INNER_FOLDS = 4
TAGS = ("Identity Declaration", "Accusation", "Interrogation", "Call for Action",
        "Defense", "Evidence", "No Strategy")
BASE_VIEW = {"tags": False, "context": 0}


def view_key(view):
    return tuple(sorted(view.items()))


def make_vectorizer():
    # Keep one-letter tokens: "I" is one of the most studied words in
    # deception research and the default pattern drops it.
    return TfidfVectorizer(lowercase=True, token_pattern=r"(?u)\b\w+\b",
                           ngram_range=(1, 2), min_df=2, sublinear_tf=True)


def context_text(game, t, k):
    """Text of the k lines before line t (never line t or later). A marker
    says when one of them names the current speaker."""
    parts = []
    spk = game["lines"][t]["speaker"]
    for s in range(max(0, t - k), t):
        prev = game["lines"][s]
        parts.append(prev["text"])
        if spk in prev["mentions"]:
            parts.append("speakernamedbefore")
    return " ".join(parts)


def line_frame(games, view):
    """One row per line: own text, context text and tag flags."""
    rows = []
    for g in games:
        for t, ln in enumerate(g["lines"]):
            row = {"text": ln["text"]}
            if view["context"]:
                row["ctx"] = context_text(g, t, view["context"])
            if view["tags"]:
                for i, tag in enumerate(TAGS):
                    row[f"tag{i}"] = float(tag in ln["annotation"])
            rows.append(row)
    return pd.DataFrame(rows)


class LineFeatures:
    """Turns lines into a feature matrix; fit on training games only."""

    def __init__(self, view):
        self.view = dict(BASE_VIEW, **view)
        parts = [("own", make_vectorizer(), "text")]
        if self.view["context"]:
            parts.append(("ctx", make_vectorizer(), "ctx"))
        if self.view["tags"]:
            parts.append(("tags", "passthrough", [f"tag{i}" for i in range(len(TAGS))]))
        self.ct = ColumnTransformer(parts, sparse_threshold=1.0)

    @property
    def own(self):
        return self.ct.named_transformers_["own"]

    def fit_transform(self, games):
        return self.ct.fit_transform(line_frame(games, self.view))

    def transform(self, games):
        return self.ct.transform(line_frame(games, self.view))


def line_labels(games):
    return np.array([g["is_wolf"][ln["speaker"]] for g in games for ln in g["lines"]])


def fit_line_classifier(games, C, view=None):
    """P(line was said by a starting wolf). No class_weight: the output must
    stay a real probability so that logit(p_line) - logit(base_rate) is a
    likelihood ratio (ROADMAP Phase 3)."""
    feats = LineFeatures(view or {})
    X = feats.fit_transform(games)
    clf = LogisticRegression(C=C, max_iter=3000)
    clf.fit(X, line_labels(games))
    return feats, clf


def predict_lines(feats, clf, game):
    if not game["lines"]:
        return np.array([])
    return clf.predict_proba(feats.transform([game]))[:, 1]


def log_loss(p, y):
    p = np.clip(np.asarray(p, dtype=float), 1e-6, 1 - 1e-6)
    y = np.asarray(y, dtype=float)
    return float(-np.mean(y * np.log(p) + (1 - y) * np.log(1 - p)))


def evidence_sums(game, p_lines, base_rate):
    """Sum of each player's own-line evidence over the whole game. The final
    log-odds are prior + alpha * this, so alpha can be tuned without
    re-running the game for every grid value."""
    s = np.zeros(len(game["players"]))
    ev = belief.line_evidence(p_lines, base_rate) if len(p_lines) else []
    for ln, e in zip(game["lines"], ev):
        s[ln["speaker"]] += e
    return s


def tune_alpha(games, sums_by_game, prior, grid=ALPHA_GRID):
    """alpha with the lowest log loss of end-of-game beliefs."""
    S, y = [], []
    for g in games:
        s = sums_by_game[g["game_id"]]
        for i, sc in enumerate(g["scored"]):
            if sc:
                S.append(s[i])
                y.append(g["is_wolf"][i])
    S = np.array(S)
    y = np.array(y)
    losses = [log_loss(belief.sigmoid(belief.logit(prior) + a * S), y) for a in grid]
    return float(grid[int(np.argmin(losses))])


_CACHE = {}


def tuned_line_model(train_games, view=None):
    """Inner CV picks C by out-of-fold line log loss; returns the classifier
    refit on all training games plus the out-of-fold line probabilities for
    the chosen C (needed to tune alpha honestly). Cached because several
    methods share it."""
    view = dict(BASE_VIEW, **(view or {}))
    key = (view_key(view), tuple(sorted(g["game_id"] for g in train_games)))
    if key in _CACHE:
        return _CACHE[key]
    folds = splits.inner_folds(train_games, n_folds=INNER_FOLDS)
    oof = {C: {} for C in C_GRID}
    for k in range(INNER_FOLDS):
        tr, te = splits.train_test_indices(folds, k)
        for C in C_GRID:
            feats, clf = fit_line_classifier([train_games[i] for i in tr], C, view)
            for i in te:
                oof[C][train_games[i]["game_id"]] = predict_lines(feats, clf, train_games[i])
    y = line_labels(train_games)
    losses = {C: log_loss(np.concatenate([oof[C][g["game_id"]] for g in train_games]), y)
              for C in C_GRID}
    C = min(losses, key=losses.get)
    feats, clf = fit_line_classifier(train_games, C, view)
    out = {"feats": feats, "clf": clf, "C": C, "losses": losses, "oof": oof[C],
           "base_rate": float(y.mean()), "prior": baselines.wolf_rate(train_games),
           "const_loss": log_loss(np.full(len(y), y.mean()), y)}
    _CACHE[key] = out
    return out


def make_fit_belief(view=None):
    """Version 1 liar meter: only the speaker's probability moves."""
    def fit(train_games, seed=0):
        m = tuned_line_model(train_games, view)
        sums = {g["game_id"]: evidence_sums(g, m["oof"][g["game_id"]], m["base_rate"])
                for g in train_games}
        alpha = tune_alpha(train_games, sums, m["prior"])

        def predict(game):
            p = predict_lines(m["feats"], m["clf"], game)
            return belief.run_game(m["prior"], len(game["players"]),
                                   [ln["speaker"] for ln in game["lines"]], p,
                                   m["base_rate"], alpha)
        predict.info = {"C": m["C"], "alpha": alpha, "base_rate": m["base_rate"],
                        "prior": m["prior"], "line_log_loss": m["losses"],
                        "const_log_loss": m["const_loss"]}
        predict.model = m
        return predict
    return fit


def make_fit_mean(view=None):
    """Diagnostic only: average evidence per line instead of the sum. The
    mean ignores how much a player talked, so it shows whether the words
    carry signal of their own. Same classifier as the main method. Not a
    probability."""
    def fit(train_games, seed=0):
        m = tuned_line_model(train_games, view)

        def predict(game):
            n = len(game["players"])
            ev = belief.line_evidence(predict_lines(m["feats"], m["clf"], game), m["base_rate"])
            out = np.zeros((len(game["lines"]) + 1, n))
            s = np.zeros(n)
            c = np.zeros(n)
            for t, ln in enumerate(game["lines"]):
                s[ln["speaker"]] += ev[t]
                c[ln["speaker"]] += 1
                out[t + 1] = np.where(c > 0, s / np.maximum(c, 1), 0.0)
            return out
        return predict
    return fit


fit_tfidf = make_fit_belief()
MAIN = "TF-IDF + LR"

# (name, fit, outputs probabilities?, meaningful before the end?)
METHODS = [
    (MAIN, fit_tfidf, True, True),
    ("TF-IDF + LR, mean per line (diagnostic)", make_fit_mean(), False, True),
]


def top_words(feats, clf, k=20):
    names = np.array(feats.own.get_feature_names_out())
    coef = clf.coef_[0][: len(names)]
    order = np.argsort(coef)
    return (list(zip(names[order[::-1][:k]], coef[order[::-1][:k]])),
            list(zip(names[order[:k]], coef[order[:k]])))


def main():
    import loader
    games = loader.load_games()
    folds = splits.make_folds(games)
    print("Per-fold settings (chosen on training folds only):")
    fold_tops, chosen = [], []
    for k in range(splits.N_FOLDS):
        tr, _ = splits.train_test_indices(folds, k)
        pred = fit_tfidf([games[i] for i in tr])
        info = pred.info
        print(f"  fold {k}: C={info['C']} alpha={info['alpha']} base_rate={info['base_rate']:.3f} "
              f"prior={info['prior']:.3f} inner line log loss "
              + ", ".join(f"C={c}: {v:.4f}" for c, v in info["line_log_loss"].items())
              + f" (constant: {info['const_log_loss']:.4f})")
        fold_tops.append({w for w, _ in top_words(pred.model["feats"], pred.model["clf"])[0]})
        chosen.append(info["C"])
    # For reading only: refit on all games with the C most folds chose.
    C = max(set(chosen), key=chosen.count)
    feats, clf = fit_line_classifier(games, C)
    wolf, village = top_words(feats, clf)
    print(f"\nTop 20 wolf n-grams (model fit on all games, C={C}, for reading only):")
    for w, c in wolf:
        print(f"  {w:<22} {c:+.3f}   in the top 20 of {sum(w in s for s in fold_tops)}/5 fold models")
    print("\nTop 20 non-wolf n-grams:")
    for w, c in village:
        print(f"  {w:<22} {c:+.3f}")


if __name__ == "__main__":
    main()
