"""Scores: within-game AUROC, Brier, calibration, bootstrap over recordings."""
import math

import numpy as np

FRACTIONS = (0.25, 0.5, 0.75, 1.0)
N_BOOT = 2000
BOOT_SEED = 0


def game_auroc(scores, labels):
    """Share of (wolf, non-wolf) pairs in one game where the wolf scores
    higher; ties count half. None if the game lacks one of the two classes."""
    scores = np.asarray(scores, dtype=float)
    labels = np.asarray(labels, dtype=int)
    pos = scores[labels == 1]
    neg = scores[labels == 0]
    if len(pos) == 0 or len(neg) == 0:
        return None
    diff = pos[:, None] - neg[None, :]
    return float(((diff > 0) + 0.5 * (diff == 0)).mean())


def row_at_fraction(n_lines, frac):
    """Trajectory row after reading `frac` of the lines (row 0 = nothing read)."""
    return int(math.ceil(frac * n_lines))


def per_game_table(games, trajs, frac=1.0, label_key="is_wolf", players=None):
    """One record per game: AUROC, squared errors, recording.

    trajs[game_id] has shape (n_lines + 1, n_players). Only scored seats
    count. `players` optionally picks a subset of seats per game (by game_id),
    e.g. to compare Minions with the village team.
    """
    out = []
    for g in games:
        traj = trajs.get(g["game_id"])
        if traj is None:
            continue
        row = traj[row_at_fraction(len(traj) - 1, frac)]
        seats = [i for i, s in enumerate(g["scored"]) if s]
        if players is not None:
            seats = [i for i in seats if i in players.get(g["game_id"], ())]
        y = np.array([g[label_key][i] for i in seats])
        p = row[seats]
        out.append({
            "game_id": g["game_id"],
            "recording": g["recording"],
            "auroc": game_auroc(p, y),
            "sse": float(((p - y) ** 2).sum()),
            "n": len(seats),
        })
    return out


def mean_auroc(records):
    vals = [r["auroc"] for r in records if r["auroc"] is not None]
    return float(np.mean(vals)) if vals else float("nan")


def brier(records):
    n = sum(r["n"] for r in records)
    return sum(r["sse"] for r in records) / n if n else float("nan")


def _group_arrays(records):
    recs = sorted({r["recording"] for r in records})
    idx = {r: i for i, r in enumerate(recs)}
    g = len(recs)
    auc_sum = np.zeros(g)
    auc_n = np.zeros(g)
    sse = np.zeros(g)
    n = np.zeros(g)
    for r in records:
        i = idx[r["recording"]]
        if r["auroc"] is not None:
            auc_sum[i] += r["auroc"]
            auc_n[i] += 1
        sse[i] += r["sse"]
        n[i] += r["n"]
    return recs, auc_sum, auc_n, sse, n


def bootstrap_draws(n_groups, n_boot=N_BOOT, seed=BOOT_SEED):
    """How many times each recording is drawn in each resample. Shared by all
    methods so that differences between methods are paired."""
    rng = np.random.default_rng(seed)
    picks = rng.integers(0, n_groups, size=(n_boot, n_groups))
    counts = np.zeros((n_boot, n_groups))
    for b in range(n_boot):
        counts[b] = np.bincount(picks[b], minlength=n_groups)
    return counts


def bootstrap(records, counts=None, recordings=None):
    """95% CI for mean within-game AUROC and Brier, resampling recordings.

    `recordings` fixes the order of groups so several methods can share one
    `counts` matrix (paired bootstrap).
    """
    recs, auc_sum, auc_n, sse, n = _group_arrays(records)
    if recordings is not None:
        pos = {r: i for i, r in enumerate(recs)}
        sel = [pos.get(r) for r in recordings]

        def align(a):
            return np.array([a[i] if i is not None else 0.0 for i in sel])
        auc_sum, auc_n, sse, n = map(align, (auc_sum, auc_n, sse, n))
    if counts is None:
        counts = bootstrap_draws(len(auc_sum))
    with np.errstate(invalid="ignore", divide="ignore"):
        auc = (counts @ auc_sum) / (counts @ auc_n)
        bri = (counts @ sse) / (counts @ n)
    return {
        "auroc": mean_auroc(records),
        "auroc_ci": tuple(np.nanpercentile(auc, [2.5, 97.5])),
        "auroc_boot": auc,
        "brier": brier(records),
        "brier_ci": tuple(np.nanpercentile(bri, [2.5, 97.5])),
        "brier_boot": bri,
        "n_games_auroc": sum(r["auroc"] is not None for r in records),
    }


def diff_ci(boot_a, boot_b, point_a, point_b):
    """Paired difference a - b with a 95% CI from shared bootstrap draws."""
    d = np.asarray(boot_a) - np.asarray(boot_b)
    lo, hi = np.nanpercentile(d, [2.5, 97.5])
    return point_a - point_b, (float(lo), float(hi))


def calibration_bins(probs, labels, n_bins=10):
    """Mean predicted vs observed rate in equal-width bins (empty bins dropped)."""
    probs = np.asarray(probs, dtype=float)
    labels = np.asarray(labels, dtype=float)
    edges = np.linspace(0, 1, n_bins + 1)
    which = np.clip(np.digitize(probs, edges) - 1, 0, n_bins - 1)
    out = []
    for b in range(n_bins):
        m = which == b
        if m.any():
            out.append((float(probs[m].mean()), float(labels[m].mean()), int(m.sum())))
    return out


def game_spearman(a, b):
    """Rank correlation of two lists inside one game (ties get average ranks).
    None when either side is constant, e.g. a method that gives everyone the
    same score."""
    import pandas as pd
    ra = pd.Series(np.asarray(a, dtype=float)).rank().to_numpy()
    rb = pd.Series(np.asarray(b, dtype=float)).rank().to_numpy()
    if len(ra) < 3 or ra.std() == 0 or rb.std() == 0:
        return None
    return float(np.corrcoef(ra, rb)[0, 1])


def bootstrap_mean(values, counts, recordings):
    """Mean of per-game values (None skipped) with a 95% CI from the shared
    recording resamples. `values` is a list of (recording, value)."""
    pos = {r: i for i, r in enumerate(recordings)}
    s = np.zeros(len(recordings))
    c = np.zeros(len(recordings))
    for rec, v in values:
        if v is not None:
            s[pos[rec]] += v
            c[pos[rec]] += 1
    if c.sum() == 0:
        return float("nan"), (float("nan"), float("nan")), 0
    with np.errstate(invalid="ignore", divide="ignore"):
        boot = (counts @ s) / (counts @ c)
    return float(s.sum() / c.sum()), tuple(np.nanpercentile(boot, [2.5, 97.5])), int(c.sum())
