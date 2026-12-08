"""Geometry for the player page's "Evolución por partido" chart.

Presentation only: it places the ratings the player page already has
(`rating_history`, oldest first) on an SVG canvas. The colour of each point and
of each background band is the rating's level (models.rating_level), so the
chart reads with the same five-step scale as every other rating on the panel.
"""

from __future__ import annotations

import math

from ..models import RATING_DECISIONS, rating_level

WIDTH, HEIGHT = 640, 280
_LEFT, _RIGHT, _TOP, _BOTTOM = 40, 12, 26, 34
# Room inside the plot, right of the last point, for the names of the bands.
_LABELS = 118
_INSET = 18
_FLOOR, _CEILING = 1.0, 5.0
# How many date labels fit under the plot without touching each other.
_MAX_LABELS = 7


# The phone version: drawn at the width of a card on a phone, so the text keeps
# its size instead of the 640-wide chart shrinking (or scrolling) to fit.
NARROW_WIDTH = 320


def rating_chart(history: list[dict], width: int = WIDTH) -> dict | None:
    """Points, line and decision bands for a rating history, or None when there
    are fewer than two ratings (one rating is not an evolution).

    The vertical axis always ends at 5 and starts half a point below the lowest
    rating (never under 1), so a player who moves between 3,9 and 4,6 is not
    flattened against the top of a 1–5 chart. A narrow chart (under 480) leaves
    out the names of the bands, whose colours already say the level, and puts
    fewer dates under the plot."""
    if len(history) < 2:
        return None
    lowest = min(_CEILING, max(_FLOOR, min(h["rating"] for h in history)))
    low = max(_FLOOR, math.floor(lowest * 2) / 2 - 0.5)
    high = _CEILING
    plot_h = HEIGHT - _TOP - _BOTTOM

    def y(rating: float) -> float:
        clamped = min(high, max(low, rating))
        return round(_TOP + (high - clamped) / (high - low) * plot_h, 1)

    narrow = width < 480
    plot_w = width - _LEFT - _RIGHT
    first, last = _LEFT + _INSET, width - _RIGHT - (_INSET + 6 if narrow else _LABELS)
    step = (last - first) / (len(history) - 1)
    every = -(-len(history) // (3 if narrow else _MAX_LABELS))  # ceil
    points = []
    for i, h in enumerate(history):
        points.append({
            "x": round(first + i * step, 1),
            "y": y(h["rating"]),
            "rating": h["rating"],
            "level": rating_level(h["rating"]),
            "date": h["date"],
            "labelled": i % every == 0,
        })
    bands = []
    for level in (5, 4, 3, 2, 1):
        top, bottom = y(level + 0.5), y(level - 0.5)
        if bottom - top < 1:
            continue  # outside the visible range
        bands.append({
            "level": level,
            "label": RATING_DECISIONS[level],
            "y": top,
            "height": round(bottom - top, 1),
            "named": not narrow and bottom - top >= 20,
        })
    tick_step = 0.5 if high - low <= 2 else 1.0
    ticks, value = [], high
    while value >= low - 1e-9:
        ticks.append({"value": value, "y": y(value)})
        value -= tick_step
    return {
        "width": width,
        "height": HEIGHT,
        "left": _LEFT,
        "plot_width": plot_w,
        "right": width - _RIGHT,
        "bands": bands,
        "ticks": ticks,
        "line": " ".join(f"{p['x']},{p['y']}" for p in points),
        "points": points,
    }
