"""Tab "Tags e títulos": tags popularity x engagement and the most frequent title words."""
import pandas as pd
import streamlit as st

import charts
import metrics
import ui


def _tags(data: pd.DataFrame) -> None:
    """C: tags, popularity x engagement."""
    tags = metrics.tag_summary(data)
    ui.section_header(
        "Tags: popularidade × engajamento",
        "Quanto mais à direita, mais frequente o assunto; quanto mais alto, mais reações por artigo. "
        "O gráfico mostra as tags presentes em 2 ou mais artigos.",
    )
    col_chart, col_table = st.columns([3, 2])
    with col_chart:
        st.altair_chart(charts.tags_scatter(tags), use_container_width=True)
    with col_table:
        ui.table(tags, height=380)


def _title_words(data: pd.DataFrame) -> None:
    """Top 10 words in the titles."""
    ui.section_header(
        "Palavras mais frequentes nos títulos",
        "As 10 palavras mais usadas nos títulos, sem contar números e palavras comuns do inglês, como the, to e how.",
    )
    words = metrics.top_title_words(data["title"], n=10)
    col_table, _ = st.columns([2, 3])
    with col_table:
        ui.table(words, height="full", overrides={"ocorrencias": ui.progress_column("ocorrencias", words["ocorrencias"].max())})


def render(data: pd.DataFrame) -> None:
    _tags(data)
    st.divider()
    _title_words(data)
