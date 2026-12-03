"""Tab "Top × todos os posts": the week's top (bot) against every post of the period (API).

The two sources stay apart on disk; here they only meet in memory, by article id.
"""
import pandas as pd
import streamlit as st

import charts
import metrics
import texts
import ui


def render(top: pd.DataFrame, collection) -> None:
    ui.section_header(*texts.HEADERS["top_vs_all"])
    if collection is None:
        st.info(texts.NO_API_COLLECTION)
        return

    meta, all_posts = collection
    ignore_high_volume = st.toggle(texts.HIGH_VOLUME_TOGGLE, value=False, help=texts.HIGH_VOLUME_HELP)
    posts = metrics.mark_top(all_posts, top)
    volume = metrics.high_volume_authors(posts, texts.HIGH_VOLUME_MIN_POSTS)
    if ignore_high_volume:
        posts = posts[~posts["author_username"].isin(volume["author_username"])]

    st.caption(texts.top_vs_all_caption(meta, posts, len(top)))
    kpis = texts.reactions_kpis(metrics.reactions_overview(posts))
    for column, kpi in zip(st.columns(len(kpis)), kpis):
        column.metric(kpi["label"], kpi["value"], help=kpi.get("help"))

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
    ui.section_header(*texts.HEADERS["comparison_orgs"])
    sentence = texts.organization_sentence(table)
    if sentence:
        st.markdown(texts.markdown(sentence))
    col_chart, col_table = st.columns([3, 2])
    with col_chart:
        st.altair_chart(charts.share_dumbbell(table, "group"), use_container_width=True)
    with col_table:
        ui.table(table[["group", "todos_pct", "top_pct", "chance", "posts", "no_top"]])


def _tags(posts: pd.DataFrame) -> None:
    table = metrics.tag_comparison(posts, min_posts=texts.COMPARISON_TAG_MIN_POSTS)
    ui.section_header(*texts.HEADERS["comparison_tags"])
    chart_rows = metrics.comparison_chart_rows(table, texts.COMPARISON_TAG_HEAD, texts.COMPARISON_TAG_TAIL)
    col_chart, col_table = st.columns([3, 2])
    with col_chart:
        st.altair_chart(charts.share_dumbbell(chart_rows, "tag"), use_container_width=True)
    with col_table:
        ui.table(table, height=min(ui.full_height(table), 640))


def _reading_time(posts: pd.DataFrame) -> None:
    table = metrics.reading_time_comparison(posts)
    ui.section_header(*texts.HEADERS["comparison_reading"])
    col_chart, col_table = st.columns([3, 2])
    with col_chart:
        st.altair_chart(charts.share_dumbbell(table, "faixa"), use_container_width=True)
    with col_table:
        ui.table(table, height="full")


def _high_volume(volume: pd.DataFrame) -> None:
    ui.section_header(*texts.HEADERS["high_volume"])
    if volume.empty:
        st.caption("Nenhum autor nessa faixa.")
        return
    st.markdown(texts.markdown(texts.high_volume_sentence(volume)))
    ui.table(volume.head(10)[["author_name", "author_username", "url", "posts", "reacoes_total", "no_top"]], height="full")
