"""UiState's pure parts: the frame-start snapshot and the lazily made scroll pointers. No window
needed (Esc is only polled while a box is being edited, which these tests never do)."""

from rayscreen.state import UiState


def test_begin_snapshots_the_editing_state():
    state = UiState()
    assert state.begin() is False
    state.editing = "player"
    state.begin()
    assert state._editing == "player"
    state.editing = None
    state.begin()
    assert state._editing is None


def test_scroll_pointers_are_stable_per_id():
    state = UiState()
    assert state.scroll_ptr("s") is state.scroll_ptr("s")
    assert state.scroll_ptr("s") is not state.scroll_ptr("t")
    assert state.list_scroll_ptr("l") is state.list_scroll_ptr("l")


def test_a_held_slider_is_forgotten_when_it_leaves_the_tree():
    state = UiState()
    state.sliding = "volume"
    state.keep({"volume", "name"})
    assert state.sliding == "volume"
    state.keep({"name"})
    assert state.sliding is None


def test_a_follow_scroll_starts_at_the_bottom_and_follows_while_there():
    state = UiState()
    assert state.follow("chat", 0.0, -40.0) == -40.0  # first frame: the newest line shows
    assert state.follow("chat", -40.0, -70.0) == -70.0  # content grew while at the bottom
    assert state.follow("chat", -20.0, -70.0) == -20.0  # the user scrolled up
    assert state.follow("chat", -20.0, -95.0) == -20.0  # and it stays there as content grows
    assert state.follow("chat", -95.0, -95.0) == -95.0  # back at the bottom
    assert state.follow("chat", -95.0, -120.0) == -120.0  # follows again


def test_a_follow_scroll_at_the_bottom_stays_there_when_its_content_shrinks():
    state = UiState()
    state.follow("chat", 0.0, -404.0)
    assert state.follow("chat", -133.0, -134.0) == -134.0  # raygui has moved the offset to the new bottom


def test_a_follow_scroll_still_follows_when_its_content_shrinks_then_grows():
    state = UiState()
    state.follow("chat", 0.0, -404.0)
    offset = state.follow("chat", -133.0, -134.0)
    assert state.follow("chat", offset, -300.0) == -300.0


def test_a_follow_scroll_follows_content_whose_height_is_not_whole():
    state = UiState()
    state.follow("chat", 0.0, -404.0)
    # raygui stops at -251.6 and cuts it to -251
    assert state.follow("chat", -251.0, -252.6) == -252.6  # shrank
    assert state.follow("chat", -251.0, -252.6) == -252.6  # unchanged
    assert state.follow("chat", -251.0, -533.1) == -533.1  # grew


def test_a_follow_scroll_leaves_a_user_who_scrolled_up_there_when_its_content_shrinks_or_grows():
    state = UiState()
    state.follow("chat", 0.0, -404.0)
    assert state.follow("chat", -50.0, -404.0) == -50.0  # the user scrolled up
    assert state.follow("chat", -50.0, -134.0) == -50.0  # shrank, the bottom still below them
    assert state.follow("chat", -50.0, -500.0) == -50.0  # grew


def test_a_follow_scroll_forgets_its_bottom_when_it_leaves_the_tree():
    state = UiState()
    state.follow("chat", 0.0, -40.0)
    state.follow("chat", -10.0, -40.0)
    state.keep(set())
    assert state.follow("chat", -10.0, -60.0) == -60.0


def test_a_draft_is_taken_once():
    state = UiState()
    state.drafts["say"] = "Is the road safe?"
    assert state.take_draft("say") == "Is the road safe?"
    assert state.take_draft("say") == ""


def test_taking_the_draft_of_the_box_being_edited_clears_it():
    state = UiState()
    state.editing = "say"
    state.buffer[0:5] = b"Hello"
    assert state.take_draft("say") == "Hello"
    assert state.take_draft("say") == "" and state.editing == "say"
