"""The tables in README.md, generated so that no score in it is typed by hand.

    python src/readme_tables.py    # rewrite the tables in README.md

A table sits between two comments, <!-- NAME:start --> and <!-- NAME:end -->.
The scores come from results/scores.json (written by src/evaluate.py).
verify.py builds the same tables from a fresh run and compares them.
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import baselines  # noqa: E402
import evaluate  # noqa: E402
import loader  # noqa: E402
import model  # noqa: E402
import splits  # noqa: E402
import worst_games  # noqa: E402

README = loader.ROOT / "README.md"
# (name in scores.json, name in the README)
MAIN_ROWS = [
    (evaluate.RANDOM, "Random guess"),
    ("Talk amount", "**Talk amount** (lines and words per player)"),
    (model.MAIN, "**Word meter** (TF-IDF + logistic regression)"),
    ("Human votes", "Human votes (they also saw faces and heard voices)"),
]
EXPERIMENT_ROWS = [(name, name) for name, _, _ in model.EXPERIMENTS]
NO_MOVE_ROWS = [("Talk amount", "Talk amount"), (model.MAIN, "Word meter"), ("Human votes", "Human votes")]


def above_chance(ci):
    return "yes" if ci[0] > 0.5 else "no"


def results_table(scores):
    out = ["| Method | Within-game AUROC [95% CI] | CI above 0.50? | Minus talk amount [95% CI] | Brier [95% CI] |",
           "|---|---|---|---|---|"]
    for key, shown in MAIN_ROWS + EXPERIMENT_ROWS:
        r = scores[key]["auroc@100"]
        diff = scores["_differences"].get(key, {}).get("Talk amount")
        out.append("| " + " | ".join([
            shown, evaluate.fmt(r["auroc"], r["auroc_ci"]), above_chance(r["auroc_ci"]),
            evaluate.fmt(diff["diff"], diff["ci"], sign=True) if diff else "-",
            evaluate.fmt(r["brier"], r["brier_ci"])]) + " |")
    return "\n".join(out)


def humans_table(scores):
    """The like-for-like human comparison: games where no werewolf card moved,
    so the humans' target (wolf at the end) and ours (wolf at the start) agree."""
    out = ["| Method | Within-game AUROC [95% CI] | Minus human votes [95% CI] |", "|---|---|---|"]
    for key, shown in NO_MOVE_ROWS:
        r = scores[key]["no_move"]
        diff = (scores["_differences"].get(key, {}).get("Human votes")
                or scores["_differences"]["_phase4"].get(key, {}).get("minus_humans_no_move"))
        out.append("| " + " | ".join([
            shown, evaluate.fmt(r["auroc"], r["auroc_ci"]),
            evaluate.fmt(diff["diff"], diff["ci"], sign=True) if diff else "-"]) + " |")
    return "\n".join(out)


def blocks(scores, games, trajs):
    return {"results": results_table(scores), "humans": humans_table(scores),
            "worst": worst_games.table(games, trajs)}


# ---------- reading and writing README.md ----------

def block_pattern(name):
    return re.compile(rf"(<!-- {name}:start -->\n)(.*?)(\n<!-- {name}:end -->)", re.S)


def read_block(text, name):
    m = block_pattern(name).search(text)
    return m.group(2) if m else None


def scores_in(text):
    """Every three-decimal score in a text, without its sign."""
    return re.findall(r"(?<![\d.])0\.\d{3}(?!\d)", text)


def main():
    games = loader.load_games()
    folds = splits.make_folds(games)
    scores = json.loads((loader.ROOT / "results" / "scores.json").read_text(encoding="utf-8"))
    trajs = {"Talk amount": evaluate.cross_val(games, folds, baselines.fit_talk),
             model.MAIN: evaluate.cross_val(games, folds, model.fit_tfidf)}
    text = README.read_text(encoding="utf-8")
    for name, table in blocks(scores, games, trajs).items():
        assert read_block(text, name) is not None, f"README.md has no '{name}' block"
        text = block_pattern(name).sub(lambda m: m.group(1) + table + m.group(3), text)
    README.write_text(text, encoding="utf-8", newline="\n")
    print("Updated the tables in README.md")


if __name__ == "__main__":
    main()
