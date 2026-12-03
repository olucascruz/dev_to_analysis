"""Tab "Top × todos os posts": the week's top (bot) against every post of the period (API).

The two sources stay apart on disk; here they only meet in memory, by article id.
"""
from datetime import datetime

import pandas as pd
import streamlit as st

import charts
import metrics
import ui
from data import GROUP_ORG

HIGH_VOLUME_MIN_POSTS = 10
TAG_MIN_POSTS = 150
TAG_CHART_HEAD, TAG_CHART_TAIL = 12, 8


def _number(value: int) -> str:
    """30981 -> '30.981'."""
    return f"{value:,}".replace(",", ".")


def _percent(value: float, decimals: int = 1) -> str:
    return f"{value:.{decimals}f}%".replace(".", ",")


def render(top: pd.DataFrame, collection) -> None:
    ui.section_header(
        "Top × todos os posts",
        "O top comparado com tudo o que foi publicado no dev.to no mesmo período. "
        "Mostra o que é comum no top porque se destaca, e não só porque é comum em todo lugar.",
    )
    if collection is None:
        st.info(
            "Ainda não há coleta da API para a data desta extração. "
            "Rode `uv run python api_dev_to\\collect.py` no mesmo dia do bot."
        )
        return

    meta, all_posts = collection
    local_tz = datetime.fromisoformat(meta["collected_at"]).tzinfo
    start = all_posts["published_at"].min().tz_convert(local_tz)
    end = all_posts["published_at"].max().tz_convert(local_tz)

    ignore_high_volume = st.toggle(
        f"Desconsiderar autores com {HIGH_VOLUME_MIN_POSTS} ou mais posts no período",
        value=False,
        help="Contas que publicam dezenas de posts por dia, quase sempre sem nenhuma reação. "
        "Ligado, os posts delas saem da comparação.",
    )
    posts = metrics.mark_top(all_posts, top)
    volume = metrics.high_volume_authors(posts, HIGH_VOLUME_MIN_POSTS)
    if ignore_high_volume:
        posts = posts[~posts["author_username"].isin(volume["author_username"])]

    in_period = int(posts["in_top"].sum())
    days = round((end - start).total_seconds() / 86400)
    limited = "" if meta.get("complete", True) else (
        f" O período tem cerca de {days} dias, e não 7, porque sem chave a API só libera uns 30 mil posts."
    )
    st.caption(
        f"Comparação com {_number(len(posts))} posts publicados no dev.to entre {start:%d/%m %H:%M} e "
        f"{end:%d/%m %H:%M}, coletados pela API. {in_period} artigos do top saíram nesse período e entram "
        f"na comparação; os outros {len(top) - in_period} são mais antigos e ficam de fora.{limited}"
    )

    overview = metrics.reactions_overview(posts)
    kpis = st.columns(4)
    kpis[0].metric("Posts no período", _number(overview["posts"]))
    kpis[1].metric("Sem nenhuma reação", _percent(overview["zero_reactions_pct"]))
    kpis[2].metric("Reações para entrar no top", f"{overview['top_min_reactions']}+" if overview["top_min_reactions"] is not None else "–",
                   help="Menos reações entre os artigos do top publicados no período")
    kpis[3].metric("Posts com essa quantidade", _number(overview["above_top_min"]),
                   help="Posts do período que chegaram ao mínimo de reações do top")

    st.divider()
    _organizations(posts)
    st.divider()
    _tags(posts)
    st.divider()
    _reading_time(posts)
    st.divider()
    _high_volume(volume)


def _organizations(posts: pd.DataFrame) -> None:
    table = metrics.organization_comparison(posts)
    ui.section_header("Organizações", "Fatia dos posts publicados por organizações, no geral e no top.")
    org = table.set_index("group").loc[GROUP_ORG] if GROUP_ORG in set(table["group"]) else None
    independent = table.set_index("group").drop(GROUP_ORG, errors="ignore")
    if org is not None and not independent.empty:
        st.markdown(
            f"**{_percent(org['todos_pct'])}** de todos os posts são de organizações, contra "
            f"**{_percent(org['top_pct'])}** do top. Um post de organização teve "
            f"**{_percent(org['chance'], 2)}** de chance de entrar no top; um independente, "
            f"**{_percent(independent['chance'].iloc[0], 2)}**."
        )
    col_chart, col_table = st.columns([3, 2])
    with col_chart:
        st.altair_chart(charts.share_dumbbell(table, "group"), use_container_width=True)
    with col_table:
        ui.table(table[["group", "todos_pct", "top_pct", "chance", "posts", "no_top"]])


def _tags(posts: pd.DataFrame) -> None:
    table = metrics.tag_comparison(posts, min_posts=TAG_MIN_POSTS)
    ui.section_header(
        "Tags",
        f"Só tags com {TAG_MIN_POSTS} ou mais posts no período: nas mais raras, um ou dois posts no top "
        f"já fazem o peso disparar. O gráfico mostra as {TAG_CHART_HEAD} mais comuns no top em relação ao geral "
        f"e as {TAG_CHART_TAIL} menos; a tabela traz todas.",
    )
    chart_rows = table if len(table) <= TAG_CHART_HEAD + TAG_CHART_TAIL else pd.concat(
        [table.head(TAG_CHART_HEAD), table.tail(TAG_CHART_TAIL)]
    )
    col_chart, col_table = st.columns([3, 2])
    with col_chart:
        st.altair_chart(charts.share_dumbbell(chart_rows, "tag"), use_container_width=True)
    with col_table:
        ui.table(table, height=min(ui.full_height(table), 640))


def _reading_time(posts: pd.DataFrame) -> None:
    table = metrics.reading_time_comparison(posts)
    ui.section_header("Tempo de leitura", "Fatia dos posts em cada faixa de tempo de leitura, no geral e no top.")
    col_chart, col_table = st.columns([3, 2])
    with col_chart:
        st.altair_chart(charts.share_dumbbell(table, "faixa"), use_container_width=True)
    with col_table:
        ui.table(table, height="full")


def _high_volume(volume: pd.DataFrame) -> None:
    ui.section_header(
        f"Autores com {HIGH_VOLUME_MIN_POSTS} ou mais posts no período",
        "Contas que publicam em volume muito alto. Somam uma parte grande de todos os posts, "
        "mas quase nenhuma reação.",
    )
    if volume.empty:
        st.caption("Nenhum autor nessa faixa.")
        return
    st.markdown(
        f"**{_number(len(volume))} autores** publicaram {_number(int(volume['posts'].sum()))} posts "
        f"e receberam {_number(int(volume['reacoes_total'].sum()))} reações no total. Os 10 que mais publicaram:"
    )
    ui.table(volume.head(10)[["author_name", "author_username", "url", "posts", "reacoes_total", "no_top"]], height="full")
