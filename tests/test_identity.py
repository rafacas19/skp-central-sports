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


def test_the_phone_chart_fits_its_width_without_band_names():
    from scouting_bot.dashboard.charts import NARROW_WIDTH

    chart = rating_chart(_history(3.9, 4.6, 2.0, 4.1, 3.3), width=NARROW_WIDTH)
    assert chart["width"] == NARROW_WIDTH
    # The last point and its value label stay inside the drawing.
    assert all(chart["left"] < p["x"] <= chart["right"] - 18 for p in chart["points"])
    assert not any(b["named"] for b in chart["bands"])
    assert sum(p["labelled"] for p in chart["points"]) <= 3


# ── "Promedio por sección" on the player page ─────────────────────────────────
async def test_section_averages_match_the_profile_report(storage):
    from scouting_bot.dashboard.profile_report import (
        _evaluations, report_sheet, section_averages,
    )
    from scouting_bot.evaluations import save_evaluation
    from scouting_bot.models import Prospect, Session
    from scouting_bot.profiles import get_profile

    player = await Prospect.create(
        agent_chat_id=1, name="Jugador Prueba", normalized_name="jugador prueba",
        team="Equipo Uno", normalized_team="equipo uno", position="Lateral izquierdo",
    )
    assert await section_averages(player.id) is None  # no sheet yet: no panel

    profile = get_profile("lateral")
    codes = [c.code for c in profile.criteria]
    for n, base in enumerate((4, 2)):
        match = await Session.create(agent_chat_id=1, home_team="Equipo Uno", away_team=f"Rival {n}")
        scores = {code: min(5, base + (i % 2)) for i, code in enumerate(codes)}
        await save_evaluation(match, player, profile=profile, raw_scores=scores)

    data = await section_averages(player.id)
    assert data["profile"] == profile.name and data["matches"] == 2
    # The same figures the report prints, section by section.
    sheet = report_sheet(player, profile, await _evaluations(player.id))
    assert [s["average"] for s in data["sections"]] == [s["average"] for s in sheet["sections"]]
    for s in data["sections"]:
        assert 1 <= s["level"] <= 5 and 20 <= s["percent"] <= 100
