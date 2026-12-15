"""Phase 5: build the data for the static demo page in app/.

    python src/export_app.py

Writes app/data.js (window.LIAR_DATA) and app/fonts.css. Neither is committed.
Then open app/index.html with a double-click.

Every game is scored by the models of the one fold that did not train on it:
  Word meter  the Phase 3 model: TF-IDF + LR line probabilities fed into the
              belief engine (SPEC's update rule), only the speaker moves.
  Talk meter  the talk-amount model (lines and words relative to an equal
              share), held at the base rate for the first TALK_HOLD lines.
Both start at the fold's training wolf rate.

Real player names never reach data.js: players become the design's six
characters, and the script stops if any real name is left in the text.
"""
import base64
import json
import random
import re
import sys
import zlib
from difflib import SequenceMatcher
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import baselines  # noqa: E402
import loader  # noqa: E402
import model  # noqa: E402
import splits  # noqa: E402

APP = loader.ROOT / "app"
CAST = ("Mirela", "Osk", "Tamsin", "Bram", "Junie", "Hollis")
TALK_HOLD = 10          # lines before the Talk meter leaves the base rate
TELL_MIN_MOVE = 0.005   # a line must move the Word meter by 0.5 points to get highlights
TELL_MAX = 3            # at most this many highlighted words in a line
TELL_SHARE = 0.25       # ...each at least this share of the strongest one
TOKEN = re.compile(r"(?u)\b\w+\b")   # the TF-IDF token pattern
CARD_BEFORE = re.compile(r"\b(the|a|an)\s+$", re.I)
FONTS = [("Special Elite", "400", "SpecialElite-Regular.woff2"),
         ("Courier Prime", "400", "CourierPrime-400.woff2"),
         ("Courier Prime", "700", "CourierPrime-700.woff2"),
         ("Bitter", "100 900", "Bitter-Variable.woff2")]
# Short forms and misspellings of players that the loader's list misses, found
# by searching each game's text for words close to its players' names.
EXTRA_FORMS = {"Meghan": {"Meg"}, "Caitlynn": {"Cait"}, "Mitchell": {"Mithell", "Michelle"}, "Laura": {"Lauren"}}
SHOWN_AUROC = {"talk": ("Talk amount", 0.570), "word": (model.MAIN, 0.555), "humans": ("Human votes", 0.591)}


# ---------- names ----------

def all_real_names(games):
    """Every player name and nickname in the dataset."""
    names = {n for g in games for n in g["players"]}
    names |= set(loader.TEXT_NAME_ALIASES) - {"Jordan1", "Jordan2"}
    for g in games:
        for forms in seat_forms(g["players"]).values():
            names |= forms
    return names


def seat_forms(players):
    """The loader's name forms per seat, plus EXTRA_FORMS."""
    forms = loader.seat_name_forms(players)
    for i, fs in forms.items():
        fs |= EXTRA_FORMS.get(players[i], set())
    return forms


def name_regex(forms):
    # Whole words in any case. A hyphen before the name blocks it ("robber-ed" is
    # not Ed); a hyphen after it does not ("So Justin-" is a cut-off name).
    alts = "|".join(re.escape(f) for f in sorted(forms, key=len, reverse=True))
    return re.compile(r"(?<![\w-])(" + alts + r")(?!\w)", re.I)


def is_card(text, m):
    """'the Hunter' is the role card, not a player called Hunter."""
    return m.group(1).lower() == "hunter" and bool(CARD_BEFORE.search(text[: m.start()]))


def names_in(game, real_names):
    """Real names to look for in this game. 'Hunter' is a player's name only
    in games with a player called Hunter (as in the loader); everywhere else
    it is the role card."""
    return {n for n in real_names if n.lower() != "hunter" or "Hunter" in game["players"]}


def renamer(game, cast, real_names):
    """Function that rewrites a line for display: seated players become their
    character, a moderator becomes 'Moderator', anyone else '[name]'."""
    target = {n.lower(): "[name]" for n in names_in(game, real_names)}
    forms = seat_forms(game["players"])
    seat_char = {}
    k = 0
    for i, sc in enumerate(game["scored"]):
        if sc:
            seat_char[i] = cast[k]
            k += 1
    # Nicknames first, then each player's own name, so an own name wins.
    for own in (False, True):
        for i, fs in forms.items():
            who = seat_char.get(i, "Moderator")
            for f in fs:
                if (f == game["players"][i]) == own:
                    target[f.lower()] = who
    pattern = name_regex(target)

    def rename(text):
        def sub(m):
            if is_card(text, m):
                return m.group(0)
            return target[m.group(1).lower()]
        return pattern.sub(sub, text)
    return rename


def leftover_names(text, pattern):
    return [m.group(1) for m in pattern.finditer(text) if not is_card(text, m)]


# ---------- which words moved the Word meter ----------

def word_scores(masked, row, names, coef):
    """Each word's push on the line's log-odds: its unigram contribution plus
    half of every bigram it is in (tf-idf value x coefficient)."""
    toks = [m.group().lower() for m in TOKEN.finditer(masked)]
    score = np.zeros(len(toks))
    for f, x in zip(row.indices, row.data):
        c = x * coef[f]
        parts = names[f].split(" ")
        if len(parts) == 1:
            hits = [i for i, t in enumerate(toks) if t == parts[0]]
            for i in hits:
                score[i] += c / len(hits)
        else:
            hits = [i for i in range(len(toks) - 1) if toks[i] == parts[0] and toks[i + 1] == parts[1]]
            for i in hits:
                score[i] += c / len(hits) / 2
                score[i + 1] += c / len(hits) / 2
    return toks, score


def align(masked_toks, shown):
    """Map token positions of the model's text (names as PLAYER) to token
    spans of the shown text (names as characters)."""
    stand_in = {c.lower() for c in CAST} | {"moderator", "name"}
    d = [(m.group().lower(), m.start(), m.end()) for m in TOKEN.finditer(shown)]
    norm = ["player" if t in stand_in else t for t, _, _ in d]
    out = {}
    for op, a0, a1, b0, b1 in SequenceMatcher(None, masked_toks, norm, autojunk=False).get_opcodes():
        if op == "equal" or (op == "replace" and a1 - a0 == b1 - b0):
            for k in range(a1 - a0):
                out[a0 + k] = (d[b0 + k][1], d[b0 + k][2], b0 + k)
    return out


def mark_tells(shown, masked, row, names, coef, move):
    """Wrap the words that moved the meter in [[ ]], the design's markup."""
    if abs(move) < TELL_MIN_MOVE:
        return shown, 0
    toks, score = word_scores(masked, row, names, coef)
    push = score * np.sign(move)
    order = [i for i in np.argsort(-push) if push[i] > 0][:TELL_MAX]
    if not order:
        return shown, 0
    keep = [i for i in order if push[i] >= TELL_SHARE * push[order[0]]]
    where = align(toks, shown)
    spans = sorted(where[i] for i in keep if i in where)
    if not spans:
        return shown, 0
    merged = []
    for s, e, k in spans:
        if merged and merged[-1][2] == k - 1:
            merged[-1] = (merged[-1][0], e, k)
        else:
            merged.append((s, e, k))
    out = shown
    for s, e, _ in reversed(merged):
        out = out[:s] + "[[" + out[s:e] + "]]" + out[e:]
    return out, len(spans)


def mentions(shown, speaker, chars):
    """Where the line names another player: (seat, character offset)."""
    out = []
    for seat, name in enumerate(chars):
        if seat == speaker:
            continue
        for m in re.finditer(r"(?<![\w-])" + name + r"(?!\w)", shown):
            out.append([seat, m.start()])
    return sorted(out, key=lambda x: x[1])


# ---------- the export ----------

def export_game(g, case_id, word_traj, talk_traj, prior, m, real_names, stats):
    rng = random.Random(zlib.crc32(g["game_id"].encode()))
    cast = list(CAST)
    rng.shuffle(cast)
    seats = [i for i, s in enumerate(g["scored"]) if s]
    new = {old: k for k, old in enumerate(seats)}
    chars = cast[: len(seats)]
    rename = renamer(g, chars, real_names)
    check = name_regex(names_in(g, real_names))

    names = m["feats"].own.get_feature_names_out()
    coef = m["clf"].coef_[0]
    X = m["feats"].transform([g]).tocsr() if g["lines"] else None
    assert X is None or X.shape[1] == len(names), "base view must have own-text features only"

    lines = []
    for t, ln in enumerate(g["lines"]):
        spk = ln["speaker"]
        assert spk in new, "a moderator line reached the model"
        shown = rename(ln["raw_text"]).replace("[[", "[ [").replace("]]", "] ]")
        move = word_traj[t + 1][spk] - word_traj[t][spk]
        left = leftover_names(shown, check)
        assert not left, f"real name left in case {case_id}: {left}"
        text, n_tells = mark_tells(shown, ln["text"], X[t], names, coef, move)
        stats["tells"] += n_tells > 0
        lines.append({"who": new[spk], "text": text, "names": mentions(shown, new[spk], chars)})

    talk = np.array(talk_traj, dtype=float)
    talk[: TALK_HOLD + 1] = prior   # rows 0..10 = after 0..10 lines
    votes = [new.get(g["votes"][i]) if g["votes"][i] is not None else None for i in seats]
    return {
        "id": case_id,
        "players": chars,
        "lines": lines,
        "wolves": [new[i] for i in seats if g["is_wolf"][i]],
        "votes": votes,
        "base": round(prior, 4),
        "word": np.round(np.asarray(word_traj)[:, seats], 4).tolist(),
        "talk": np.round(talk[:, seats], 4).tolist(),
    }


def case_numbers(n_games):
    """Game index -> case number 1..n. Shuffled with a fixed seed, so the case
    number says nothing about the recording or the fold."""
    order = list(range(n_games))
    random.Random(0).shuffle(order)
    return {gi: k + 1 for k, gi in enumerate(order)}


def read_data(path=None):
    """The written app/data.js as a dict."""
    text = (path or APP / "data.js").read_text(encoding="utf-8")
    head = "window.LIAR_DATA = "
    return json.loads(text[text.index(head) + len(head):].strip().rstrip(";"))


def write_fonts():
    src = APP / "fonts"
    rules = []
    for family, weight, file in FONTS:
        b64 = base64.b64encode((src / file).read_bytes()).decode()
        rules.append(f'@font-face {{ font-family: "{family}"; font-weight: {weight}; font-display: swap; '
                     f'src: url(data:font/woff2;base64,{b64}) format("woff2"); }}')
    # Embedded, because some browsers refuse font files next to a page opened from disk.
    (APP / "fonts.css").write_text("/* generated by src/export_app.py from app/fonts/ */\n" + "\n".join(rules) + "\n",
                                   encoding="utf-8")


def main():
    games = loader.load_games()
    folds = splits.make_folds(games)
    real = all_real_names(games)
    scores = json.loads((loader.ROOT / "results" / "scores.json").read_text(encoding="utf-8"))
    meta = {}
    for key, (name, shown) in SHOWN_AUROC.items():
        r = scores[name]["auroc@100"]
        assert round(r["auroc"], 3) == shown, f"{name}: scores.json has {r['auroc']:.3f}, page says {shown}"
        meta[key] = {"auroc": round(r["auroc"], 3), "ci": [round(x, 3) for x in r["auroc_ci"]],
                     "games": r["n_games_auroc"]}

    case_of = case_numbers(len(games))
    out = [None] * len(games)
    stats = {"tells": 0}
    for k in range(splits.N_FOLDS):
        tr, te = splits.train_test_indices(folds, k)
        train = [games[i] for i in tr]
        word = model.fit_tfidf(train)
        talk = baselines.fit_talk(train)
        m = word.model
        print(f"fold {k}: {len(te)} test games, C={m['C']}, alpha={word.info['alpha']}, prior={m['prior']:.3f}")
        for i in te:
            g = games[i]
            out[case_of[i] - 1] = export_game(g, case_of[i], word(g), talk(g), m["prior"], m, real, stats)

    for case in out:
        assert set(case["players"]) <= set(CAST)
    data = {"cases": out, "auroc": meta, "talkHold": TALK_HOLD}
    APP.mkdir(exist_ok=True)
    body = json.dumps(data, separators=(",", ":"), ensure_ascii=False)
    (APP / "data.js").write_text("/* generated by src/export_app.py: out-of-fold predictions, not committed */\n"
                                 "window.LIAR_DATA = " + body + ";\n", encoding="utf-8")
    write_fonts()
    n_lines = sum(len(c["lines"]) for c in out)
    print(f"Wrote app/data.js: {len(out)} cases, {n_lines} lines, {stats['tells']} lines with highlighted words, "
          f"{sum('[name]' in ln['text'] for c in out for ln in c['lines'])} lines with a [name], "
          f"{(APP / 'data.js').stat().st_size / 1e6:.1f} MB")
    print("Wolves per case:", {w: sum(len(c['wolves']) == w for c in out) for w in (0, 1, 2)})


if __name__ == "__main__":
    main()
