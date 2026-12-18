"""The liar meter: a line classifier (TF-IDF + logistic regression) fed into
the belief engine.

    python src/model.py     # per-fold settings and the top wolf words

Everything is fit on training folds only: the TF-IDF vocabulary, C, the base
rate, the prior and alpha. C and alpha are chosen with an inner grouped CV
inside the training folds, so the lines used to tune alpha were scored by a
classifier that had not seen them.

A "view" says what a classifier reads (Phase 4 adds to it):
  own      the line's own text (always on)
  tags     the human persuasion tags of the line
  context  the text of the previous `context` lines

A "kind" says what a classifier is about:
  line     each line, about its speaker (Phase 3)
  target   each (line, player named in it), about the named player (Phase 4)

    python src/model.py phase4   # per-fold settings of experiments A-E
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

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


def rows_of(game, kind):
    """What a classifier scores in one game, as (line index, player) pairs in
    line order. "line": every line, about its speaker. "target": every
    (line, scored player named in it who is not the speaker)."""
    if kind == "line":
        return [(t, ln["speaker"]) for t, ln in enumerate(game["lines"])]
    return [(t, j) for t, ln in enumerate(game["lines"]) for j in ln["mentions"]
            if game["scored"][j] and j != ln["speaker"]]


def line_frame(games, view, kind="line"):
    """One row per scored item: its text, context text and tag flags. For a
    target row the text has the named player as TARGET."""
    rows = []
    for g in games:
        for t, j in rows_of(g, kind):
            ln = g["lines"][t]
            row = {"text": ln["text"] if kind == "line" else ln["target_texts"][str(j)]}
            if view["context"]:
                row["ctx"] = context_text(g, t, view["context"])
            if view["tags"]:
                for i, tag in enumerate(TAGS):
                    row[f"tag{i}"] = float(tag in ln["annotation"])
            rows.append(row)
    return pd.DataFrame(rows)


class LineFeatures:
    """Turns rows into a feature matrix; fit on training games only."""

    def __init__(self, view, kind="line"):
        self.view = dict(BASE_VIEW, **view)
        self.kind = kind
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
        return self.ct.fit_transform(line_frame(games, self.view, self.kind))

    def transform(self, games):
        return self.ct.transform(line_frame(games, self.view, self.kind))


def line_labels(games, kind="line"):
    """Did the player the row is about start as a wolf?"""
    return np.array([g["is_wolf"][j] for g in games for _, j in rows_of(g, kind)])


def fit_line_classifier(games, C, view=None, kind="line"):
    """P(the player the row is about started as a wolf). No class_weight: the
    output must stay a real probability so that logit(p) - logit(base_rate)
    is a likelihood ratio (ROADMAP Phase 3)."""
    feats = LineFeatures(view or {}, kind)
    X = feats.fit_transform(games)
    clf = LogisticRegression(C=C, max_iter=3000)
    clf.fit(X, line_labels(games, kind))
    return feats, clf


def predict_lines(feats, clf, game):
    if not rows_of(game, feats.kind):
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


def tuned_line_model(train_games, view=None, kind="line"):
    """Inner CV picks C by out-of-fold log loss; returns the classifier refit
    on all training games plus the out-of-fold probabilities for the chosen C
    (needed to tune alpha or the combiner honestly). Cached because several
    methods share it. base_rate is the share of wolf rows in training."""
    view = dict(BASE_VIEW, **(view or {}))
    # The labels are part of the key: verify.py trains on shuffled labels, and
    # must never get back a model that was fit on the real ones.
    key = (kind, view_key(view), tuple(sorted((g["game_id"], tuple(g["is_wolf"])) for g in train_games)))
    if key in _CACHE:
        return _CACHE[key]
    folds = splits.inner_folds(train_games, n_folds=INNER_FOLDS)
    oof = {C: {} for C in C_GRID}
    for k in range(INNER_FOLDS):
        tr, te = splits.train_test_indices(folds, k)
        for C in C_GRID:
            feats, clf = fit_line_classifier([train_games[i] for i in tr], C, view, kind)
            for i in te:
                oof[C][train_games[i]["game_id"]] = predict_lines(feats, clf, train_games[i])
    y = line_labels(train_games, kind)
    losses = {C: log_loss(np.concatenate([oof[C][g["game_id"]] for g in train_games]), y)
              for C in C_GRID}
    C = min(losses, key=losses.get)
    feats, clf = fit_line_classifier(train_games, C, view, kind)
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


def mean_evidence(game, kind, p, base_rate):
    """Per line t and player: the mean of logit(p) - logit(base_rate) over the
    rows about that player among lines 1..t (0 before the first). A mean, not
    a sum, so it does not just grow with how much a player talks."""
    n = len(game["players"])
    out = np.zeros((len(game["lines"]) + 1, n))
    rows = rows_of(game, kind)
    ev = belief.line_evidence(np.asarray(p), base_rate) if rows else []
    s = np.zeros(n)
    c = np.zeros(n)
    r = 0
    for t in range(len(game["lines"])):
        while r < len(rows) and rows[r][0] == t:
            s[rows[r][1]] += ev[r]
            c[rows[r][1]] += 1
            r += 1
        out[t + 1] = np.where(c > 0, s / np.maximum(c, 1), 0.0)
    return out


def player_features(game, p_line, m_line, p_target=None, m_target=None):
    """(T + 1, n, d): averaged text score, [averaged accused score], line
    ratio, word ratio. Row t uses lines 1..t only."""
    cols = [mean_evidence(game, "line", p_line, m_line["base_rate"])]
    if m_target is not None:
        cols.append(mean_evidence(game, "target", p_target, m_target["base_rate"]))
    talk = baselines.talk_features(game)
    cols += [talk[..., 0], talk[..., 1]]
    return np.stack(cols, axis=-1)


def make_fit_combined(view=None, targets=False):
    """Phase 4: a logistic regression over per-player features (pre-registered
    in DECISIONS.md). The combiner is trained on end-of-game features of the
    training games, whose text scores come from inner out-of-fold
    probabilities, so it never sees scores of lines a classifier was fit on."""
    def fit(train_games, seed=0):
        m_line = tuned_line_model(train_games, view, "line")
        m_tgt = tuned_line_model(train_games, view, "target") if targets else None
        X, y = [], []
        for g in train_games:
            gid = g["game_id"]
            f = player_features(g, m_line["oof"][gid], m_line,
                                m_tgt["oof"][gid] if targets else None, m_tgt)[-1]
            for i, sc in enumerate(g["scored"]):
                if sc:
                    X.append(f[i])
                    y.append(g["is_wolf"][i])
        comb = make_pipeline(StandardScaler(), LogisticRegression(C=1.0))
        comb.fit(np.array(X), np.array(y))

        def predict(game):
            p = predict_lines(m_line["feats"], m_line["clf"], game)
            pt = predict_lines(m_tgt["feats"], m_tgt["clf"], game) if targets else None
            f = player_features(game, p, m_line, pt, m_tgt)
            T1, n, d = f.shape
            return comb.predict_proba(f.reshape(-1, d))[:, 1].reshape(T1, n)
        predict.info = {"C_line": m_line["C"], "C_target": m_tgt["C"] if targets else None,
                        "line_loss": m_line["losses"][m_line["C"]], "line_const": m_line["const_loss"],
                        "target_loss": m_tgt["losses"][m_tgt["C"]] if targets else None,
                        "target_const": m_tgt["const_loss"] if targets else None,
                        "target_base_rate": m_tgt["base_rate"] if targets else None,
                        "coef": comb[-1].coef_[0].tolist()}
        return predict
    return fit


fit_tfidf = make_fit_belief()
MAIN = "TF-IDF + LR"

# Phase 4, pre-registered in DECISIONS.md before any of them was run:
# (name, what the classifiers read, accusations move the accused?)
CONTEXT_LINES = 2
EXPERIMENTS = [
    ("A: averaged text + talk", {}, False),
    ("B: A + persuasion tags", {"tags": True}, False),
    ("C: A + previous 2 lines", {"context": CONTEXT_LINES}, False),
    ("D: A + accusations", {}, True),
    ("E: everything", {"tags": True, "context": CONTEXT_LINES}, True),
]

# (name, fit, outputs probabilities?, meaningful before the end?)
METHODS = [
    (MAIN, fit_tfidf, True, True),
    ("TF-IDF + LR, mean per line (diagnostic)", make_fit_mean(), False, True),
] + [(name, make_fit_combined(view, tg), True, True) for name, view, tg in EXPERIMENTS]


def phase4_table(results):
    """Experiments A-E side by side, each with paired differences (same
    bootstrap draws) against talk amount, against A, and against human votes
    on the games where no werewolf card moved."""
    import evaluate
    names = [e[0] for e in EXPERIMENTS if e[0] in results]
    if not names or "Talk amount" not in results:
        return [], {}
    fmt = evaluate.fmt
    a = EXPERIMENTS[0][0]
    out = {}
    lines = ["Phase 4 experiments (pre-registered). Paired differences use the same bootstrap draws.", "",
             "| Experiment | Uses human tags? | Within-game AUROC [95% CI] | CI above 0.50? "
             "| minus Talk amount [95% CI] | minus A [95% CI] |",
             "|---|---|---|---|---|---|"]
    for name in ["Talk amount", MAIN] + names:
        r = results[name]["auroc@100"]
        tags = {e[0]: ("yes" if e[1].get("tags") else "no") for e in EXPERIMENTS}.get(name, "no")
        d_talk = evaluate.paired(results, name, "Talk amount") if name != "Talk amount" else None
        d_a = evaluate.paired(results, name, a) if name in names and name != a else None
        out[name] = {"auroc": r["auroc"], "auroc_ci": list(r["auroc_ci"]),
                     "minus_talk": d_talk, "minus_A": d_a}
        lines.append("| " + " | ".join([
            name, tags, fmt(r["auroc"], r["auroc_ci"]), "yes" if r["auroc_ci"][0] > 0.5 else "no",
            fmt(d_talk["diff"], d_talk["ci"], sign=True) if d_talk else "-",
            fmt(d_a["diff"], d_a["ci"], sign=True) if d_a else "-"]) + " |")
    lines += ["", "| Experiment | AUROC 25% | AUROC 50% | AUROC 75% | AUROC, no wolf card moved [95% CI] "
              "| minus Human votes, no card moved [95% CI] | Brier [95% CI] | Rank corr. with line count |",
              "|---|---|---|---|---|---|---|---|"]
    for name in ["Talk amount", MAIN] + names:
        r = results[name]
        d_h = evaluate.paired(results, name, "Human votes", "no_move")
        out[name]["minus_humans_no_move"] = d_h
        rho = r["line_count_rho"]
        lines.append("| " + " | ".join(
            [name] + [f"{r[f'auroc@{f}']['auroc']:.3f}" for f in (25, 50, 75)]
            + [fmt(r["no_move"]["auroc"], r["no_move"]["auroc_ci"]),
               fmt(d_h["diff"], d_h["ci"], sign=True),
               fmt(r["auroc@100"]["brier"], r["auroc@100"]["brier_ci"]),
               fmt(rho[0], rho[1], sign=True)]) + " |")
    return lines, out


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


def phase4_settings():
    import loader
    games = loader.load_games()
    folds = splits.make_folds(games)
    for name, view, tg in EXPERIMENTS:
        print(name)
        fit = make_fit_combined(view, tg)
        for k in range(splits.N_FOLDS):
            tr, _ = splits.train_test_indices(folds, k)
            info = fit([games[i] for i in tr]).info
            msg = (f"  fold {k}: line C={info['C_line']} OOF log loss {info['line_loss']:.4f} "
                   f"(constant {info['line_const']:.4f})")
            if tg:
                msg += (f"; target C={info['C_target']} OOF log loss {info['target_loss']:.4f} "
                        f"(constant {info['target_const']:.4f}, target base rate "
                        f"{info['target_base_rate']:.3f})")
            labels = ["text"] + (["accused"] if tg else []) + ["lines", "words"]
            msg += "; combiner coef " + ", ".join(f"{l} {c:+.3f}" for l, c in zip(labels, info["coef"]))
            print(msg)


if __name__ == "__main__":
    if sys.argv[1:] == ["phase4"]:
        phase4_settings()
    else:
        main()
