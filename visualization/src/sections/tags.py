"""Tab "Tags e títulos": tags popularity x engagement and the most frequent title words."""
import pandas as pd
import streamlit as st

import charts
import metrics
import texts
import ui


def _tags(data: pd.DataFrame) -> None:
    """C: tags, popularity x engagement."""
    tags = metrics.tag_summary(data)
    ui.section_header(*texts.HEADERS["tags"])
    col_chart, col_table = st.columns([3, 2])
    with col_chart:
        st.altair_chart(charts.tags_scatter(tags), use_container_width=True)
    with col_table:
        ui.table(tags, height=380)


def _title_words(data: pd.DataFrame) -> None:
    """Top 10 words in the titles."""
    ui.section_header(*texts.HEADERS["title_words"])
    words = metrics.top_title_words(data["title"], n=10)
    col_table, _ = st.columns([2, 3])
    with col_table:
        ui.table(words, height="full", overrides={"ocorrencias": ui.progress_column("ocorrencias", words["ocorrencias"].max())})


def render(data: pd.DataFrame) -> None:
    _tags(data)
    st.divider()
    _title_words(data)
