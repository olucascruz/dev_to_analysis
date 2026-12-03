"""Every article, with search, filters and sorting: opened on demand, to mine the best ones."""
import pandas as pd
import streamlit as st

import metrics
import ui
from data import GROUP_INDEPENDENT


def render(data: pd.DataFrame) -> None:
    """Every article, with search, filters and sorting: the place to mine the best ones."""
    filters = st.columns([2, 2, 2, 1])
    search = filters[0].text_input("Buscar no título", placeholder="ex.: agents, python, career")
    all_tags = metrics.tag_summary(data)["tag"].tolist()
    selected_tags = filters[1].multiselect("Tags", all_tags, placeholder="Todas")
    publisher = filters[2].selectbox("Publicado por", metrics.publisher_options(data))
    sort_label = filters[3].selectbox("Ordenar por", list(metrics.ARTICLE_SORT_OPTIONS))

    view = data
    if search:
        view = view[view["title"].str.contains(search, case=False, regex=False)]
    if selected_tags:
        view = view[view["tags"].map(lambda tags: all(t in tags for t in selected_tags))]
    if publisher == GROUP_INDEPENDENT:
        view = view[view["group"] == GROUP_INDEPENDENT]
    elif publisher != "Todos":
        view = view[view["organization_name"] == publisher]
    view = view.sort_values(metrics.ARTICLE_SORT_OPTIONS[sort_label], ascending=False)

    st.caption(f"{len(view)} de {len(data)} artigos")
    ui.table(
        view[metrics.ARTICLE_COLUMNS],
        height=420,
        overrides={"number_reactions": ui.progress_column("number_reactions", data["number_reactions"].max())},
    )
