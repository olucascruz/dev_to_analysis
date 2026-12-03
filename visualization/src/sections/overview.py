"""General numbers and the highlight cards: always visible at the top."""
import pandas as pd
import streamlit as st

import ui
from data import GROUP_ORG


def render(data: pd.DataFrame) -> None:
    """General numbers and the highlight cards."""
    org_share = (data["group"] == GROUP_ORG).mean()
    kpis = st.columns(5)
    kpis[0].metric("Artigos", len(data))
    kpis[1].metric("Publicados por organizações", f"{org_share:.0%}")
    kpis[2].metric("Mediana de reações", f"{data['number_reactions'].median():.0f}")
    kpis[3].metric("Mediana de comentários", f"{data['number_comments'].median():.0f}")
    kpis[4].metric("Mediana de leitura", f"{data['minutes_to_read'].median():.0f} min")

    st.divider()

    ui.section_header("Destaques", "Os artigos que se destacaram em cada critério")
    most_reacted = data.loc[data["number_reactions"].idxmax()]
    most_commented = data.loc[data["number_comments"].idxmax()]
    # Conversation needs a minimum audience, otherwise 3 reactions + 6 comments would win.
    conversation_pool = data[data["number_reactions"] >= data["number_reactions"].median()]
    most_conversation = conversation_pool.loc[conversation_pool["comments_per_reaction"].idxmax()]
    longest_read = data.loc[data["minutes_to_read"].idxmax()]

    cards = st.columns(4)
    with cards[0]:
        ui.highlight_card("Mais reagido", most_reacted, f"{most_reacted['number_reactions']} reações")
    with cards[1]:
        ui.highlight_card("Mais comentado", most_commented, f"{most_commented['number_comments']} comentários")
    with cards[2]:
        ui.highlight_card(
            "Mais conversa por reação",
            most_conversation,
            f"{most_conversation['number_comments']} comentários para {most_conversation['number_reactions']} reações",
        )
    with cards[3]:
        ui.highlight_card("Leitura mais longa", longest_read, f"{longest_read['minutes_to_read']} min de leitura")
