"""Final check. Run this before pushing:

    python verify.py

Prints PASS or FAIL for the six checks in AGENTS.md and exits with 0 only if
all six pass. On a fresh clone it first downloads the text data (about 7 MB)
and builds the processed games and the demo data, because most tests need them.

Everything is recomputed from data/raw. Nothing is written except the files
that are missing or out of date under data/ and app/ (both ignored by Git).
"""
import json
import random
import re
import statistics
import subprocess
import sys
import time
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))
import baselines  # noqa: E402
import evaluate  # noqa: E402
import loader  # noqa: E402
import metrics  # noqa: E402
import model  # noqa: E402
import readme_tables  # noqa: E402
import splits  # noqa: E402

APP_DATA = ROOT / "app" / "data.js"

# Check 4. One shuffle's AUROC is noisy (standard deviation about 0.04), so many
# are averaged. The mean of 20 is then good to about 0.01.
N_SHUFFLES = 20
SHUFFLE_TOLERANCE = 0.02
SHUFFLE_METHODS = {"Talk amount": baselines.fit_talk, model.MAIN: model.fit_tfidf}
# Roles and votes. Models are given games without these, so reading one crashes.
ANSWERS = ("start_roles", "end_roles", "votes", "is_minion", "wolf_card_moved")

# Check 5. Largest rise allowed over the last quarter of the game.
MAX_LAST_JUMP = 0.03

# Check 2. The same video under two names would put one game in train and test.
SHARED_LINES_LIMIT = 5
LONG_LINE_WORDS = 8

# Two or three processes fit in the memory of a small laptop.
WORKERS = 3


# ---------- setup ----------

def prepare():
    """Download and build whatever is missing or out of date."""
    if not (loader.RAW / "Ego4D" / "split" / "train.json").exists():
        print("Setup: downloading the text data (about 7 MB) ...", flush=True)
        import download
        download.main()
    processed = loader.PROCESSED / "games.json"
    if not processed.exists():
        print("Setup: building data/processed/games.json ...", flush=True)
        loader.write_games()
    if not APP_DATA.exists() or APP_DATA.stat().st_mtime < processed.stat().st_mtime:
        print("Setup: building the demo data, about a minute ...", flush=True)
        subprocess.run([sys.executable, str(ROOT / "src" / "export_app.py")], check=True,
                       stdout=subprocess.DEVNULL)


# ---------- slow work, done in other processes ----------

def rerun_main_experiment():
    """The whole scoreboard again, without writing any file."""
    scores, trajs, lines = evaluate.run(write=False)
    games = loader.load_games()
    return {
        "scores": scores,
        "scoreboard": "\n".join(lines) + "\n",
        "blocks": readme_tables.blocks(scores, games, trajs),
        "n_rows": {name: {gid: len(t) for gid, t in by_game.items()} for name, by_game in trajs.items()},
    }


def shuffle_labels(games, seed):
    """Deal the wolf labels again among the players of each game. The number of
    wolves in a game stays the same; who they are becomes chance."""
    rng = random.Random(seed)
    out = []
    for g in games:
        seats = [i for i, s in enumerate(g["scored"]) if s]
        labels = [g["is_wolf"][i] for i in seats]
        rng.shuffle(labels)
        wolf = [0] * len(g["players"])
        for i, w in zip(seats, labels):
            wolf[i] = w
        out.append({k: v for k, v in g.items() if k not in ANSWERS} | {"is_wolf": wolf})
    return out


def shuffled_auroc(seed):
    """Train and score everything again on one shuffle of the labels."""
    games = shuffle_labels(loader.load_games(), seed)
    folds = splits.make_folds(games)
    return {name: metrics.mean_auroc(metrics.per_game_table(games, evaluate.cross_val(games, folds, fit)))
            for name, fit in SHUFFLE_METHODS.items()}


# ---------- the checks: each returns (problems, what was checked) ----------

def check_tests():
    r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-rs", "-p", "no:cacheprovider", str(ROOT / "tests")],
                       cwd=ROOT, capture_output=True, text=True)
    lines = r.stdout.strip().splitlines() or r.stderr.strip().splitlines() or ["no output from pytest"]
    problems = []
    if r.returncode != 0:
        problems += [ln for ln in lines if ln.startswith(("FAILED", "ERROR"))] or lines[-5:]
    # A skipped test has checked nothing, so it does not count as a pass.
    if "skipped" in lines[-1]:
        problems += ["some tests were skipped"] + [ln for ln in lines if ln.startswith("SKIPPED")]
    return problems, lines[-1]


def check_folds(games):
    folds = splits.make_folds(games)
    problems = []
    trained_on = []

    def spy(train_games, seed=0):
        # Records what a method is really given to train on.
        trained_on.append({g["recording"] for g in train_games})
        return baselines.fit_prior(train_games)

    evaluate.cross_val(games, folds, spy)
    for k, train in enumerate(trained_on):
        test = {g["recording"] for g, f in zip(games, folds) if f == k}
        problems += [f"fold {k}: {r} is in train and test" for r in sorted(train & test)]
        # The folds inside the training data, used for tuning.
        inner_games = [g for g, f in zip(games, folds) if f != k]
        inner = splits.inner_folds(inner_games, n_folds=model.INNER_FOLDS)
        for j in range(model.INNER_FOLDS):
            a = {g["recording"] for g, f in zip(inner_games, inner) if f != j}
            b = {g["recording"] for g, f in zip(inner_games, inner) if f == j}
            problems += [f"fold {k}, inner fold {j}: {r} is in train and test" for r in sorted(a & b)]
    if len(trained_on) != splits.N_FOLDS or set(folds) != set(range(splits.N_FOLDS)):
        problems.append(f"expected {splits.N_FOLDS} folds, got {len(trained_on)}")

    said_in = defaultdict(set)
    for g in games:
        for ln in g["lines"]:
            words = re.findall(r"\w+", ln["raw_text"].lower())
            if len(words) >= LONG_LINE_WORDS:
                said_in[" ".join(words)].add(g["recording"])
    shared = defaultdict(int)
    for recs in said_in.values():
        recs = sorted(recs)
        for i, a in enumerate(recs):
            for b in recs[i + 1:]:
                shared[a, b] += 1
    problems += [f"{a} and {b} share {n} long lines: the same video twice?"
                 for (a, b), n in shared.items() if n >= SHARED_LINES_LIMIT]
    n_rec = len({g["recording"] for g in games})
    return problems, (f"{n_rec} recordings, {splits.N_FOLDS} folds and {model.INNER_FOLDS} tuning folds in each; "
                      f"no two recordings share more than {max(shared.values(), default=0)} long lines")


def check_vote(games, rerun):
    problems = []
    if games != loader.build_games():
        problems.append("data/processed/games.json is out of date: run python src/loader.py")
    raw_games = {g["game_id"]: g for g in loader.load_split_games()}
    n_lines = n_calls = 0
    for g in games:
        gid = g["game_id"]
        source = {ln["Rec_Id"]: ln["utterance"].strip() for ln in raw_games[gid]["Dialogue"]}
        start = g["start_rec_id"] or 0
        cut = float("inf") if g["cut_rec_id"] is None else g["cut_rec_id"]
        # Read straight from the raw transcript, not from the loader's result.
        calls = [rec for rec, spk, text in loader.read_raw_lines(raw_games[gid])
                 if spk.lower() in loader.NARRATORS and loader.APP_CALL.search(text) and rec >= start]
        n_calls += bool(calls)
        vote = min(calls + [cut])
        n_lines += len(g["lines"])
        late = [ln["rec_id"] for ln in g["lines"] if ln["rec_id"] >= vote]
        early = [ln["rec_id"] for ln in g["lines"] if ln["rec_id"] < start]
        if late:
            problems.append(f"{gid}: lines {late[:5]} are at or after the vote at {vote}")
        if early:
            problems.append(f"{gid}: lines {early[:5]} are from an earlier game")
        if any(source.get(ln["rec_id"]) != ln["raw_text"] for ln in g["lines"]):
            problems.append(f"{gid}: a line does not match the raw data")
        # One row per line plus the starting row: the models read these lines and no more.
        for name, rows in rerun["n_rows"].items():
            if rows[gid] != len(g["lines"]) + 1:
                problems.append(f"{gid}: {name} scored {rows[gid] - 1} lines, not {len(g['lines'])}")
    n_cut = sum(g["cut_rec_id"] is not None for g in games)
    return problems, (f"{n_lines} lines in {len(games)} games, all before the vote ({n_cut} games have a cut point, "
                      f"{n_calls} an app vote call in the raw transcript)")


def check_shuffled(runs):
    problems, said = [], []
    for name in SHUFFLE_METHODS:
        vals = [r[name] for r in runs]
        mean = sum(vals) / len(vals)
        sd = statistics.pstdev(vals)
        said.append(f"{name} {mean:.3f} (one shuffle varies by {sd:.3f})")
        if abs(mean - 0.5) > SHUFFLE_TOLERANCE:
            problems.append(f"{name}: {mean:.3f} is more than {SHUFFLE_TOLERANCE} from 0.50")
    return problems, f"mean of {len(runs)} shuffles: " + ", ".join(said)


def check_no_jump(scores):
    problems, said = [], []
    names = [m[0] for m in evaluate.method_list() if m[3] and m[0] not in (evaluate.RANDOM, "Prior only")]
    for name in names:
        a = [scores[name][f"auroc@{int(100 * f)}"]["auroc"] for f in metrics.FRACTIONS]
        if a[3] - a[2] > MAX_LAST_JUMP:
            problems.append(f"{name}: jumps from {a[2]:.3f} at 75% to {a[3]:.3f} at 100%")
        said.append(f"{name}: " + " ".join(f"{x:.3f}" for x in a))
    return problems, "AUROC at 25%, 50%, 75%, 100% of the game\n" + "\n".join("         " + s for s in said)


def check_readme(rerun):
    problems = []
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    for name, fresh in rerun["blocks"].items():
        written = readme_tables.read_block(readme, name)
        if written is None:
            problems.append(f"README.md has no '{name}' block")
        elif written != fresh:
            for old, new in zip(written.splitlines(), fresh.splitlines()):
                if old != new:
                    problems.append(f"README '{name}' says:  {old}\n         re-run gives: {new}")
            if len(written.splitlines()) != len(fresh.splitlines()):
                problems.append(f"README '{name}' has a different number of rows")
    # Scores quoted in the README's own sentences must come from the re-run too.
    known = set(readme_tables.scores_in(rerun["scoreboard"] + "\n".join(rerun["blocks"].values())))
    quoted = readme_tables.scores_in(readme)
    problems += [f"README quotes {x}, which the re-run does not give" for x in sorted(set(quoted) - known)]
    if (ROOT / "results" / "scoreboard.md").read_text(encoding="utf-8") != rerun["scoreboard"]:
        problems.append("results/scoreboard.md differs from the re-run")
    return problems, f"{len(rerun['blocks'])} tables and {len(quoted)} quoted scores in README.md match the re-run"


# ---------- run everything ----------

def attempt(check, *args):
    """A check that crashes has not passed."""
    try:
        return check(*[a() if callable(a) else a for a in args])
    except Exception as e:  # noqa: BLE001
        return [f"{type(e).__name__}: {e}"], "crashed"


def main():
    t0 = time.time()
    try:
        prepare()
    except Exception as e:  # noqa: BLE001
        print(f"FAIL  setup: {type(e).__name__}: {e}")
        print("None of the six checks could run.")
        return 1
    games = loader.load_games()
    print(f"Running six checks on {len(games)} games. The slow part retrains every model.\n", flush=True)

    n_failed = 0

    def report(number, title, outcome):
        nonlocal n_failed
        problems, checked = outcome
        n_failed += bool(problems)
        print(f"{'FAIL' if problems else 'PASS'}  {number}. {title}\n      {checked}")
        for p in problems[:10]:
            print(f"      - {p}")
        if len(problems) > 10:
            print(f"      - and {len(problems) - 10} more")
        print(flush=True)

    with ProcessPoolExecutor(max_workers=WORKERS) as pool:
        rerun = pool.submit(rerun_main_experiment)
        shuffles = [pool.submit(shuffled_auroc, seed) for seed in range(N_SHUFFLES)]
        report(1, "All tests pass", attempt(check_tests))
        report(2, "No recording is in both train and test", attempt(check_folds, games))
        report(3, "No line after the vote is in the model input", attempt(check_vote, games, rerun.result))
        report(4, "With shuffled wolf labels, AUROC falls to about 0.50",
               attempt(check_shuffled, lambda: [s.result() for s in shuffles]))
        report(5, "No sudden AUROC jump at the end of the game",
               attempt(check_no_jump, lambda: rerun.result()["scores"]))
        report(6, "A re-run gives the numbers in README.md", attempt(check_readme, rerun.result))

    print(f"{6 - n_failed} of 6 checks passed in {(time.time() - t0) / 60:.1f} minutes.")
    print("Safe to push." if n_failed == 0 else "Do not push yet.")
    return 1 if n_failed else 0


if __name__ == "__main__":
    sys.exit(main())
