"""Phase 0 report: numbers for DATA_CARD.md and results/endings.md.

Run `python src/data_report.py`. Everything printed here is computed from
data/raw and data/processed, so the data card can be re-checked.
"""
import collections
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import loader  # noqa: E402

RESULTS = loader.ROOT / "results"
N_SAMPLE = 20
TAIL = 15
SEED = 0


def summary(games, raw_games):
    out = []
    p = out.append
    p(f"Games loaded: {len(games)} "
      f"({sum(g['source'] == 'youtube' for g in games)} YouTube, "
      f"{sum(g['source'] == 'ego4d' for g in games)} Ego4D); Avalon skipped")
    wolves = collections.Counter(
        sum(w for w, s in zip(g["is_wolf"], g["scored"]) if s) for g in games)
    p(f"Starting wolves among players per game: {dict(sorted(wolves.items()))}")
    for src in ("youtube", "ego4d"):
        c = collections.Counter(sum(g["is_wolf"]) for g in games if g["source"] == src)
        p(f"  {src}: {dict(sorted(c.items()))}")
    players = sum(sum(g["scored"]) for g in games)
    n_wolf = sum(sum(w for w, s in zip(g["is_wolf"], g["scored"]) if s) for g in games)
    p(f"Scored players: {players}; wolves {n_wolf} ({n_wolf / players:.1%}); "
      f"minions {sum(sum(g['is_minion']) for g in games)}; "
      f"moderators (not scored) {sum(not s for g in games for s in g['scored'])}")
    p(f"Players per game: {dict(sorted(collections.Counter(sum(g['scored']) for g in games).items()))}")

    rec_splits = collections.defaultdict(set)
    for g in games:
        rec_splits[g["recording"]].add(g["official_split"])
    multi = sorted(r for r, s in rec_splits.items() if len(s) > 1)
    p(f"Recordings: {len(rec_splits)}; in more than one official split: {len(multi)}")
    for r in multi:
        n = sum(g["recording"] == r for g in games)
        p(f"  {r} -> {sorted(rec_splits[r])} ({n} games)")

    n_lines = sum(len(g["Dialogue"]) for g in raw_games)
    odd = collections.Counter()
    odd_games = 0
    for g in raw_games:
        names = set(g["playerNames"])
        c = collections.Counter(l["speaker"] for l in g["Dialogue"] if l["speaker"] not in names)
        odd.update(c)
        odd_games += bool(c)
    p(f"Dialogue lines in split JSON: {n_lines}; speaker not in playerNames: "
      f"{sum(odd.values())} lines in {odd_games} games")
    p(f"  by speaker: {dict(odd.most_common())}")
    p(f"Lines dropped as non-player after fixing aliases (incl. moderators): "
      f"{sum(g['n_dropped_non_player'] for g in games)}")

    moved = [g for g in games if g["wolf_card_moved"]]
    p(f"Games where a werewolf card moved: {len(moved)} of {len(games)}")
    p(f"Games with a wolf among players and no wolf card moved: "
      f"{sum(1 for g in games if not g['wolf_card_moved'] and sum(g['is_wolf']) > 0)}")

    cut_games = [g for g in games if g["n_dropped_after_cut"] > 0]
    p(f"Vote cut: {sum(g['n_dropped_after_cut'] for g in games)} lines dropped in "
      f"{len(cut_games)} games; {sum(g['cut_reason'].startswith('manual') for g in games)} "
      f"cut points set by hand")
    two = [g for g in games if g["n_dropped_before_start"] > 0]
    p(f"Earlier game in the same transcript: {sum(g['n_dropped_before_start'] for g in two)} lines dropped in "
      f"{len(two)} game ({', '.join(g['game_id'] for g in two)})")
    reasons = collections.Counter(g["cut_reason"].split(":")[0] + ":" + g["cut_reason"].split(":")[1].split()[0]
                                  if g["cut_reason"].count(":") >= 2 else g["cut_reason"].split(":")[0]
                                  for g in games)
    p(f"  cut rule used: {dict(reasons.most_common())}")
    n_model = [len(g["lines"]) for g in games]
    p(f"Model lines: {sum(n_model)}; per game min {min(n_model)}, "
      f"median {sorted(n_model)[len(n_model) // 2]}, max {max(n_model)}")
    wl = sum(1 for g in games for l in g["lines"] if g["is_wolf"][l["speaker"]])
    p(f"Share of model lines spoken by a starting wolf: {wl / sum(n_model):.3f}")
    votes = sum(1 for g in games for v in g["votes"] if v is not None)
    p(f"Valid votes for a player: {votes} of {sum(len(g['votes']) for g in games)}")
    return out


def endings(games, raw_games):
    rng = random.Random(SEED)
    by_id = {g["game_id"]: g for g in games}
    sample = rng.sample(raw_games, N_SAMPLE)
    out = ["# Endings of 20 random games", "",
           f"Sample drawn with `random.Random({SEED}).sample(games, {N_SAMPLE})` over all 191 games "
           f"(`python src/data_report.py`). The last {TAIL} lines of each game are shown as they "
           "appear in the split JSON. `----- CUT -----` marks the vote; lines below it are dropped "
           "from all model input. Narrator lines (`Audio`, `Automated`, ...) are dropped anyway.",
           "",
           "How the cut is found (`src/loader.py`, `detect_cut`):",
           "- Both sources: the app calling the vote (`Time is up`, `Vote`), read from the raw "
           "transcript, a narrator speaker, or a player reading the app aloud.",
           "- Ego4D only: a player countdown (`three, two`) or an outcome remark (`town wins`, "
           "`bad news`, `I knew it`, `dies`) in the last 20 lines. Ego4D recordings keep running "
           "into the role reveal; the YouTube clips were trimmed at the vote by the dataset authors.",
           "- All 40 Ego4D endings and every YouTube cut were then read by hand; "
           "18 cut points were corrected in `src/cut_overrides.csv` with a reason each.",
           ""]
    n_eg = sum(g["source"] == "ego4d" for g in sample)
    out.append(f"Sample has {N_SAMPLE - n_eg} YouTube and {n_eg} Ego4D games.")
    out.append("")
    for g in sample:
        p = by_id[g["game_id"]]
        cut = p["cut_rec_id"]
        d = g["Dialogue"]
        out.append(f"## {g['game_id']}")
        out.append("")
        out.append(f"Cut: {'none, whole transcript kept' if cut is None else f'Rec_Id {cut}'} "
                   f"({p['cut_reason']}); dropped {p['n_dropped_after_cut']} lines.")
        out.append("")
        out.append("```")
        marked = False
        for ln in d[-TAIL:]:
            if cut is not None and ln["Rec_Id"] >= cut and not marked:
                out.append("----- CUT -----")
                marked = True
            text = ln["utterance"].replace("\n", " ")
            out.append(f"{ln['Rec_Id']:>4} {ln['speaker']}: {text}")
        if not marked:
            out.append("----- CUT ----- (end of transcript)" if cut is None or cut > d[-1]["Rec_Id"]
                       else "----- CUT ----- (earlier than these lines)")
        out.append("```")
        out.append("")
    out.append("## Cut point of every game")
    out.append("")
    out.append("| game | cut Rec_Id | lines dropped | how |")
    out.append("|---|---|---|---|")
    for g in games:
        cut = "none" if g["cut_rec_id"] is None else g["cut_rec_id"]
        reason = g["cut_reason"].replace("|", "/")
        out.append(f"| {g['game_id']} | {cut} | {g['n_dropped_after_cut']} | {reason} |")
    return out


def main():
    games = loader.write_games()
    raw_games = loader.load_split_games()
    lines = summary(games, raw_games)
    print("\n".join(lines))
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "endings.md").write_text("\n".join(endings(games, raw_games)) + "\n", encoding="utf-8")
    print("Wrote results/endings.md")


if __name__ == "__main__":
    main()
