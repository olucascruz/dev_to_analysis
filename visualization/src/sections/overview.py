"""General numbers and the highlight cards: always visible at the top."""
import pandas as pd
import streamlit as st

import metrics
import texts
import ui


def render(data: pd.DataFrame) -> None:
    """General numbers and the highlight cards."""
    kpis = metrics.overview_kpis(data)
    for column, kpi in zip(st.columns(len(kpis)), kpis):
        column.metric(kpi["label"], kpi["value"])

    st.divider()

    ui.section_header(*texts.HEADERS["highlights"])
    cards = metrics.highlights(data)
    for column, card in zip(st.columns(len(cards)), cards):
        with column:
            ui.highlight_card(card["label"], card["article"], card["metric"])
