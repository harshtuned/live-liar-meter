"""Checks on the real data. Skipped if data/raw has not been downloaded
(run `python src/download.py`; verify.py does this for you)."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
import loader  # noqa: E402

pytestmark = pytest.mark.skipif(
    not (loader.RAW / "Ego4D" / "split" / "train.json").exists(),
    reason="dataset not downloaded")

GAME10 = "EG|2ba4023c-a8bf-43ad-ad5a-80ba222ce990|Game10"


@pytest.fixture(scope="module")
def games():
    # Built fresh from data/raw and src/cut_overrides.csv, not from a cached file.
    return {g["game_id"]: g for g in loader.build_games()}


@pytest.fixture(scope="module")
def raw():
    return {g["game_id"]: g for g in loader.load_split_games()}


def test_cut_rec_id_is_the_first_line_removed(games, raw):
    g = games[GAME10]
    assert g["cut_rec_id"] == 130
    kept = [ln["rec_id"] for ln in g["lines"]]
    assert max(kept) < 130
    # The line right before the cut is a player line and must stay in.
    assert 129 in kept
    # Line 130 is "I win" by Clint, said after the vote. It must not reach the model.
    line130 = next(ln for ln in raw[GAME10]["Dialogue"] if ln["Rec_Id"] == 130)
    assert line130["utterance"].strip() == "I win."
    assert all("I win" not in ln["raw_text"] for ln in g["lines"])
    assert all(ln["rec_id"] != 130 for ln in g["lines"])


def test_no_game_keeps_a_line_at_or_after_its_cut(games, raw):
    for gid, g in games.items():
        if g["cut_rec_id"] is None:
            continue
        assert all(ln["rec_id"] < g["cut_rec_id"] for ln in g["lines"]), gid
        dropped = [ln for ln in raw[gid]["Dialogue"] if ln["Rec_Id"] >= g["cut_rec_id"]]
        assert g["n_dropped_after_cut"] == len(dropped), gid


def test_manual_cut_beats_auto_cut(games):
    # In this game the rule cut too early (line 125 is still discussion).
    g = games[GAME10]
    assert g["auto_cut_rec_id"] == 125
    assert g["cut_reason"].startswith("manual")


def test_names_are_masked(games):
    names = {n for g in games.values() for n in g["players"]} - {"Hunter"}
    for g in games.values():
        for ln in g["lines"]:
            words = set(ln["text"].replace("'s", "").split())
            assert not (words & names), (g["game_id"], ln["text"])


def test_role_lists_never_reach_line_text(games):
    # The model reads only `text` (and tags). End roles and votes stay
    # outside the lines.
    for g in games.values():
        for ln in g["lines"]:
            assert set(ln) <= {"rec_id", "speaker", "text", "raw_text", "annotation",
                               "mentions", "target_texts"}
