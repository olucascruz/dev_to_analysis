"""Streamlit building blocks shared by the dashboard sections."""
import pandas as pd
import streamlit as st

from labels import LABELS, column_format
from metrics import author_line

ROW_HEIGHT = 35  # st.dataframe row height in px

# labels.column_format kind -> Streamlit number format
_NUMBER_FORMATS = {
    "int": "%.0f",
    "decimal1": "%.1f",
    "decimal2": "%.2f",
    "percent1": "%.1f%%",
    "percent2": "%.2f%%",
    "times": "%.1f×",
    "minutes": "%.0f min",
}


def full_height(df: pd.DataFrame) -> int:
    """Table height that shows every row, without inner scroll."""
    return (len(df) + 1) * ROW_HEIGHT + 3


def _default_column(column: str):
    """How each column is shown by default, from labels.column_format (shared with the static site)."""
    fmt = column_format(column)
    label, kind, width, help_text = fmt["label"], fmt["kind"], fmt["width"], fmt["help"]
    if kind == "link":
        return st.column_config.LinkColumn(label, display_text="abrir ↗", width=width)
    if kind == "text":
        return st.column_config.TextColumn(label, width=width, help=help_text)
    if kind in _NUMBER_FORMATS:
        # rank keeps Streamlit's plain integer display; the rest use the shared format
        number_format = None if column == "rank" else _NUMBER_FORMATS[kind]
        return st.column_config.NumberColumn(label, help=help_text, width=width, format=number_format)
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


def title_markdown(row) -> str:
    """The title as a markdown link to the article (plain text if the extraction has no URL)."""
    title = row["title"].replace("[", "\\[").replace("]", "\\]")
    return f"[{title}]({row['url']})" if row["url"] else title


def highlight_card(label: str, row, metric: str) -> None:
    """Card with the article title in evidence, its author and the metric that put it there."""
    with st.container(border=True):
        st.caption(label)
        st.markdown(f"#### {title_markdown(row)}")
        st.markdown(author_line(row))  # shared with the static site
        st.caption(metric)


def section_header(title: str, subtitle: str) -> None:
    st.subheader(title)
    st.caption(subtitle)
