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


# ---------------------------------------------------------------- helpers


def author_line(row) -> str:
    """'Jess Lee · The DEV Team', or just the author's name for independent posts."""
    if row["organization_name"]:
        return f"{row['author_name']} · {row['organization_name']}"
    return row["author_name"]


def title_markdown(row) -> str:
    """The title as a markdown link to the article (plain text if the extraction has no URL)."""
    title = row["title"].replace("[", "\\[").replace("]", "\\]")
    return f"[{title}]({row['url']})" if row["url"] else title


def link_column():
    return st.column_config.LinkColumn("Link", display_text="abrir ↗", width="small")


def full_height(df: pd.DataFrame) -> int:
    """Table height that shows every row, without inner scroll."""
    return (len(df) + 1) * 35 + 3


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


# ---------------------------------------------------------------- sections


def render_overview(data: pd.DataFrame) -> None:
    """General numbers and the highlight cards."""
    org_share = (data["group"] == utils.GROUP_ORG).mean()
    kpis = st.columns(5)
    kpis[0].metric("Artigos", len(data))
    kpis[1].metric("Publicados por organizações", f"{org_share:.0%}")
    kpis[2].metric("Mediana de reações", f"{data['number_reactions'].median():.0f}")
    kpis[3].metric("Mediana de comentários", f"{data['number_comments'].median():.0f}")
    kpis[4].metric("Mediana de leitura", f"{data['minutes_to_read'].median():.0f} min")

    st.divider()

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


def render_articles(data: pd.DataFrame) -> None:
    """Every article, with search, filters and sorting: the place to mine the best ones."""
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
                "Coment. por reação", help="Acima de 1, o artigo teve mais comentários do que reações", format="%.2f"
            ),
            "minutes_to_read": st.column_config.NumberColumn("Leitura", format="%d min"),
            "tags_text": st.column_config.TextColumn("Tags"),
        },
    )


def render_groups(data: pd.DataFrame) -> None:
    """B: organization vs independent."""
    section_header(
        "Organização vs. independente",
        "Artigos publicados por organizações comparados aos publicados pelos próprios autores.",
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
                "reacoes_mediana": st.column_config.NumberColumn("Mediana de reações", format="%.0f"),
                "comentarios_mediana": st.column_config.NumberColumn("Mediana de comentários", format="%.0f"),
                "leitura_mediana": st.column_config.NumberColumn("Mediana de leitura", format="%.0f min"),
            },
        )
    with col_chart:
        st.altair_chart(charts.group_strip(data), use_container_width=True)
        st.caption("Cada ponto é um artigo; o traço escuro marca a mediana do grupo.")


def render_organizations(data: pd.DataFrame) -> None:
    """A: organizations, volume x engagement, and the best articles of the biggest ones."""
    orgs = utils.organization_summary(data)
    section_header(
        "Organizações: volume × engajamento",
        f"{len(orgs)} organizações no top. Quanto mais à direita, mais artigos; quanto mais alto, "
        "mais reações por artigo. O tamanho do ponto indica o total de reações.",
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
                "reacoes_total": "Total de reações",
                "reacoes_mediana": st.column_config.NumberColumn("Mediana de reações", format="%.0f"),
                "comentarios_total": "Total de comentários",
            },
        )

    st.markdown("**Os 3 artigos mais reagidos das 5 organizações com mais artigos no top**")
    top_org_articles = utils.top_articles_of_top_organizations(data, n_orgs=5, n_articles=3)
    st.dataframe(
        top_org_articles,
        hide_index=True,
        use_container_width=True,
        height=full_height(top_org_articles),
        column_config={
            "organization_name": st.column_config.TextColumn("Organização"),
            "title": st.column_config.TextColumn("Título", width="large"),
            "number_reactions": st.column_config.NumberColumn("Reações"),
            "number_comments": st.column_config.NumberColumn("Comentários"),
            "url": link_column(),
        },
    )


def render_users(data: pd.DataFrame) -> None:
    """Users (authors), volume x engagement, and the best articles of the most frequent ones."""
    authors = utils.author_summary(data)
    recurring = int((authors["artigos"] >= 2).sum())
    section_header(
        "Usuários: volume × engajamento",
        f"{len(authors)} usuários no top; o gráfico mostra os {recurring} com 2 ou mais artigos. "
        "Quanto mais à direita, mais artigos; quanto mais alto, mais reações por artigo. "
        "O tamanho do ponto indica o total de reações.",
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
                "reacoes_total": "Total de reações",
                "reacoes_mediana": st.column_config.NumberColumn("Mediana de reações", format="%.0f"),
                "comentarios_total": "Total de comentários",
            },
        )

    st.markdown("**Os 3 artigos mais reagidos dos 5 usuários com mais artigos no top**")
    top_author_articles = utils.top_articles_of_top_authors(data, n_authors=5, n_articles=3)
    top_author_articles["organization_name"] = top_author_articles["organization_name"].replace("", utils.GROUP_INDEPENDENT)
    st.dataframe(
        top_author_articles,
        hide_index=True,
        use_container_width=True,
        height=full_height(top_author_articles),
        column_config={
            "author_name": st.column_config.TextColumn("Usuário"),
            "title": st.column_config.TextColumn("Título", width="large"),
            "organization_name": st.column_config.TextColumn("Publicado por"),
            "number_reactions": st.column_config.NumberColumn("Reações"),
            "number_comments": st.column_config.NumberColumn("Comentários"),
            "url": link_column(),
        },
    )


def render_tags(data: pd.DataFrame) -> None:
    """C: tags, popularity x engagement."""
    tags = utils.tag_summary(data)
    section_header(
        "Tags: popularidade × engajamento",
        "Quanto mais à direita, mais frequente o assunto; quanto mais alto, mais reações por artigo. "
        "O gráfico mostra as tags presentes em 2 ou mais artigos.",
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
                "reacoes_mediana": st.column_config.NumberColumn("Mediana de reações", format="%.0f"),
                "comentarios_mediana": st.column_config.NumberColumn("Mediana de comentários", format="%.0f"),
            },
        )


def render_reading_time(data: pd.DataFrame) -> None:
    """Reading time ranges x median reactions and comments."""
    section_header(
        "Tempo de leitura × engajamento",
        "Mediana de reações e de comentários por faixa de tempo de leitura estimado pelo dev.to.",
    )
    summary = utils.reading_time_summary(data)
    col_reactions, col_comments, col_table = st.columns([2, 2, 2])
    with col_reactions:
        st.altair_chart(charts.reading_time_bars(summary, "reacoes_mediana", "Mediana de reações"), use_container_width=True)
    with col_comments:
        st.altair_chart(
            charts.reading_time_bars(summary, "comentarios_mediana", "Mediana de comentários"), use_container_width=True
        )
    with col_table:
        st.dataframe(
            summary,
            hide_index=True,
            use_container_width=True,
            height=full_height(summary),
            column_config={
                "faixa": "Leitura",
                "artigos": "Artigos",
                "reacoes_mediana": st.column_config.NumberColumn("Mediana de reações", format="%.1f"),
                "comentarios_mediana": st.column_config.NumberColumn("Mediana de comentários", format="%.1f"),
            },
        )


def render_title_words(data: pd.DataFrame) -> None:
    """Top 10 words in the titles."""
    section_header(
        "Palavras mais frequentes nos títulos",
        "As 10 palavras mais usadas nos títulos, sem contar números e palavras comuns do inglês, como the, to e how.",
    )
    words = utils.top_title_words(data["title"], n=10)
    col_table, _ = st.columns([2, 3])
    with col_table:
        st.dataframe(
            words,
            hide_index=True,
            use_container_width=True,
            height=full_height(words),
            column_config={
                "palavra": "Palavra",
                "ocorrencias": st.column_config.ProgressColumn(
                    "Ocorrências", format="%d", min_value=0, max_value=int(words["ocorrencias"].max())
                ),
            },
        )


# ---------------------------------------------------------------- page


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

    # ---------- Cabeçalho, seletor de extração e opção da equipe DEV ----------
    extractions = index["extractions"]
    col_title, col_select = st.columns([4, 1])
    with col_select:
        date = st.selectbox(
            "Extração",
            [e["date"] for e in extractions],
            format_func=lambda d: datetime.fromisoformat(d).strftime("%d/%m/%Y"),
        )
        show_dev_team = st.toggle(
            "Incluir posts da equipe DEV",
            value=False,
            help="Anúncios, threads semanais e o Top 7 publicados pela The DEV Team. "
            "Ficam ocultos por padrão para destacar os artigos da comunidade.",
        )
    entry = next(e for e in extractions if e["date"] == date)
    meta, all_data = load_extraction(entry["json"])
    extracted_at = datetime.fromisoformat(meta["extracted_at"])

    # Everything below (numbers, highlights, table, charts) uses `data`, already filtered.
    is_dev_team = all_data["organization_slug"] == utils.DEV_TEAM_SLUG
    data = all_data if show_dev_team else all_data[~is_dev_team]
    hidden = "" if show_dev_team or not is_dev_team.any() else f" · {int(is_dev_team.sum())} posts da equipe DEV ocultos"

    with col_title:
        st.title("Top da semana no dev.to")
        st.caption(
            f"{meta['count']} artigos mais reagidos da semana{hidden} · coletados em "
            f"{extracted_at.strftime('%d/%m/%Y às %H:%M')} · fonte: {meta['source']}"
        )

    # ---------- Resumo: números gerais e destaques ----------
    render_overview(data)

    # ---------- Lista completa: só aparece se a pessoa pedir ----------
    # Fixed label: if it changed (e.g. with the count), Streamlit would recreate the expander and close it.
    with st.expander("🔎 Explorar todos os artigos — buscar, filtrar e ordenar"):
        render_articles(data)

    st.divider()

    # ---------- Análises em abas ----------
    tab_tags, tab_users, tab_orgs, tab_reading = st.tabs(["Tags e títulos", "Usuários", "Organizações", "Tempo de leitura"])
    with tab_reading:
        render_reading_time(data)
    with tab_tags:
        render_tags(data)
        st.divider()
        render_title_words(data)
    with tab_users:
        render_users(data)
    with tab_orgs:
        render_groups(data)
        st.divider()
        render_organizations(data)


if __name__ == "__main__":
    main()
