"""Tab "Usuários": users volume x engagement and the best articles of the most frequent ones."""
import pandas as pd
import streamlit as st

import charts
import metrics
import texts
import ui


def render(data: pd.DataFrame) -> None:
    """Users (authors), volume x engagement, and the best articles of the most frequent ones."""
    authors = metrics.author_summary(data)
    ui.section_header(*texts.users_header(authors))
    col_chart, col_table = st.columns([3, 2])
    with col_chart:
        st.altair_chart(charts.authors_scatter(authors), use_container_width=True)
    with col_table:
        # The username stays out of the table (the name is enough here); it is in the chart tooltip.
        ui.table(
            authors[["author_name", "artigos", "reacoes_total", "reacoes_mediana", "comentarios_total", "organizacoes"]],
            height=380,
        )

    st.markdown(f"**{texts.TOP_AUTHORS_TABLE}**")
    top_author_articles = metrics.with_publisher(metrics.top_articles_of_top_authors(data, n_authors=5, n_articles=3))
    ui.table(top_author_articles, height="full")
