"""Dashboard page: header, extraction selector, DEV team option, summary, articles list and tabs.

Run with: uv run streamlit run visualization\\src\\app.py
Each part of the page lives in sections/; data loading in data.py, aggregations in metrics.py.
"""
import os
from datetime import datetime

import streamlit as st

import data
from sections import articles, organizations, overview, reading_time, tags, top_vs_all, users

CSS_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "style.css")


@st.cache_data
def load_extraction(json_path: str):
    return data.load_extraction(json_path)


@st.cache_data
def load_api_collection(date: str):
    return data.load_api_collection(date)


def main():
    st.set_page_config(layout="wide", page_title="dev.to top week")

    try:
        with open(CSS_PATH, encoding="utf-8") as css:
            st.markdown(f"<style>{css.read()}</style>", unsafe_allow_html=True)
    except OSError as ex:
        # Without the CSS the dashboard still works, only with the default style.
        print(f"[aviso] style.css não carregado: {ex}")

    index = data.load_index()
    if index is None:
        st.error(
            f"Nenhuma extração encontrada: `{data.INDEX_PATH}`\n\n"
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

    # Everything below (numbers, highlights, table, charts) uses `df`, already filtered.
    is_dev_team = all_data["organization_slug"] == data.DEV_TEAM_SLUG
    df = all_data if show_dev_team else all_data[~is_dev_team]
    hidden = "" if show_dev_team or not is_dev_team.any() else f" · {int(is_dev_team.sum())} posts da equipe DEV ocultos"

    with col_title:
        st.title("Top da semana no dev.to")
        st.caption(
            f"{meta['count']} artigos mais reagidos da semana{hidden} · coletados em "
            f"{extracted_at.strftime('%d/%m/%Y às %H:%M')} · fonte: {meta['source']}"
        )

    # ---------- Resumo: números gerais e destaques ----------
    overview.render(df)

    # ---------- Lista completa: só aparece se a pessoa pedir ----------
    # Fixed label: if it changed (e.g. with the count), Streamlit would recreate the expander and close it.
    with st.expander("🔎 Explorar todos os artigos — buscar, filtrar e ordenar"):
        articles.render(df)

    st.divider()

    # ---------- Análises em abas ----------
    tab_tags, tab_users, tab_orgs, tab_reading, tab_all = st.tabs(
        ["Tags e títulos", "Usuários", "Organizações", "Tempo de leitura", "Top × todos os posts"]
    )
    with tab_tags:
        tags.render(df)
    with tab_users:
        users.render(df)
    with tab_orgs:
        organizations.render(df)
    with tab_reading:
        reading_time.render(df)
    with tab_all:
        # Collection made by api_dev_to/collect.py on the same date; the DEV team option applies to it too.
        collection = load_api_collection(date)
        if collection is not None and not show_dev_team:
            meta_api, posts = collection
            collection = (meta_api, posts[posts["organization_slug"] != data.DEV_TEAM_SLUG])
        top_vs_all.render(df, collection)


if __name__ == "__main__":
    main()
