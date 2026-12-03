"""The data of each chart type, ready to draw: positions, sizes, labels and tooltips.

The same choices as the Altair charts of the Streamlit panel (charts.py): which points get a
label comes from metrics.*_chart_rows, axis titles from the constants in charts.py.
"""
import math

import numpy as np
import pandas as pd

import charts
import texts
from data import GROUP_INDEPENDENT, GROUP_ORG
from labels import LABELS

from .formatting import tooltip

# Bubble area range of the Altair charts (size 80..900 px²), as radii for the canvas
BUBBLE_AREA = (80, 900)
POINT_RADIUS = round(math.sqrt(charts.POINT_SIZE / math.pi), 1)


def _radius(value: float, max_value: float) -> float:
    """Area grows linearly with the value (like Altair's size scale from 0), radius = sqrt(area/π)."""
    low, high = BUBBLE_AREA
    area = low + (high - low) * (value / max_value if max_value else 0)
    return round(math.sqrt(area / math.pi), 1)


def _nice_step(max_value: float, max_ticks: int = 6) -> float:
    magnitude = 10 ** math.floor(math.log10(max_value)) if max_value > 0 else 1
    for factor in (0.1, 0.2, 0.25, 0.5, 1, 2, 2.5, 5, 10):
        step = factor * magnitude
        if max_value / step <= max_ticks:
            return step
    return 10 * magnitude


def bubble(rows: pd.DataFrame, name_field: str, tooltip_fields: list[str]) -> dict:
    """Volume (articles in the top, x) x engagement (median reactions, y); area = total reactions."""
    size_max = float(rows["reacoes_total"].max())
    step = _nice_step(size_max)
    legend_values = [step * i for i in range(1, int(size_max // step) + 1)]
    return {
        "x": {"title": charts.VOLUME_X_TITLE, "min": 0, "max": int(rows["artigos"].max() * 1.3) + 1, "step": 1},
        "y": {"title": charts.VOLUME_Y_TITLE},
        "size": {
            "title": LABELS["reacoes_total"],
            "legend": [{"text": texts.number(value), "r": _radius(value, size_max)} for value in legend_values],
        },
        "points": [
            {
                "x": row["artigos"],
                "y": row["reacoes_mediana"],
                "r": _radius(row["reacoes_total"], size_max),
                "label": row[name_field],
                "showLabel": bool(row["label"]),
                "tooltip": tooltip(row, tooltip_fields),
            }
            for _, row in rows.iterrows()
        ],
    }


def scatter_log(rows: pd.DataFrame) -> dict:
    """Tags: articles with the tag (x, log scale) x median reactions (y)."""
    return {
        "x": {"title": charts.TAGS_X_TITLE, "min": charts.TAGS_X_TICKS[0],
              "max": int(rows["artigos"].max() * 1.6), "ticks": charts.TAGS_X_TICKS},
        "y": {"title": LABELS["reacoes_mediana"]},
        "radius": POINT_RADIUS,
        "points": [
            {
                "x": row["artigos"],
                "y": row["reacoes_mediana"],
                "label": row["tag"],
                "showLabel": bool(row["label"]),
                "tooltip": tooltip(row, ["tag", "artigos", "reacoes_mediana", "comentarios_mediana"]),
            }
            for _, row in rows.iterrows()
        ],
    }


def bars(summary: pd.DataFrame, field: str) -> dict:
    """Reading time: one bar per range, the value written on top (one decimal only when there is one)."""
    def short(value: float) -> str:
        return texts.number(value) if float(value).is_integer() else texts.decimal(value, 1)

    return {
        "x": {"title": charts.READING_X_TITLE},
        "y": {"title": LABELS[field]},
        "bars": [
            {
                "label": row["faixa"],
                "value": row[field],
                "text": short(row[field]),
                "tooltip": [[LABELS["faixa"], row["faixa"]], [LABELS["artigos"], texts.number(row["artigos"])],
                            [LABELS[field], texts.decimal(row[field], 1)]],
            }
            for _, row in summary.iterrows()
        ],
    }


def strip(df: pd.DataFrame, seed: int = 7) -> dict:
    """Organization x independent: one dot per article (fixed jitter, so the files are stable) + median."""
    rng = np.random.default_rng(seed)
    groups = []
    for name, key in ((GROUP_ORG, "org"), (GROUP_INDEPENDENT, "independent")):
        part = df[df["group"] == name]
        if part.empty:
            continue
        median = float(part["number_reactions"].median())
        median_text = texts.number(median) if median.is_integer() else texts.decimal(median, 1)
        groups.append({
            "name": name,
            "color": key,
            "median": {"x": median, "tooltip": [[LABELS["group"], name], ["Mediana", median_text]]},
            "points": [
                {"x": row["number_reactions"], "jitter": round(float(offset), 3),
                 "tooltip": tooltip(row, ["title", "author_name", "organization_name", "number_reactions"])}
                for (_, row), offset in zip(part.iterrows(), rng.uniform(-0.3, 0.3, len(part)))
            ],
        })
    return {"x": {"title": charts.STRIP_X_TITLE}, "groups": groups}


def dumbbell(table: pd.DataFrame, category: str) -> dict:
    """Share of every post (gray) x share of the top (blue) per category, with the weight in the top."""
    return {
        "x": {"title": charts.SHARE_X_TITLE, "max": float(table[["todos_pct", "top_pct"]].max().max()) * 1.18 or 1},
        "series": {"all": charts.SERIES_ALL, "top": charts.SERIES_TOP},
        "rows": [
            {
                "category": row[category],
                "all": row["todos_pct"],
                "top": row["top_pct"],
                "weight": texts.times(row["peso"]),
                "tooltip": tooltip(row, [category, "todos_pct", "top_pct", "peso"]),
            }
            for _, row in table.iterrows()
        ],
    }
