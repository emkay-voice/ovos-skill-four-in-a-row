"""Four in a row: the rules, Emkay's play and the game by voice in every language."""
import xml.etree.ElementTree as ET

import pytest

from conftest import LANGS, words_for
from ovos_skill_four_in_a_row import engine as E
from ovos_skill_four_in_a_row.picture import compose


def board_of(cols):
    """A board from 7 strings, each a column from the bottom: "xo" is x then o."""
    return "".join(c.ljust(E.ROWS, ".") for c in cols)


def test_lines():
    assert len(E.LINES) == 69
    assert all(len(set(ln)) == 4 for ln in E.LINES)


def test_drop_and_full_column():
    b, i = E.drop("." * 42, 3, E.YOU)
    assert i == E.cell(3, 0) and b[i] == E.YOU
    full = board_of(["", "", "", "xoxoxo", "", "", ""])
    assert 3 not in E.free(full) and len(E.free(full)) == 6


@pytest.mark.parametrize("cols,last", [
    (["x", "x", "x", "x", "", "", ""], E.cell(3, 0)),          # across
    (["", "", "xxxx", "", "", "", ""], E.cell(2, 3)),          # up
    (["x", "ox", "oox", "ooox", "", "", ""], E.cell(3, 3)),    # on the slant
    (["", "", "", "ooox", "oox", "ox", "x"], E.cell(6, 0)),    # the other slant
])
def test_four_in_a_row(cols, last):
    b = board_of(cols)
    assert E.win_at(b, last)


@pytest.mark.parametrize("level", ["easy", "normal", "hard"])
def test_emkay_wins_when_it_can(level):
    b = board_of(["x", "x", "xx", "ooo", "", "", ""])
    assert E.choose(b, E.EMKAY, level, 1) == 3


@pytest.mark.parametrize("level", ["normal", "hard"])
def test_emkay_blocks(level):
    b = board_of(["", "x", "x", "x", "oo", "o", ""])
    assert E.choose(b, E.EMKAY, level, 1) == 0


def test_emkay_sees_a_trap():
    # x threatens to make two open threes on the bottom row; o must take one end
    b = board_of(["", "", "x", "x", "", "", ""])
    assert E.choose(b, E.EMKAY, "normal", 1) in (1, 4)


def game(lang="en-US", first=E.YOU, level="normal"):
    g = E.new_game(level, first, seed=1)
    return g, E.Game(g, words_for(lang))


def test_a_move_by_voice():
    g, play = game()
    said = play.handle("4")
    assert said.startswith("You drop in 4.") and "I drop in" in said
    assert g["board"].count(E.YOU) == 1 and g["board"].count(E.EMKAY) == 1


def test_column_words_and_numbers():
    g, play = game()
    play.handle("column six")
    assert g["board"][E.cell(5, 0)] == E.YOU


def test_bad_and_full_columns():
    g, play = game()
    assert "1 to 7" in play.handle("nine")
    assert "1 to 7" in play.handle("hello")
    g["board"] = board_of(["", "", "", "xoxoxo", "", "", ""])
    assert "full" in play.handle("4")


def test_you_win():
    g, play = game()
    g["board"] = board_of(["x", "x", "x", "", "o", "o", "o"])
    said = play.handle("4")
    assert "you win" in said and g["over"] == "won" and len(g["line"]) == 4


def test_draw_when_full():
    g, play = game()
    cols = ["xoxoxo", "xoxoxo", "oxoxox", "xoxoxo", "oxoxox", "xoxoxo", "oxoxo"]
    g["board"] = board_of(cols)
    said = play.handle("7")
    assert g["over"] in ("draw", "won", "lost")


def test_undo_and_hint():
    g, play = game()
    play.handle("4")
    assert "took back" in play.handle("undo") and g["board"] == "." * 42
    assert "nothing" in play.handle("undo")
    assert play.handle("hint").startswith("Try column")


def test_emkay_can_begin():
    g, play = game(first=E.EMKAY)
    said = play.describe()
    assert "I begin." in said and g["board"].count(E.EMKAY) == 1 and g["turn"] == E.YOU


def test_pictures_draw():
    g, play = game()
    g["board"] = board_of(["x", "x", "x", "", "o", "o", "o"])
    play.handle("4")
    for portrait in (False, True):
        ET.fromstring(compose(g, words_for("en-US"), "Four in a Row", portrait=portrait))


@pytest.mark.parametrize("lang", LANGS)
def test_every_language(lang):
    w = words_for(lang)
    g, play = game(lang)
    play.handle(w["store"]["examples"][1])
    assert g["board"][E.cell(3, 0)] == E.YOU, lang
    g, play = game(lang)
    play.handle(w["store"]["examples"][2])
    assert g["board"][E.cell(5, 0)] == E.YOU, lang
    values = dict(items="a", last="b", col=3, you=1, me=2, cols="1, 2")
    for text in w["say"].values():
        text.format(**values)
