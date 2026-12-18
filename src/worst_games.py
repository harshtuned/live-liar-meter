"""The games the Word meter got most wrong, and what misled it.

    python src/worst_games.py

Rule, so that the games are not hand-picked: at the end of the game, take the
average Word meter of the players who did not start as a wolf minus the
average of those who did. The games with the largest gap are the worst.
Every game is scored by the fold that did not train on it. Players go by
their demo names (src/export_app.py), and the case number is the demo's.
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import baselines  # noqa: E402
import belief  # noqa: E402
import export_app  # noqa: E402
import loader  # noqa: E402
import model  # noqa: E402
import splits  # noqa: E402

N_WORST = 3


def seats_of(game):
    return [i for i, s in enumerate(game["scored"]) if s]


def gap(game, row):
    """How far the wolves ended below the others, or None if the game does
    not have both."""
    wolf = [row[i] for i in seats_of(game) if game["is_wolf"][i]]
    rest = [row[i] for i in seats_of(game) if not game["is_wolf"][i]]
    return float(np.mean(rest) - np.mean(wolf)) if wolf and rest else None


def pick(games, word_trajs, n=N_WORST):
    """Indices of the n worst games, worst first."""
    gaps = {i: gap(g, word_trajs[g["game_id"]][-1]) for i, g in enumerate(games)}
    return sorted((i for i in gaps if gaps[i] is not None), key=lambda i: -gaps[i])[:n]


def names_of(game):
    """Seat -> demo name."""
    return dict(zip(seats_of(game), export_app.cast_of(game)))


def line_counts(game):
    n = np.zeros(len(game["players"]), dtype=int)
    for ln in game["lines"]:
        n[ln["speaker"]] += 1
    return n


def listed(game, seats, row):
    names = names_of(game)
    return ", ".join(f"{names[i]} {100 * row[i]:.1f}%" for i in sorted(seats, key=lambda i: -row[i]))


def table(games, trajs):
    case = export_app.case_numbers(len(games))
    out = ["| Demo case | Word meter: who started as a wolf | Word meter: everyone else "
           "| Lines spoken by the wolves | Votes for a wolf |",
           "|---|---|---|---|---|"]
    for i in pick(games, trajs[model.MAIN]):
        g = games[i]
        row = trajs[model.MAIN][g["game_id"]][-1]
        wolves = [s for s in seats_of(g) if g["is_wolf"][s]]
        rest = [s for s in seats_of(g) if not g["is_wolf"][s]]
        votes = [g["votes"][s] for s in seats_of(g) if g["votes"][s] is not None]
        out.append("| " + " | ".join([
            str(case[i]), listed(g, wolves, row), listed(g, rest, row),
            f"{line_counts(g)[wolves].sum()} of {len(g['lines'])}",
            f"{sum(v in wolves for v in votes)} of {len(votes)}"]) + " |")
    return "\n".join(out)


def explain(g, case, predict, talk_row):
    """Who spoke how much, which words pushed them, and their strongest lines."""
    m = predict.model
    names, alpha = names_of(g), predict.info["alpha"]
    words = m["feats"].own.get_feature_names_out()
    X = m["feats"].transform([g]).tocsr()
    push = X.multiply(m["clf"].coef_[0]).tocsr()
    evidence = belief.line_evidence(model.predict_lines(m["feats"], m["clf"], g), m["base_rate"])
    row = predict(g)[-1]
    print(f"\n=== Case {case}: alpha {alpha}, C {m['C']}, prior {m['prior']:.3f}, {len(g['lines'])} lines, "
          f"werewolf card moved: {g['wolf_card_moved']}, gap {100 * gap(g, row):.1f} points")
    counts = line_counts(g)
    for s in sorted(seats_of(g), key=lambda s: -row[s]):
        mine = [t for t, ln in enumerate(g["lines"]) if ln["speaker"] == s]
        total = np.asarray(push[mine].sum(0)).ravel() if mine else np.zeros(len(words))
        order = np.argsort(total)
        up = ", ".join(f"{words[j]} {total[j]:+.2f}" for j in order[::-1][:8] if total[j] > 0)
        down = ", ".join(f"{words[j]} {total[j]:+.2f}" for j in order[:8] if total[j] < 0)
        ev = evidence[mine].sum()
        print(f"{names[s]:<7} {g['start_roles'][s]:<13} ended as {g['end_roles'][s]:<13} word {100 * row[s]:.1f}%  "
              f"talk {100 * talk_row[s]:.1f}%  lines {counts[s]}  evidence {ev:+.2f} "
              f"({ev / max(len(mine), 1):+.4f} a line)  votes {sum(v == s for v in g['votes'])}")
        print(f"        up:   {up}\n        down: {down}")
        for t in sorted(mine, key=lambda t: -abs(evidence[t]))[:3]:
            print(f"        {evidence[t]:+.3f}  {g['lines'][t]['text'][:150]}")


def main():
    import evaluate
    games = loader.load_games()
    folds = splits.make_folds(games)
    trajs = {model.MAIN: evaluate.cross_val(games, folds, model.fit_tfidf)}
    gaps = [gap(g, trajs[model.MAIN][g["game_id"]][-1]) for g in games]
    print(f"{sum(x is not None for x in gaps)} games have a wolf and a non-wolf. "
          f"In {sum(x is not None and x > 0 for x in gaps)} of them the wolves ended lower on average.")
    print(table(games, trajs))
    case = export_app.case_numbers(len(games))
    for i in pick(games, trajs[model.MAIN]):
        tr, _ = splits.train_test_indices(folds, folds[i])
        train = [games[j] for j in tr]
        explain(games[i], case[i], model.fit_tfidf(train), baselines.fit_talk(train)(games[i])[-1])


if __name__ == "__main__":
    main()
