"""Scoreboard: cross-validate every method on the same grouped folds and print
the results table.

    python src/evaluate.py

Writes results/scoreboard.md, results/scores.json and the plots.
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import baselines  # noqa: E402
import loader  # noqa: E402
import metrics  # noqa: E402
import splits  # noqa: E402

RESULTS = loader.ROOT / "results"


def method_list():
    """(name, fit function, outputs probabilities?, meaningful before the end?)"""
    out = [
        ("Random", baselines.fit_random, False, True),
        ("Prior only", baselines.fit_prior, True, True),
        ("Talk amount", baselines.fit_talk, True, True),
        ("Human votes", baselines.fit_humans, False, False),
    ]
    try:
        import model  # noqa: F401  (added in Phase 3)
        out += model.METHODS
    except ImportError:
        pass
    return out


def cross_val(games, folds, fit):
    """Trajectories for every game, each predicted by a model that never saw
    its recording."""
    trajs = {}
    for k in range(max(folds) + 1):
        tr, te = splits.train_test_indices(folds, k)
        predict = fit([games[i] for i in tr])
        for i in te:
            trajs[games[i]["game_id"]] = predict(games[i])
    return trajs


def evaluate(games, trajs, counts, recordings, probabilistic, partial):
    res = {}
    for f in metrics.FRACTIONS:
        if f < 1.0 and not partial:
            continue
        recs = metrics.per_game_table(games, trajs, frac=f)
        b = metrics.bootstrap(recs, counts, recordings)
        res[f"auroc@{int(f * 100)}"] = b
    full = res["auroc@100"]
    if not probabilistic:
        full["brier"] = float("nan")
        full["brier_ci"] = (float("nan"), float("nan"))
    nomove = [g for g in games if not g["wolf_card_moved"]]
    res["no_move"] = metrics.bootstrap(metrics.per_game_table(nomove, trajs), counts, recordings)
    # Minion vs the village team, wolves left out: does it also catch the
    # other liar? Only games with a Minion count.
    village = {g["game_id"]: {i for i in range(len(g["players"])) if not g["is_wolf"][i]}
               for g in games}
    res["minion"] = metrics.bootstrap(
        metrics.per_game_table(games, trajs, label_key="is_minion", players=village),
        counts, recordings)
    return res


def fmt(x, ci, digits=3):
    if x is None or (isinstance(x, float) and np.isnan(x)):
        return "n/a"
    return f"{x:.{digits}f} [{ci[0]:.{digits}f}, {ci[1]:.{digits}f}]"


def table(results, names, partial_of):
    lines = [
        "| Method | Within-game AUROC [95% CI] | Brier [95% CI] | AUROC 25% | AUROC 50% | AUROC 75% "
        "| AUROC, no wolf card moved | Minion vs village AUROC |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for name in names:
        r = results[name]
        full = r["auroc@100"]
        cells = [name, fmt(full["auroc"], full["auroc_ci"]), fmt(full["brier"], full["brier_ci"])]
        for f in (25, 50, 75):
            k = f"auroc@{f}"
            cells.append(f"{r[k]['auroc']:.3f}" if k in r else "n/a")
        cells.append(fmt(r["no_move"]["auroc"], r["no_move"]["auroc_ci"]))
        cells.append(fmt(r["minion"]["auroc"], r["minion"]["auroc_ci"]))
        lines.append("| " + " | ".join(cells) + " |")
    return lines


BASELINES = ("Random", "Prior only", "Talk amount", "Human votes")


def differences(results, names):
    """Paired bootstrap differences in within-game AUROC: each model against
    talk amount and random (all games) and against human votes (games where
    no werewolf card moved, the main human comparison)."""
    lines = ["| Method | minus Talk amount | minus Random | minus Human votes (no card moved) |",
             "|---|---|---|---|"]
    out = {}
    for name in names:
        if name in BASELINES:
            continue
        a = results[name]
        cells = [name]
        out[name] = {}
        for other, key in (("Talk amount", "auroc@100"), ("Random", "auroc@100"),
                           ("Human votes", "no_move")):
            if other not in results:
                cells.append("n/a")
                continue
            b = results[other]
            d, ci = metrics.diff_ci(a[key]["auroc_boot"], b[key]["auroc_boot"],
                                    a[key]["auroc"], b[key]["auroc"])
            out[name][other] = {"diff": d, "ci": list(ci)}
            cells.append(f"{d:+.3f} [{ci[0]:+.3f}, {ci[1]:+.3f}]")
        lines.append("| " + " | ".join(cells) + " |")
    return lines, out


def plots(games, all_trajs, results, prob_names, partial_names):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(5, 5))
    ax.plot([0, 1], [0, 1], color="#999", lw=1, ls="--")
    for name in prob_names:
        p, y = [], []
        for g in games:
            row = all_trajs[name][g["game_id"]][-1]
            for i, s in enumerate(g["scored"]):
                if s:
                    p.append(row[i])
                    y.append(g["is_wolf"][i])
        bins = metrics.calibration_bins(p, y, n_bins=10)
        ax.plot([b[0] for b in bins], [b[1] for b in bins], marker="o", label=name)
    ax.set_xlabel("Predicted probability of wolf (end of game)")
    ax.set_ylabel("Share who started as wolf")
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.set_title("Calibration, out-of-fold")
    ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig(RESULTS / "calibration.png", dpi=120)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(6, 4))
    xs = [25, 50, 75, 100]
    for name in partial_names:
        r = results[name]
        ys = [r[f"auroc@{x}"]["auroc"] for x in xs]
        lo = [r[f"auroc@{x}"]["auroc_ci"][0] for x in xs]
        hi = [r[f"auroc@{x}"]["auroc_ci"][1] for x in xs]
        ax.plot(xs, ys, marker="o", label=name)
        ax.fill_between(xs, lo, hi, alpha=0.12)
    ax.axhline(0.5, color="#999", lw=1, ls="--")
    ax.set_xlabel("Share of the game read (%)")
    ax.set_ylabel("Within-game AUROC")
    ax.set_xticks(xs)
    ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig(RESULTS / "auroc_by_fraction.png", dpi=120)
    plt.close(fig)


def to_json(results):
    out = {}
    for name, r in results.items():
        out[name] = {}
        for k, v in r.items():
            out[name][k] = {kk: (list(vv) if isinstance(vv, tuple) else vv)
                            for kk, vv in v.items() if not kk.endswith("_boot")}
    return out


def run(method_names=None, write=True):
    games = loader.load_games()
    folds = splits.make_folds(games)
    assert not splits.check_no_overlap(games, folds)
    recordings = sorted({g["recording"] for g in games})
    counts = metrics.bootstrap_draws(len(recordings))
    methods = [m for m in method_list() if method_names is None or m[0] in method_names]
    results, all_trajs = {}, {}
    for name, fit, prob, partial in methods:
        trajs = cross_val(games, folds, fit)
        all_trajs[name] = trajs
        results[name] = evaluate(games, trajs, counts, recordings, prob, partial)
    names = [m[0] for m in methods]
    lines = table(results, names, {m[0]: m[3] for m in methods})
    diff_lines, diffs = differences(results, names)
    if len(diff_lines) > 2:
        lines += ["", "Paired differences in within-game AUROC (same bootstrap draws), 95% CI:", ""]
        lines += diff_lines
    n_auc = results[names[0]]["auroc@100"]["n_games_auroc"]
    header = [
        f"Out-of-fold scores, 5 folds grouped by recording, {len(games)} games, "
        f"{len(recordings)} recordings. Within-game AUROC averages {n_auc} games that have a wolf "
        f"and a non-wolf. 95% CIs: {metrics.N_BOOT} bootstrap resamples of recordings.",
        "",
    ]
    if write:
        RESULTS.mkdir(exist_ok=True)
        (RESULTS / "scoreboard.md").write_text("\n".join(header + lines) + "\n", encoding="utf-8")
        js = to_json(results)
        js["_differences"] = diffs
        (RESULTS / "scores.json").write_text(json.dumps(js, indent=1), encoding="utf-8")
        prob_names = [m[0] for m in methods if m[2] and m[0] != "Prior only"]
        partial_names = [m[0] for m in methods if m[3] and m[0] != "Prior only"]
        plots(games, all_trajs, results, prob_names, partial_names)
    return results, all_trajs, lines, header


def main():
    _, _, lines, header = run()
    print("\n".join(header + lines))


if __name__ == "__main__":
    main()
