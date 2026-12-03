"""pt-BR display of single values (tooltips), following labels.column_format."""
import math

import texts
from labels import LABELS, column_format


def format_value(column: str, value) -> str:
    if value is None or (isinstance(value, float) and math.isnan(value)):
        return "–"
    if isinstance(value, str):
        return value
    kind = column_format(column)["kind"]
    if kind == "decimal1":
        return texts.decimal(value, 1)
    if kind == "decimal2":
        return texts.decimal(value, 2)
    if kind == "percent1":
        return texts.percent(value, 1)
    if kind == "percent2":
        return texts.percent(value, 2)
    if kind == "times":
        return texts.times(value)
    if kind == "minutes":
        return f"{round(value)} min"
    if kind == "int" or float(value).is_integer():
        return texts.number(round(value))
    return texts.decimal(value, 1)


def tooltip(row, columns: list[str]) -> list[list[str]]:
    """[[label, formatted value], ...] for the given columns of a row."""
    return [[LABELS.get(column, column), format_value(column, row[column])] for column in columns]
