"""Streamlit building blocks shared by the dashboard sections."""
import pandas as pd
import streamlit as st

from labels import HELP, LABELS

ROW_HEIGHT = 35  # st.dataframe row height in px


def full_height(df: pd.DataFrame) -> int:
    """Table height that shows every row, without inner scroll."""
    return (len(df) + 1) * ROW_HEIGHT + 3


def _default_column(column: str):
    """How each column is shown by default: label from labels.py, plus format and width."""
    label, help_text = LABELS.get(column, column), HELP.get(column)
    if column == "url":
        return st.column_config.LinkColumn(label, display_text="abrir ↗", width="small")
    if column == "title":
        return st.column_config.TextColumn(label, width="large")
    if column == "rank":
        return st.column_config.NumberColumn(label, help=help_text, width="small")
    if column == "comments_per_reaction":
        return st.column_config.NumberColumn(label, help=help_text, format="%.2f")
    if column == "minutes_to_read":
        return st.column_config.NumberColumn(label, format="%d min")
    if column == "leitura_mediana":
        return st.column_config.NumberColumn(label, format="%.0f min")
    if column.endswith("_mediana"):
        return st.column_config.NumberColumn(label, format="%.0f")
    return label


def progress_column(column: str, max_value) -> st.column_config.ProgressColumn:
    """The column as a bar from 0 to max_value, with the number beside it."""
    return st.column_config.ProgressColumn(LABELS[column], format="%d", min_value=0, max_value=int(max_value))


def table(df: pd.DataFrame, height="auto", overrides: dict | None = None) -> None:
    """st.dataframe with the dashboard defaults: no index, full width, labels from labels.py.

    height: "auto" (Streamlit decides), "full" (every row visible) or a number of pixels.
    overrides: column -> column config, for the few columns that differ from the default.
    """
    config = {column: _default_column(column) for column in df.columns}
    config.update(overrides or {})
    kwargs = {"height": full_height(df) if height == "full" else height} if height != "auto" else {}
    st.dataframe(df, hide_index=True, use_container_width=True, column_config=config, **kwargs)
