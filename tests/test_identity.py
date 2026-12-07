"""Identidad Prodigy: the pure helpers that decide which colour a rating gets.

The level of a rating is the same bucketing `decision_for_rating` has always
used; these tests pin that the two can never drift apart.
"""

from datetime import date

import pytest

from scouting_bot.dashboard.charts import rating_chart
from scouting_bot.kits import is_light
from scouting_bot.models import (
    RATING_DECISIONS,
    decision_for_rating,
    decision_level,
    rating_level,
)


@pytest.mark.parametrize(
    "rating, level",
    [(None, None), (0, 1), (1, 1), (1.4, 1), (1.5, 2), (2.5, 2), (3.46, 3),
     (3.5, 4), (4.4, 4), (4.5, 4), (4.6, 5), (5, 5), (6, 5)],
)
def test_rating_level_is_the_bucket_behind_the_decision(rating, level):
    assert rating_level(rating) == level
    expected = RATING_DECISIONS[level] if level is not None else None
    assert decision_for_rating(rating) == expected


def test_decision_level_places_every_decision_on_the_scale():
    for level, label in RATING_DECISIONS.items():
        assert decision_level(label) == level
    # Legacy /decision statuses take the colour of the tier they stand beside.
    assert decision_level("Avanzar") == 5
    assert decision_level("Seguir observando") == 2
    assert decision_level("Descartar") == 1
    # "No decision yet" and blanks stay off the scale.
    assert decision_level("Pendiente") is None
    assert decision_level("Sin valorar") is None
    assert decision_level(None) is None


def test_a_pale_shirt_gets_the_neutral_ring():
    assert is_light("#ffffff") and is_light("#fff8dc")
    assert not is_light("#ffd100") and not is_light("#1e3a8a")
    assert not is_light(None)


def _history(*ratings):
    return [{"rating": r, "date": date(2026, 10, i + 1)} for i, r in enumerate(ratings)]


def test_rating_chart_needs_two_ratings():
    assert rating_chart([]) is None
    assert rating_chart(_history(4)) is None


def test_rating_chart_places_points_left_to_right_and_best_on_top():
    chart = rating_chart(_history(3.9, 4.6, 2.0))
    xs = [p["x"] for p in chart["points"]]
    ys = [p["y"] for p in chart["points"]]
    assert xs == sorted(xs) and len(set(xs)) == 3
    assert ys[1] < ys[0] < ys[2]  # a higher rating sits higher on the canvas
    assert [p["level"] for p in chart["points"]] == [4, 5, 2]
    # Every point stays inside the canvas, and the band of its level is drawn.
    assert all(0 <= y <= chart["height"] for y in ys)
    assert {5, 4, 2} <= {b["level"] for b in chart["bands"]}
