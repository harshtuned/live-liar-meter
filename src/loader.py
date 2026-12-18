"""Load the One Night Werewolf games, cut them at the vote, mask names.

Run `python src/loader.py` to write data/processed/games.json.

Source of truth is the authors' split JSONs (they already drop the app
narrator lines). The raw transcripts are read only to (a) find narrator vote
cues like "Time is up" and (b) tell apart the two players called Jordan.
"""
import csv
import glob
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"
OVERRIDES = ROOT / "src" / "cut_overrides.csv"

WOLF = "Werewolf"
MINION = "Minion"
# Not a playing seat: the moderator runs the night and is never a candidate.
NON_PLAYING_ROLES = {"Moderator"}

# Speakers that are machines or crowd noise, never a player.
NARRATORS = {
    "audio", "automated", "timer", "game audio", "siri", "siri voice",
    "voiceover", "twitch alert",
}
# Transcription typos and nicknames seen in the speaker field.
SPEAKER_ALIASES = {"Mitch": "Mitchell", "Mithcell": "Mitchell", "Jus": "Justin"}

# Extra forms of names that show up inside utterances. These are masked too
# so the model cannot learn who people are from nicknames.
TEXT_NAME_ALIASES = [
    "Mitch", "Mitchel", "Mithcell", "Jess", "Jessie", "Daniel", "Danny", "Dan",
    "Kev", "Seb", "Sebastia", "Aaron", "Caitlin", "Caitlyn", "Kaitlyn", "Katelyn",
    "Kayla", "Kaylan", "Kaelin", "Jake", "Zach", "Matthew", "Michael", "Mikey",
    "Jordan1", "Jordan2", "Sukesh", "Haack", "Alysia", "Elliott", "Megan",
    "Meagan", "Clinton", "Ty", "Pauly", "Jim", "Jimmy", "Brent", "Alban",
    "Seanson", "Ash",
    # Missed until Phase 5 (bug fix, see DECISIONS.md 2026-12-16).
    "Meg", "Cait", "Mithell", "mithell", "Michelle", "Lauren",
]

# --- vote cut detection -----------------------------------------------------
# The vote is simultaneous pointing. Anything after it (role flips, "town
# wins") would leak the answer, so every game is cut at the first sign of it.
NARRATOR_VOTE = re.compile(r"time is up|time's up|times up|\bvote\b", re.I)
COUNTDOWN = re.compile(r"\b(three|3)\b[\s,.!\-]+(two|2)\b", re.I)
OUTCOME = re.compile(
    r"\b(town|village|villagers|werewolf|werewolves|wolves|center|tanner)\s+wins?\b"
    r"|\bi win\b|\bwe win\b|\bwe lost\b|\bbad news\b|\bknew it\b"
    r"|\bdies\b|\bdied\b|\byou're dead\b|\bgot killed\b|\bflip\b|\breveal",
    re.I,
)
# Player cues only count near the end: earlier they are rule talk
# ("if nobody gets two votes, nobody dies").
PLAYER_CUE_WINDOW = 20
NARRATOR_CUE_FRACTION = 0.6


def _raw_transcript_paths(game):
    if game["source"] == "youtube":
        name = game["recording"].replace(" ", "#")
        return [RAW / "Youtube" / "transcripts" / f"{name}_{game['Game_ID']}.txt"]
    pattern = str(RAW / "Ego4D" / "transcripts" / f"{game['recording']}_{game['Game_ID']}_*.txt")
    return [Path(p) for p in sorted(glob.glob(pattern))]


def read_raw_lines(game):
    """Raw transcript lines as (rec_id, speaker, text). rec_id is 1-based and
    matches Rec_Id in the split JSON (parts of an Ego4D game are concatenated)."""
    out = []
    lines = []
    for p in _raw_transcript_paths(game):
        lines += p.read_text(encoding="utf-8", errors="replace").splitlines()
    for i, ln in enumerate(lines, 1):
        m = re.match(r"^(.*?)\s*\((\d+:\d+(?::\d+)?)\)\s*:?\s?(.*)$", ln)
        if m:
            out.append((i, m.group(1).strip(), m.group(3)))
        else:
            out.append((i, "", ln))
    return out


def load_split_games():
    """All One Night games from the official split files. Avalon is skipped."""
    games = []
    for source, folder in (("youtube", "Youtube"), ("ego4d", "Ego4D")):
        for split in ("train", "val", "test"):
            path = RAW / folder / "split" / f"{split}.json"
            for g in json.loads(path.read_text(encoding="utf-8")):
                g = dict(g)
                g["source"] = source
                g["official_split"] = split
                g["recording"] = g["video_name"] if source == "youtube" else g["EG_ID"]
                g["game_id"] = f"{'YT' if source == 'youtube' else 'EG'}|{g['recording']}|{g['Game_ID']}"
                games.append(g)
    return games


def load_overrides():
    """Hand-checked cut points. See results/endings.md for how each was chosen."""
    out = {}
    if not OVERRIDES.exists():
        return out
    with OVERRIDES.open(encoding="utf-8") as f:
        for row in csv.DictReader(f):
            cut = row["cut_rec_id"].strip()
            out[row["game_id"]] = (None if cut in ("", "none") else int(cut), row["reason"])
    return out


APP_CALL = re.compile(r"^\W*(your )?(time is up|time's up|times up)", re.I)
NIGHT_START = re.compile(r"everyone,? close your eyes", re.I)
# YouTube clips were trimmed by the authors at the vote, so only a cue in the
# very last lines can be the vote itself; earlier "3, 2, 1" is rule talk.
YOUTUBE_COUNTDOWN_WINDOW = 3


def detect_cut(dialogue, raw_lines, source):
    """Rec_Id of the first line to drop, and why. None means keep everything.

    Both sources: the app calling the vote ("Time is up", "Vote") cuts.
    Ego4D only: a player countdown ("three, two, one") or an outcome remark
    ("town wins", "bad news") in the last lines also cuts, because Ego4D
    recordings keep running into the role reveal. Every cut was then checked
    by hand (src/cut_overrides.csv, results/endings.md).
    """
    candidates = []
    if not dialogue:
        return None, "empty"
    last_id = dialogue[-1]["Rec_Id"]
    first_id = dialogue[0]["Rec_Id"]
    narr_from = first_id + NARRATOR_CUE_FRACTION * (last_id - first_id)

    # App cues: from the raw transcript (YouTube app lines were removed from
    # the JSON), from narrator speakers left in the JSON (Ego4D), and from a
    # player reading the app out loud ("Time is up everyone. Three.").
    for rec_id, spk, text in raw_lines:
        if spk.lower() in NARRATORS and NARRATOR_VOTE.search(text) and rec_id >= narr_from:
            candidates.append((rec_id, f"narrator: {text.strip()[:40]}"))
            break
    for ln in dialogue:
        if ln["Rec_Id"] < narr_from:
            continue
        spk = ln["speaker"].strip().lower()
        text = ln["utterance"]
        if (spk in NARRATORS and NARRATOR_VOTE.search(text)) or APP_CALL.search(text):
            candidates.append((ln["Rec_Id"], f"narrator: {text.strip()[:40]}"))
            break

    window = PLAYER_CUE_WINDOW if source == "ego4d" else YOUTUBE_COUNTDOWN_WINDOW
    for ln in dialogue[-window:]:
        text = ln["utterance"]
        if COUNTDOWN.search(text):
            candidates.append((ln["Rec_Id"], f"countdown: {text.strip()[:40]}"))
            break
    if source == "ego4d":
        for ln in dialogue[-PLAYER_CUE_WINDOW:]:
            text = ln["utterance"]
            if OUTCOME.search(text):
                candidates.append((ln["Rec_Id"], f"outcome: {text.strip()[:40]}"))
                break

    if not candidates:
        return None, "no vote cue found; transcript ends at the vote"
    return min(candidates)


def detect_start(raw_lines, cut):
    """Rec_Id where the labelled game begins, or None to keep the beginning.

    One transcript holds two games back to back. If the app calls the vote and
    later starts a new night, everything before that night (an earlier game
    and its reveal) belongs to other roles than the ones in the labels.
    """
    voted = False
    start = None
    for rec_id, spk, text in raw_lines:
        if cut is not None and rec_id >= cut:
            break
        if spk.lower() not in NARRATORS:
            continue
        if APP_CALL.search(text):
            voted = True
        elif voted and NIGHT_START.search(text):
            start = rec_id  # the last one wins: a night can be re-dealt
    return start


def _name_pattern(names):
    names = sorted(set(n for n in names if n), key=len, reverse=True)
    # Possessives ("Mitch's") are masked along with the name.
    return re.compile(r"\b(" + "|".join(re.escape(n) for n in names) + r")(?:'s)?\b")


def build_name_masker(all_player_names):
    """Mask every player name in the dataset plus known nicknames.

    'Hunter' is both a player and a role card, so it is masked only in games
    where a player is called Hunter (the caller passes it in then).
    """
    base = set(all_player_names) | set(TEXT_NAME_ALIASES)
    base.discard("Hunter")
    return base


def mask_names(text, names_pattern):
    return names_pattern.sub("PLAYER", text)


def _vote_index(v, n):
    try:
        i = int(v)
    except (TypeError, ValueError):
        return None
    return i if 0 <= i < n else None


def _wolf_card_moved(start, end):
    # Moved if the set of seats holding a werewolf card changed overnight
    # (Robber, Troublemaker or Drunk touched one).
    s = {i for i, r in enumerate(start) if r == WOLF}
    e = {i for i, r in enumerate(end) if r == WOLF}
    return s != e


def seat_name_forms(players):
    """Every form of each seat's name seen in the transcripts (nicknames and
    misspellings). Seats whose name is shared by two players are left out:
    "Jordan" in the text cannot be resolved to one of them."""
    dup = {}
    for i, name in enumerate(players):
        dup.setdefault(name, []).append(i)
    out = {}
    for i, name in enumerate(players):
        forms = {name}
        if name == "Mitchell":
            forms |= {"Mitch", "Mitchel", "Mithcell", "Mithell", "mithell", "Michelle"}
        if name == "Danieal":
            forms |= {"Dan", "Daniel", "Danny"}
        if name == "Jessica":
            forms |= {"Jess", "Jessie"}
        if name == "Caitlynn":
            forms |= {"Caitlin", "Caitlyn", "Kaitlyn", "Katelyn", "Cait"}
        if name == "Erin":
            forms |= {"Aaron"} if "Aaron" not in players else set()
        if name == "Sebastian":
            forms |= {"Seb", "Sebastia"}
        if name == "Kevin":
            forms |= {"Kev"}
        if name == "Zack":
            forms |= {"Zach"}
        if name == "Jacob":
            forms |= {"Jake"}
        if name == "Mike":
            forms |= {"Michael", "Mikey"}
        if name == "Meghan":
            forms |= {"Meg"}
        if name == "Laura":
            forms |= {"Lauren"}
        if len(dup[name]) > 1:
            continue
        out[i] = forms
    return out


def process_game(g, overrides, base_names):
    players = list(g["playerNames"])
    n = len(players)
    start = list(g["startRoles"])
    end = list(g["endRoles"])
    raw = read_raw_lines(g)
    raw_speaker = {rec: spk for rec, spk, _ in raw}

    # Seat index for each speaker name. Two players called Jordan are told
    # apart by the raw transcript ("Jordan1", "Jordan2") in seat order.
    seat = {}
    dup_seats = {}
    for i, name in enumerate(players):
        dup_seats.setdefault(name, []).append(i)
    for name, idxs in dup_seats.items():
        if len(idxs) == 1:
            seat[name] = idxs[0]
        else:
            for k, i in enumerate(idxs, 1):
                seat[f"{name}{k}"] = i

    auto_cut, auto_reason = detect_cut(g["Dialogue"], raw, g["source"])
    if g["game_id"] in overrides:
        cut, reason = overrides[g["game_id"]]
        reason = f"manual: {reason}"
    else:
        cut, reason = auto_cut, f"auto: {auto_reason}"
    first = detect_start(raw, cut)

    names_here = set(base_names) | set(players)
    if "Hunter" not in players:
        names_here.discard("Hunter")
    pattern = _name_pattern(names_here)
    # Patterns for each seat's own name, to know who a line mentions.
    seat_patterns = {i: _name_pattern(forms) for i, forms in seat_name_forms(players).items()}

    scored = [r not in NON_PLAYING_ROLES for r in start]
    lines = []
    dropped_before_start = 0
    dropped_after_cut = 0
    dropped_non_player = 0
    for ln in g["Dialogue"]:
        if cut is not None and ln["Rec_Id"] >= cut:
            dropped_after_cut += 1
            continue
        if first is not None and ln["Rec_Id"] < first:
            dropped_before_start += 1
            continue
        spk = ln["speaker"].strip()
        spk = SPEAKER_ALIASES.get(spk, spk)
        if spk in dup_seats and len(dup_seats[spk]) > 1:
            spk = raw_speaker.get(ln["Rec_Id"], spk)
        idx = seat.get(spk)
        if idx is None or not scored[idx]:
            dropped_non_player += 1
            continue
        text = ln["utterance"].strip()
        mentions = sorted(i for i, p in seat_patterns.items() if i != idx and p.search(text))
        lines.append({
            "rec_id": ln["Rec_Id"],
            "speaker": idx,
            "text": mask_names(text, pattern),
            "raw_text": text,
            "annotation": list(ln["annotation"]),
            "mentions": mentions,
            # Phase 4: the same line once per named player, that player's
            # name as TARGET and every other name as PLAYER.
            "target_texts": {str(j): mask_names(seat_patterns[j].sub("TARGET", text), pattern)
                             for j in mentions},
        })

    votes = [_vote_index(v, n) for v in g["votingOutcome"]]
    return {
        "game_id": g["game_id"],
        "source": g["source"],
        "recording": g["recording"],
        "game_name": g["Game_ID"],
        "official_split": g["official_split"],
        "players": players,
        "scored": scored,
        "is_wolf": [int(r == WOLF) for r in start],
        "is_minion": [int(r == MINION) for r in start],
        # Kept for analysis (card movement, human reference). Never model input.
        "start_roles": start,
        "end_roles": end,
        "votes": votes,
        "wolf_card_moved": _wolf_card_moved(start, end),
        "warning": g.get("warning", ""),
        "start_rec_id": first,
        "cut_rec_id": cut,
        "cut_reason": reason,
        "auto_cut_rec_id": auto_cut,
        "n_dialogue_lines": len(g["Dialogue"]),
        "n_dropped_before_start": dropped_before_start,
        "n_dropped_after_cut": dropped_after_cut,
        "n_dropped_non_player": dropped_non_player,
        "lines": lines,
    }


def build_games():
    split_games = load_split_games()
    overrides = load_overrides()
    all_names = {n for g in split_games for n in g["playerNames"]}
    base = build_name_masker(all_names)
    return [process_game(g, overrides, base) for g in split_games]


def load_games(path=None):
    """Processed games, building them first if needed."""
    path = Path(path) if path else PROCESSED / "games.json"
    if not path.exists():
        write_games(path)
    return json.loads(path.read_text(encoding="utf-8"))


def write_games(path=None):
    path = Path(path) if path else PROCESSED / "games.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    games = build_games()
    path.write_text(json.dumps(games, ensure_ascii=False, indent=1), encoding="utf-8")
    return games


if __name__ == "__main__":
    games = write_games()
    n_lines = sum(len(g["lines"]) for g in games)
    print(f"Wrote {len(games)} games, {n_lines} model lines to data/processed/games.json")
