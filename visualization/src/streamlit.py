import os
from datetime import datetime

import pandas as pd
import streamlit as st

import charts
import utils

CSS_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "style.css")

SORT_OPTIONS = {
    "Reações": "number_reactions",
    "Comentários": "number_comments",
    "Comentários por reação": "comments_per_reaction",
    "Tempo de leitura": "minutes_to_read",
}


@st.cache_data
def load_extraction(json_path: str):
    return utils.load_extraction(json_path)


def author_line(row) -> str:
    """'Jess Lee for The DEV Team' or just the author's name."""
    author = f"{row['author_name']} (@{row['author_username']})"
    return f"{author} · for {row['organization_name']}" if row["organization_name"] else author


def title_markdown(row) -> str:
    """The title as a markdown link to the article (plain text if the extraction has no URL)."""
    title = row["title"].replace("[", "\\[").replace("]", "\\]")
    return f"[{title}]({row['url']})" if row["url"] else title


def link_column():
    return st.column_config.LinkColumn("Link", display_text="abrir ↗", width="small")


def highlight_card(label: str, row, metric: str) -> None:
    """Card with the article title in evidence, its author and the metric that put it there."""
    with st.container(border=True):
        st.caption(label)
        st.markdown(f"#### {title_markdown(row)}")
        st.markdown(author_line(row))
        st.caption(metric)


def section_header(title: str, subtitle: str) -> None:
    st.subheader(title)
    st.caption(subtitle)


def main():
    st.set_page_config(layout="wide", page_title="dev.to top week")

    try:
        with open(CSS_PATH, encoding="utf-8") as css:
            st.markdown(f"<style>{css.read()}</style>", unsafe_allow_html=True)
    except OSError as ex:
        # Without the CSS the dashboard still works, only with the default style.
        print(f"[aviso] style.css não carregado: {ex}")

    index = utils.load_index()
    if index is None:
        st.error(
            f"Nenhuma extração encontrada: `{utils.INDEX_PATH}`\n\n"
            "Rode o bot primeiro: `uv run python bot_dev_to\\bot.py`"
        )
        st.stop()

    # ---------- Cabeçalho e seletor de extração ----------
    extractions = index["extractions"]
    col_title, col_select = st.columns([4, 1])
    with col_select:
        date = st.selectbox(
            "Extração",
            [e["date"] for e in extractions],
            format_func=lambda d: datetime.fromisoformat(d).strftime("%d/%m/%Y"),
        )
    entry = next(e for e in extractions if e["date"] == date)
    meta, data = load_extraction(entry["json"])
    extracted_at = datetime.fromisoformat(meta["extracted_at"])

    with col_title:
        st.title("Top da semana no dev.to")
        st.caption(
            f"{meta['count']} artigos mais reagidos da semana · coletados em "
            f"{extracted_at.strftime('%d/%m/%Y às %H:%M')} · fonte: {meta['source']}"
        )

    # ---------- Números gerais ----------
    org_share = (data["group"] == utils.GROUP_ORG).mean()
    kpis = st.columns(5)
    kpis[0].metric("Artigos", len(data))
    kpis[1].metric("Publicados por organizações", f"{org_share:.0%}")
    kpis[2].metric("Mediana de reações", f"{data['number_reactions'].median():.0f}")
    kpis[3].metric("Mediana de comentários", f"{data['number_comments'].median():.0f}")
    kpis[4].metric("Mediana de leitura", f"{data['minutes_to_read'].median():.0f} min")

    st.divider()

    # ---------- Artigos: destaques ----------
    section_header("Destaques", "Os artigos que se destacaram em cada critério")
    most_reacted = data.loc[data["number_reactions"].idxmax()]
    most_commented = data.loc[data["number_comments"].idxmax()]
    # Conversation needs a minimum audience, otherwise 3 reactions + 6 comments would win.
    conversation_pool = data[data["number_reactions"] >= data["number_reactions"].median()]
    most_conversation = conversation_pool.loc[conversation_pool["comments_per_reaction"].idxmax()]
    longest_read = data.loc[data["minutes_to_read"].idxmax()]

    cards = st.columns(4)
    with cards[0]:
        highlight_card("Mais reagido", most_reacted, f"{most_reacted['number_reactions']} reações")
    with cards[1]:
        highlight_card("Mais comentado", most_commented, f"{most_commented['number_comments']} comentários")
    with cards[2]:
        highlight_card(
            "Mais conversa por reação",
            most_conversation,
            f"{most_conversation['number_comments']} comentários para {most_conversation['number_reactions']} reações",
        )
    with cards[3]:
        highlight_card("Leitura mais longa", longest_read, f"{longest_read['minutes_to_read']} min de leitura")

    # ---------- Artigos: explorador ----------
    section_header("Artigos", "Todos os artigos da extração. Filtre e ordene para encontrar os melhores.")
    filters = st.columns([2, 2, 2, 1])
    search = filters[0].text_input("Buscar no título", placeholder="ex.: agents, python, career")
    all_tags = utils.tag_summary(data)["tag"].tolist()
    selected_tags = filters[1].multiselect("Tags", all_tags, placeholder="Todas")
    publisher_options = ["Todos", utils.GROUP_INDEPENDENT] + sorted(
        data.loc[data["organization_name"] != "", "organization_name"].unique()
    )
    publisher = filters[2].selectbox("Publicado por", publisher_options)
    sort_label = filters[3].selectbox("Ordenar por", list(SORT_OPTIONS))

    view = data
    if search:
        view = view[view["title"].str.contains(search, case=False, regex=False)]
    if selected_tags:
        view = view[view["tags"].map(lambda tags: all(t in tags for t in selected_tags))]
    if publisher == utils.GROUP_INDEPENDENT:
        view = view[view["group"] == utils.GROUP_INDEPENDENT]
    elif publisher != "Todos":
        view = view[view["organization_name"] == publisher]
    view = view.sort_values(SORT_OPTIONS[sort_label], ascending=False)

    st.caption(f"{len(view)} de {len(data)} artigos")
    st.dataframe(
        view[[
            "rank", "title", "url", "author_name", "author_username", "organization_name",
            "number_reactions", "number_comments", "comments_per_reaction", "minutes_to_read", "tags_text",
        ]],
        hide_index=True,
        use_container_width=True,
        height=420,
        column_config={
            "rank": st.column_config.NumberColumn("#", help="Posição na página do dev.to", width="small"),
            "title": st.column_config.TextColumn("Título", width="large"),
            "url": link_column(),
            "author_name": st.column_config.TextColumn("Autor"),
            "author_username": st.column_config.TextColumn("Usuário"),
            "organization_name": st.column_config.TextColumn("Organização"),
            "number_reactions": st.column_config.ProgressColumn(
                "Reações", format="%d", min_value=0, max_value=int(data["number_reactions"].max())
            ),
            "number_comments": st.column_config.NumberColumn("Comentários"),
            "comments_per_reaction": st.column_config.NumberColumn(
                "Coment./reação", help="Acima de 1: mais conversa do que aplauso", format="%.2f"
            ),
            "minutes_to_read": st.column_config.NumberColumn("Leitura (min)"),
            "tags_text": st.column_config.TextColumn("Tags"),
        },
    )

    st.divider()

    # ---------- B: organização vs independente ----------
    section_header(
        "Organização vs. independente",
        "Artigos publicados para uma organização (\"autor for organização\") comparados aos publicados só pelo autor",
    )
    summary = utils.group_summary(data)
    col_table, col_chart = st.columns([1, 1])
    with col_table:
        st.dataframe(
            summary,
            hide_index=True,
            use_container_width=True,
            column_config={
                "group": "Grupo",
                "artigos": "Artigos",
                "reacoes_mediana": st.column_config.NumberColumn("Reações (mediana)", format="%.0f"),
                "comentarios_mediana": st.column_config.NumberColumn("Comentários (mediana)", format="%.0f"),
                "leitura_mediana": st.column_config.NumberColumn("Leitura (mediana, min)", format="%.0f"),
            },
        )
    with col_chart:
        st.altair_chart(charts.group_strip(data), use_container_width=True)
        st.caption("Cada ponto é um artigo; o traço escuro marca a mediana do grupo.")

    st.divider()

    # ---------- A: organizações ----------
    orgs = utils.organization_summary(data)
    section_header(
        "Organizações: volume × engajamento",
        f"{len(orgs)} organizações no top. Mais à direita: mais artigos; mais acima: cada artigo engaja mais. "
        "O tamanho do ponto é o total de reações.",
    )
    col_chart, col_table = st.columns([3, 2])
    with col_chart:
        st.altair_chart(charts.organizations_scatter(orgs), use_container_width=True)
    with col_table:
        st.dataframe(
            orgs,
            hide_index=True,
            use_container_width=True,
            height=380,
            column_config={
                "organization_name": "Organização",
                "artigos": "Artigos",
                "autores": "Autores",
                "reacoes_total": "Reações (total)",
                "reacoes_mediana": st.column_config.NumberColumn("Reações (mediana)", format="%.0f"),
                "comentarios_total": "Comentários (total)",
            },
        )

    st.markdown("**Os 3 artigos mais reagidos das 5 organizações com mais artigos no top**")
    top_org_articles = utils.top_articles_of_top_organizations(data, n_orgs=5, n_articles=3)
    st.dataframe(
        top_org_articles,
        hide_index=True,
        use_container_width=True,
        height=(len(top_org_articles) + 1) * 35 + 3,  # all rows visible, no inner scroll
        column_config={
            "organization_name": st.column_config.TextColumn("Organização"),
            "title": st.column_config.TextColumn("Título", width="large"),
            "number_reactions": st.column_config.NumberColumn("Reações"),
            "number_comments": st.column_config.NumberColumn("Comentários"),
            "url": link_column(),
        },
    )

    st.divider()

    # ---------- Usuários (autores) ----------
    authors = utils.author_summary(data)
    recurring = int((authors["artigos"] >= 2).sum())
    section_header(
        "Usuários: volume × engajamento",
        f"{len(authors)} usuários no top, {recurring} com 2 ou mais artigos (os únicos no gráfico). "
        "Mais à direita: mais artigos; mais acima: cada artigo engaja mais. O tamanho do ponto é o total de reações.",
    )
    col_chart, col_table = st.columns([3, 2])
    with col_chart:
        st.altair_chart(charts.authors_scatter(authors), use_container_width=True)
    with col_table:
        st.dataframe(
            # The username stays out of the table (the name is enough here); it is in the chart tooltip.
            authors[["author_name", "artigos", "reacoes_total", "reacoes_mediana", "comentarios_total", "organizacoes"]],
            hide_index=True,
            use_container_width=True,
            height=380,
            column_config={
                "author_name": "Usuário",
                "organizacoes": "Publicou por",
                "artigos": "Artigos",
                "reacoes_total": "Reações (total)",
                "reacoes_mediana": st.column_config.NumberColumn("Reações (mediana)", format="%.0f"),
                "comentarios_total": "Comentários (total)",
            },
        )

    st.markdown("**Os 3 artigos mais reagidos dos 5 usuários com mais artigos no top**")
    top_author_articles = utils.top_articles_of_top_authors(data, n_authors=5, n_articles=3)
    top_author_articles["organization_name"] = top_author_articles["organization_name"].replace("", utils.GROUP_INDEPENDENT)
    st.dataframe(
        top_author_articles,
        hide_index=True,
        use_container_width=True,
        height=(len(top_author_articles) + 1) * 35 + 3,  # all rows visible, no inner scroll
        column_config={
            "author_name": st.column_config.TextColumn("Usuário"),
            "title": st.column_config.TextColumn("Título", width="large"),
            "organization_name": st.column_config.TextColumn("Publicado por"),
            "number_reactions": st.column_config.NumberColumn("Reações"),
            "number_comments": st.column_config.NumberColumn("Comentários"),
            "url": link_column(),
        },
    )

    st.divider()

    # ---------- C: tags ----------
    tags = utils.tag_summary(data)
    section_header(
        "Tags: popularidade × engajamento",
        "Mais à direita: assunto mais frequente; mais acima: assunto que engaja mais por artigo. "
        "Tags presentes em só 1 artigo ficam de fora do gráfico.",
    )
    col_chart, col_table = st.columns([3, 2])
    with col_chart:
        st.altair_chart(charts.tags_scatter(tags), use_container_width=True)
    with col_table:
        st.dataframe(
            tags,
            hide_index=True,
            use_container_width=True,
            height=380,
            column_config={
                "tag": "Tag",
                "artigos": "Artigos",
                "reacoes_mediana": st.column_config.NumberColumn("Reações (mediana)", format="%.0f"),
                "comentarios_mediana": st.column_config.NumberColumn("Comentários (mediana)", format="%.0f"),
            },
        )

    st.divider()

    # ---------- Títulos ----------
    section_header(
        "Palavras mais frequentes nos títulos",
        "Top 10 nos títulos de todos os artigos, sem diferenciar maiúsculas. "
        "Palavras comuns do inglês (the, to, how...) e números ficam de fora.",
    )
    words = utils.top_title_words(data["title"], n=10)
    col_table, _ = st.columns([2, 3])
    with col_table:
        st.dataframe(
            words,
            hide_index=True,
            use_container_width=True,
            height=(len(words) + 1) * 35 + 3,  # all rows visible, no inner scroll
            column_config={
                "palavra": "Palavra",
                "ocorrencias": st.column_config.ProgressColumn(
                    "Ocorrências", format="%d", min_value=0, max_value=int(words["ocorrencias"].max())
                ),
            },
        )


if __name__ == "__main__":
    main()
