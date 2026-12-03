"""Tab "Organizações": organization vs independent, organizations volume x engagement and their best articles."""
import pandas as pd
import streamlit as st

import charts
import metrics
import texts
import ui


def _groups(data: pd.DataFrame) -> None:
    """B: organization vs independent."""
    ui.section_header(*texts.HEADERS["groups"])
    summary = metrics.group_summary(data)
    col_table, col_chart = st.columns([1, 1])
    with col_table:
        ui.table(summary)
    with col_chart:
        st.altair_chart(charts.group_strip(data), use_container_width=True)
        st.caption(texts.GROUP_STRIP_NOTE)


def _organizations(data: pd.DataFrame) -> None:
    """A: organizations, volume x engagement, and the best articles of the biggest ones."""
    orgs = metrics.organization_summary(data)
    ui.section_header(*texts.organizations_header(orgs))
    col_chart, col_table = st.columns([3, 2])
    with col_chart:
        st.altair_chart(charts.organizations_scatter(orgs), use_container_width=True)
    with col_table:
        ui.table(orgs, height=380)

    st.markdown(f"**{texts.TOP_ORGS_TABLE}**")
    ui.table(metrics.top_articles_of_top_organizations(data, n_orgs=5, n_articles=3), height="full")


def render(data: pd.DataFrame) -> None:
    _groups(data)
    st.divider()
    _organizations(data)
