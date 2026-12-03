"""The building blocks of a page. The site has one renderer per block type (js/blocks/)."""
import pandas as pd

from labels import column_format


def header(title: str, subtitle: str = "") -> dict:
    return {"type": "header", "title": title, "subtitle": subtitle}


def kpis(items: list[dict]) -> dict:
    """items: {"label", "value", "help"?}."""
    return {"type": "kpis", "items": items}


def text(segments, style: str = "body") -> dict:
    """segments: a plain string or [(text, bold), ...]. style: body | caption | strong | notice."""
    if isinstance(segments, str):
        segments = [(segments, False)]
    return {"type": "text", "style": style, "segments": [[part, bool(bold)] for part, bold in segments]}


def divider() -> dict:
    return {"type": "divider"}


def row(ratio: list[int], *items: dict) -> dict:
    """Side by side columns (stacked on narrow screens). ratio: relative widths."""
    return {"type": "row", "ratio": ratio, "items": list(items)}


def stack(*items: dict) -> dict:
    """Several blocks in one column of a row."""
    return {"type": "stack", "items": list(items)}


def chart(kind: str, aria_label: str, data: dict) -> dict:
    """kind: bubble | scatter-log | bars | strip | dumbbell (one module each in js/charts/)."""
    return {"type": "chart", "chart": kind, "ariaLabel": aria_label, "data": data}


def table(df: pd.DataFrame, columns: list[str] | None = None, overrides: dict | None = None,
          max_height: int | None = None) -> dict:
    """A table: columns with label/kind/width/help (labels.column_format) and rows as arrays.

    overrides: column -> fields replacing the default ones (e.g. {"kind": "progress", "max": 216}).
    max_height: px before the table scrolls inside; None shows every row.
    """
    columns = columns or list(df.columns)
    specs = []
    for column in columns:
        spec = {"key": column, **column_format(column), **(overrides or {}).get(column, {})}
        specs.append({key: value for key, value in spec.items() if value is not None})
    rows = [list(values) for values in df[columns].itertuples(index=False, name=None)]
    return {"type": "table", "columns": specs, "rows": rows, "maxHeight": max_height}


def progress(column: str, max_value) -> dict:
    """Override that shows the column as a bar from 0 to max_value, with the number beside it."""
    return {column: {"kind": "progress", "max": max_value}}
