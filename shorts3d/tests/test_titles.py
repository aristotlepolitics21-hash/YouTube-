"""Titles listed from the top down must never be printed over each other."""
from shorts3d.make_short import stack_titles


def title(text, y):
    return {"text": text, "at": [0, y], "size": 0.17}


def test_six_close_lines_do_not_overlap():
    placed = stack_titles([title("LINE NUMBER %d" % i, y) for i, y in enumerate((0.90, 0.81, 0.74, 0.67, 0.60, 0.53))])
    for (_, y1, s1), (_, y2, s2) in zip(placed, placed[1:]):
        assert y2 - y1 >= 0.3 * (s1 + s2)


def test_well_spaced_lines_stay_where_asked():
    assert [y for _, y, _ in stack_titles([title("ONE", 0.8), title("TWO", 0.5)])] == [192, 480]
