"""Tabs: how wide and high they are, what fits in them, and that a picture can be dragged onto one. No window needed."""

import pyray as rl

from rayscreen.draw import _drop_under, _takes_mouse
from rayscreen.geometry import Rect
from rayscreen.layout import arrange, measure, shortened
from rayscreen.navigation import focusables, step
from rayscreen.specs import GAP, ROW, TEXT, Column, Fill, Picture, Row, Tab
from rayscreen.state import UiState


def fake_measure(text: str, size: int) -> float:
    return float(len(text) * 7)


def tabs(**options: bool) -> Row:
    return Row(children=[Tab(f"tab.{i}", f"Mouse {i}", "Anna", "5/5", **options) for i in range(3)], gap=0)


def test_tabs_share_their_row_evenly():
    row = tabs()
    arrange(row, Rect(0, 0, 300, 100), fake_measure)
    assert [tab.rect.width for tab in row.children] == [100, 100, 100]


def test_a_second_line_makes_a_tab_higher_and_the_text_scale_more_so():
    assert measure(Tab("a", "Answer"), 100, fake_measure) == ROW
    assert measure(tabs(), 300, fake_measure) == 2 * (TEXT + 4) + 2 * GAP
    assert measure(tabs(), 300, fake_measure, 1.5) > measure(tabs(), 300, fake_measure)
    assert measure(Tab("a", "Answer", "note", height=20), 100, fake_measure) == 20


def test_what_does_not_fit_is_cut_at_its_end():
    assert shortened("Cassia", 42, TEXT, fake_measure) == "Cassia"
    assert shortened("Cassia Baiter", 56, TEXT, fake_measure) == "Cassia…"
    assert shortened("Cassia", 1, TEXT, fake_measure) == "…"


def test_only_a_tab_that_takes_drops_is_a_target():
    for drop in (True, False):
        root = Column(children=[tabs(drop=drop), Picture("thing", drag=1), Fill()])
        arrange(root, Rect(0, 0, 300, 300), fake_measure)
        assert _drop_under(root, UiState(), (150.0, 10.0)) == ("tab.1" if drop else None)


def test_a_tab_takes_the_mouse_and_the_keys():
    row = tabs()
    arrange(row, Rect(0, 0, 300, 100), fake_measure)
    assert _takes_mouse(row.children[0], rl.Vector2(1, 1))
    assert step(focusables(row), "tab.0", "right") == "tab.1"
