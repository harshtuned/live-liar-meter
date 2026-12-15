"""The demo's data file (app/data.js) keeps the data rules: no real names,
games end at their cut point, both meters start at the base rate, and the
Talk meter is held for the first lines."""
import re
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
import export_app  # noqa: E402
import loader  # noqa: E402

pytestmark = [
    pytest.mark.skipif(not (loader.RAW / "Ego4D" / "split" / "train.json").exists(), reason="dataset not downloaded"),
    pytest.mark.skipif(not (export_app.APP / "data.js").exists(), reason="run python src/export_app.py first"),
]
GAME10 = "EG|2ba4023c-a8bf-43ad-ad5a-80ba222ce990|Game10"


@pytest.fixture(scope="module")
def games():
    return loader.load_games()


@pytest.fixture(scope="module")
def data():
    return export_app.read_data()


@pytest.fixture(scope="module")
def pairs(games, data):
    """(processed game, exported case) for every game."""
    by_id = {c["id"]: c for c in data["cases"]}
    nums = export_app.case_numbers(len(games))
    return [(g, by_id[nums[i]]) for i, g in enumerate(games)]


def test_every_game_is_a_case(games, data):
    assert sorted(c["id"] for c in data["cases"]) == list(range(1, len(games) + 1))


def test_only_the_six_characters(data):
    for c in data["cases"]:
        assert set(c["players"]) <= set(export_app.CAST)
        assert len(set(c["players"])) == len(c["players"])


def test_no_real_name_in_any_line(games, pairs):
    real = export_app.all_real_names(games)
    assert not {c.lower() for c in export_app.CAST} & {r.lower() for r in real}
    for g, c in pairs:
        # Own pattern, not the export's: plain word boundaries, so a cut-off
        # "Justin-" counts. Only "-ed" style endings and "the Hunter" card pass.
        names = sorted(export_app.names_in(g, real), key=len, reverse=True)
        pattern = re.compile(r"\b(" + "|".join(re.escape(n) for n in names) + r")\b", re.I)
        for ln in c["lines"]:
            text = ln["text"].replace("[[", "").replace("]]", "")
            left = [m.group(1) for m in pattern.finditer(text)
                    if not export_app.is_card(text, m) and text[max(0, m.start() - 1):m.start()] != "-"]
            assert not left, (c["id"], left, text)


def test_known_short_forms_are_renamed(data):
    for c in data["cases"]:
        for ln in c["lines"]:
            assert not re.search(r"\b(Meg|Cait|Mithell|Justin|Mitch|Sean)\b", ln["text"], re.I), (c["id"], ln["text"])


def test_games_end_at_the_cut(pairs):
    for g, c in pairs:
        assert len(c["lines"]) == len(g["lines"])
        assert len(c["word"]) == len(c["talk"]) == len(c["lines"]) + 1
    g, c = next((g, c) for g, c in pairs if g["game_id"] == GAME10)
    assert "I win" not in c["lines"][-1]["text"]


def test_meters_start_at_the_base_rate_and_talk_is_held(data):
    hold = data["talkHold"]
    for c in data["cases"]:
        assert c["word"][0] == c["talk"][0] == [c["base"]] * len(c["players"])
        for t in range(min(hold, len(c["lines"])) + 1):
            assert c["talk"][t] == [c["base"]] * len(c["players"])


def test_wolves_are_starting_werewolves(pairs):
    for g, c in pairs:
        seats = [i for i, s in enumerate(g["scored"]) if s]
        assert c["wolves"] == [k for k, i in enumerate(seats) if g["is_wolf"][i]]
