"""Scoreboard: cross-validate every method on the same grouped folds and print
the results tables.

    python src/evaluate.py

Writes results/scoreboard.md, results/scores.json and the plots.
"""
import json
import sys
import zlib
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import baselines  # noqa: E402
import loader  # noqa: E402
import metrics  # noqa: E402
import splits  # noqa: E402

RESULTS = loader.ROOT / "results"
RANDOM = "Random (mean of 1000 seeds)"
N_RANDOM_SEEDS = 1000
BASELINES = (RANDOM, "Prior only", "Talk amount", "Human votes")


def method_list():
    """(name, fit function, outputs probabilities?, meaningful before the end?)"""
    out = [
        (RANDOM, None, False, True),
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


def subsets(games):
    """The three ways every method is scored: all games, games where no
    werewolf card moved (main human comparison), and Minion vs the village
    team with wolves left out (does it catch the other liar?)."""
    village = {g["game_id"]: {i for i in range(len(g["players"])) if not g["is_wolf"][i]}
               for g in games}
    nomove = [g for g in games if not g["wolf_card_moved"]]
    return {
        "all": (games, "is_wolf", None),
        "no_move": (nomove, "is_wolf", None),
        "minion": (games, "is_minion", village),
    }


def evaluate(games, trajs, counts, recordings, probabilistic, partial):
    res = {}
    for f in metrics.FRACTIONS:
        if f < 1.0 and not partial:
            continue
        recs = metrics.per_game_table(games, trajs, frac=f)
        res[f"auroc@{int(f * 100)}"] = metrics.bootstrap(recs, counts, recordings)
    full = res["auroc@100"]
    if not probabilistic:
        full["brier"] = float("nan")
        full["brier_ci"] = (float("nan"), float("nan"))
    for key, (gs, label, players) in subsets(games).items():
        if key == "all":
            continue
        res[key] = metrics.bootstrap(
            metrics.per_game_table(gs, trajs, label_key=label, players=players),
            counts, recordings)
    res["line_count_rho"] = line_count_tracking(games, trajs, counts, recordings)
    return res


def random_scores(game, seed):
    rng = np.random.default_rng([seed, zlib.crc32(game["game_id"].encode())])
    return rng.uniform(size=len(game["players"]))


def evaluate_random(games, counts, recordings, n_seeds=N_RANDOM_SEEDS):
    """Random scores, averaged over many seeds instead of one draw. Each
    game's AUROC is averaged over the seeds, then bootstrapped like every
    other method. Also returns where a single seed's overall AUROC falls."""
    res = {}
    single = []
    for key, (gs, label, players) in subsets(games).items():
        sums = {g["game_id"]: 0.0 for g in gs}
        per_seed = []
        recs0 = None
        for s in range(n_seeds):
            trajs = {g["game_id"]: random_scores(g, s)[None, :] for g in gs}
            recs = metrics.per_game_table(gs, trajs, label_key=label, players=players)
            per_seed.append(metrics.mean_auroc(recs))
            for r in recs:
                if r["auroc"] is not None:
                    sums[r["game_id"]] += r["auroc"]
            recs0 = recs
        avg = [dict(r, auroc=None if r["auroc"] is None else sums[r["game_id"]] / n_seeds)
               for r in recs0]
        b = metrics.bootstrap(avg, counts, recordings)
        b["brier"] = float("nan")
        b["brier_ci"] = (float("nan"), float("nan"))
        if key == "all":
            single = per_seed
            for f in metrics.FRACTIONS:
                res[f"auroc@{int(f * 100)}"] = b  # random scores do not change over the game
        else:
            res[key] = b
    res["single_seed_range"] = tuple(np.percentile(single, [2.5, 97.5]))
    res["line_count_rho"] = (float("nan"), (float("nan"), float("nan")), 0)
    return res


def line_count_tracking(games, trajs, counts, recordings):
    """How strongly a method's end-of-game score follows how many lines each
    player spoke: rank correlation inside each game, averaged over games."""
    vals = []
    for g in games:
        seats = [i for i, s in enumerate(g["scored"]) if s]
        n_lines = np.zeros(len(g["players"]))
        for ln in g["lines"]:
            n_lines[ln["speaker"]] += 1
        row = trajs[g["game_id"]][-1]
        vals.append((g["recording"], metrics.game_spearman(row[seats], n_lines[seats])))
    return metrics.bootstrap_mean(vals, counts, recordings)


def fmt(x, ci, digits=3, sign=False):
    if x is None or (isinstance(x, float) and np.isnan(x)):
        return "n/a"
    f = f"+.{digits}f" if sign else f".{digits}f"
    return f"{x:{f}} [{ci[0]:{f}}, {ci[1]:{f}}]"


def table(results, names):
    lines = [
        "| Method | Within-game AUROC [95% CI] | CI above 0.50? | Brier [95% CI] | AUROC 25% | AUROC 50% "
        "| AUROC 75% | AUROC, no wolf card moved | Minion vs village AUROC |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for name in names:
        r = results[name]
        full = r["auroc@100"]
        above = "yes" if full["auroc_ci"][0] > 0.5 else "no"
        cells = [name, fmt(full["auroc"], full["auroc_ci"]), above, fmt(full["brier"], full["brier_ci"])]
        for f in (25, 50, 75):
            k = f"auroc@{f}"
            cells.append(f"{r[k]['auroc']:.3f}" if k in r else "n/a")
        cells.append(fmt(r["no_move"]["auroc"], r["no_move"]["auroc_ci"]))
        cells.append(fmt(r["minion"]["auroc"], r["minion"]["auroc_ci"]))
        lines.append("| " + " | ".join(cells) + " |")
    return lines


def paired(results, a, b, key="auroc@100"):
    ra, rb = results[a][key], results[b][key]
    d, ci = metrics.diff_ci(ra["auroc_boot"], rb["auroc_boot"], ra["auroc"], rb["auroc"])
    return {"diff": d, "ci": list(ci)}


def differences(results, names):
    """Paired bootstrap differences in within-game AUROC: each model against
    talk amount (all games) and against human votes (games where no werewolf
    card moved, the main human comparison)."""
    lines = ["| Method | minus Talk amount [95% CI] | minus Human votes, no card moved [95% CI] |",
             "|---|---|---|"]
    out = {}
    for name in names:
        if name in BASELINES:
            continue
        out[name] = {"Talk amount": paired(results, name, "Talk amount"),
                     "Human votes": paired(results, name, "Human votes", "no_move")}
        cells = [name] + [fmt(out[name][o]["diff"], out[name][o]["ci"], sign=True)
                          for o in ("Talk amount", "Human votes")]
        lines.append("| " + " | ".join(cells) + " |")
    return lines, out


def tracking_table(results, names):
    lines = ["| Method | Rank correlation of end score with own line count, within game [95% CI] | games |",
             "|---|---|---|"]
    for name in names:
        rho, ci, n = results[name]["line_count_rho"]
        if n == 0:
            continue
        lines.append(f"| {name} | {fmt(rho, ci, sign=True)} | {n} |")
    return lines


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
    ax.legend(frameon=False, fontsize=7)
    fig.tight_layout()
    fig.savefig(RESULTS / "calibration.png", dpi=120)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(7, 4.5))
    xs = [25, 50, 75, 100]
    for name in partial_names:
        r = results[name]
        ys = [r[f"auroc@{x}"]["auroc"] for x in xs]
        lo = [r[f"auroc@{x}"]["auroc_ci"][0] for x in xs]
        hi = [r[f"auroc@{x}"]["auroc_ci"][1] for x in xs]
        ax.plot(xs, ys, marker="o", label=name)
        ax.fill_between(xs, lo, hi, alpha=0.08)
    ax.axhline(0.5, color="#999", lw=1, ls="--")
    ax.set_xlabel("Share of the game read (%)")
    ax.set_ylabel("Within-game AUROC")
    ax.set_xticks(xs)
    ax.legend(frameon=False, fontsize=7)
    fig.tight_layout()
    fig.savefig(RESULTS / "auroc_by_fraction.png", dpi=120)
    plt.close(fig)


def to_json(results):
    out = {}
    for name, r in results.items():
        out[name] = {}
        for k, v in r.items():
            if isinstance(v, dict):
                out[name][k] = {kk: (list(vv) if isinstance(vv, tuple) else vv)
                                for kk, vv in v.items() if not kk.endswith("_boot")}
            else:
                out[name][k] = v
    return out


def run(method_names=None, write=True):
    """Score every method. Returns what scores.json holds, the trajectories and
    the lines of scoreboard.md; writes those files only if `write`."""
    games = loader.load_games()
    folds = splits.make_folds(games)
    assert not splits.check_no_overlap(games, folds)
    recordings = sorted({g["recording"] for g in games})
    counts = metrics.bootstrap_draws(len(recordings))
    methods = [m for m in method_list() if method_names is None or m[0] in method_names]
    results, all_trajs = {}, {}
    for name, fit, prob, partial in methods:
        if name == RANDOM:
            results[name] = evaluate_random(games, counts, recordings)
            continue
        trajs = cross_val(games, folds, fit)
        all_trajs[name] = trajs
        results[name] = evaluate(games, trajs, counts, recordings, prob, partial)
    names = [m[0] for m in methods]
    n_auc = results[names[0]]["auroc@100"]["n_games_auroc"]
    n_nomove = results[names[0]]["no_move"]["n_games_auroc"]
    lines = [
        f"Out-of-fold scores, 5 folds grouped by recording, {len(games)} games, "
        f"{len(recordings)} recordings. Within-game AUROC averages the {n_auc} games that have a wolf "
        f"and a non-wolf ({n_nomove} of them with no werewolf card moved). 95% CIs: "
        f"{metrics.N_BOOT} bootstrap resamples of recordings. A method is only said to beat "
        "chance if its CI is above 0.50.",
        "",
    ]
    lines += table(results, names)
    if RANDOM in results:
        lo, hi = results[RANDOM]["single_seed_range"]
        lines += ["", f"Random: each game's AUROC is averaged over {N_RANDOM_SEEDS} seeds. "
                  f"A single random draw lands between {lo:.3f} and {hi:.3f} (2.5th-97.5th percentile "
                  f"over the {N_RANDOM_SEEDS} seeds)."]
    diff_lines, diffs = differences(results, names)
    if len(diff_lines) > 2:
        lines += ["", "Paired differences in within-game AUROC (same bootstrap draws), 95% CI:", ""]
        lines += diff_lines
    lines += ["", "How much each score follows talk amount (Spearman, per game, averaged):", ""]
    lines += tracking_table(results, names)
    try:
        import model
        extra, extra_json = model.phase4_table(results)
        if extra:
            lines += [""] + extra
            diffs["_phase4"] = extra_json
    except (ImportError, AttributeError):
        pass
    js = to_json(results)
    js["_differences"] = diffs
    if write:
        RESULTS.mkdir(exist_ok=True)
        (RESULTS / "scoreboard.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
        (RESULTS / "scores.json").write_text(json.dumps(js, indent=1), encoding="utf-8")
        prob_names = [m[0] for m in methods if m[2] and m[0] != "Prior only"]
        partial_names = [m[0] for m in methods if m[3] and m[0] not in ("Prior only", RANDOM)]
        plots(games, all_trajs, results, prob_names, partial_names)
    return js, all_trajs, lines


def main():
    names = sys.argv[1:] or None
    _, _, lines = run(names, write=names is None)
    print("\n".join(lines))


if __name__ == "__main__":
    main()
