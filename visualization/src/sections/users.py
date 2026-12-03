"""Tab "Usuários": users volume x engagement and the best articles of the most frequent ones."""
import pandas as pd
import streamlit as st

import charts
import metrics
import ui
from data import GROUP_INDEPENDENT


def render(data: pd.DataFrame) -> None:
    """Users (authors), volume x engagement, and the best articles of the most frequent ones."""
    authors = metrics.author_summary(data)
    recurring = int((authors["artigos"] >= 2).sum())
    ui.section_header(
        "Usuários: volume × engajamento",
        f"{len(authors)} usuários no top; o gráfico mostra os {recurring} com 2 ou mais artigos. "
        "Quanto mais à direita, mais artigos; quanto mais alto, mais reações por artigo. "
        "O tamanho do ponto indica o total de reações.",
    )
    col_chart, col_table = st.columns([3, 2])
    with col_chart:
        st.altair_chart(charts.authors_scatter(authors), use_container_width=True)
    with col_table:
        # The username stays out of the table (the name is enough here); it is in the chart tooltip.
        ui.table(
            authors[["author_name", "artigos", "reacoes_total", "reacoes_mediana", "comentarios_total", "organizacoes"]],
            height=380,
        )

    st.markdown("**Os 3 artigos mais reagidos dos 5 usuários com mais artigos no top**")
    top_author_articles = metrics.top_articles_of_top_authors(data, n_authors=5, n_articles=3)
    # Here the organization column also says when the article was published without one.
    top_author_articles = top_author_articles.rename(columns={"organization_name": "publicado_por"})
    top_author_articles["publicado_por"] = top_author_articles["publicado_por"].replace("", GROUP_INDEPENDENT)
    ui.table(top_author_articles, height="full")
