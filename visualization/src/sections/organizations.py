"""Tab "Organizações": organization vs independent, organizations volume x engagement and their best articles."""
import pandas as pd
import streamlit as st

import charts
import metrics
import ui


def _groups(data: pd.DataFrame) -> None:
    """B: organization vs independent."""
    ui.section_header(
        "Organização vs. independente",
        "Artigos publicados por organizações comparados aos publicados pelos próprios autores.",
    )
    summary = metrics.group_summary(data)
    col_table, col_chart = st.columns([1, 1])
    with col_table:
        ui.table(summary)
    with col_chart:
        st.altair_chart(charts.group_strip(data), use_container_width=True)
        st.caption("Cada ponto é um artigo; o traço escuro marca a mediana do grupo.")


def _organizations(data: pd.DataFrame) -> None:
    """A: organizations, volume x engagement, and the best articles of the biggest ones."""
    orgs = metrics.organization_summary(data)
    ui.section_header(
        "Organizações: volume × engajamento",
        f"{len(orgs)} organizações no top. Quanto mais à direita, mais artigos; quanto mais alto, "
        "mais reações por artigo. O tamanho do ponto indica o total de reações.",
    )
    col_chart, col_table = st.columns([3, 2])
    with col_chart:
        st.altair_chart(charts.organizations_scatter(orgs), use_container_width=True)
    with col_table:
        ui.table(orgs, height=380)

    st.markdown("**Os 3 artigos mais reagidos das 5 organizações com mais artigos no top**")
    ui.table(metrics.top_articles_of_top_organizations(data, n_orgs=5, n_articles=3), height="full")


def render(data: pd.DataFrame) -> None:
    _groups(data)
    st.divider()
    _organizations(data)
