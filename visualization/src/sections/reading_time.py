"""Tab "Tempo de leitura": reading time ranges x median reactions and comments."""
import pandas as pd
import streamlit as st

import charts
import metrics
import ui
from labels import LABELS


def render(data: pd.DataFrame) -> None:
    """Reading time ranges x median reactions and comments."""
    ui.section_header(
        "Tempo de leitura × engajamento",
        "Mediana de reações e de comentários por faixa de tempo de leitura estimado pelo dev.to.",
    )
    summary = metrics.reading_time_summary(data)
    col_reactions, col_comments, col_table = st.columns([2, 2, 2])
    with col_reactions:
        st.altair_chart(charts.reading_time_bars(summary, "reacoes_mediana"), use_container_width=True)
    with col_comments:
        st.altair_chart(charts.reading_time_bars(summary, "comentarios_mediana"), use_container_width=True)
    with col_table:
        # One decimal here, the same values written on the bars.
        ui.table(
            summary,
            height="full",
            overrides={
                column: st.column_config.NumberColumn(LABELS[column], format="%.1f")
                for column in ("reacoes_mediana", "comentarios_mediana")
            },
        )
