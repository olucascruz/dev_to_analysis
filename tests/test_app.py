"""The whole dashboard running in Streamlit's AppTest, on a copy of the app with test data."""
import sys

import pytest
import streamlit as st
from streamlit.testing.v1 import AppTest

from conftest import API_POSTS, ARTICLES, write_api_collection, write_extraction

APP_FILE = "app.py"


@pytest.fixture
def run_app(monkeypatch):
    """Runs the copied app, importing its own modules (not the ones already loaded by other tests)."""

    def run(src):
        local_modules = {p.stem for p in src.glob("*.py")} | {p.name for p in src.iterdir() if p.is_dir()}
        for name in list(sys.modules):
            if name.split(".")[0] in local_modules:
                monkeypatch.delitem(sys.modules, name)
        monkeypatch.syspath_prepend(str(src))
        st.cache_data.clear()
        return AppTest.from_file(str(src / APP_FILE), default_timeout=120).run()

    return run


def captions(at):
    return [c.value for c in at.caption]


def test_dashboard_renders_every_section(dashboard_copy, run_app):
    write_extraction(dashboard_copy.parent.parent / "data", ARTICLES)
    at = run_app(dashboard_copy)

    assert not at.exception
    assert not at.error
    subheaders = [h.value for h in at.subheader]
    for title in ("Destaques", "Tags: popularidade × engajamento", "Usuários: volume × engajamento",
                  "Organizações: volume × engajamento", "Tempo de leitura × engajamento"):
        assert title in subheaders


def test_dev_team_posts_hidden_by_default_and_toggle_shows_them(dashboard_copy, run_app):
    write_extraction(dashboard_copy.parent.parent / "data", ARTICLES)
    at = run_app(dashboard_copy)

    assert at.metric[0].value == "5"  # 6 articles, 1 from devteam hidden
    assert any("1 posts da equipe DEV ocultos" in c for c in captions(at))

    at.toggle[0].set_value(True).run()
    assert not at.exception
    assert at.metric[0].value == "6"
    assert not any("ocultos" in c for c in captions(at))


def test_title_search_filters_the_articles_table(dashboard_copy, run_app):
    write_extraction(dashboard_copy.parent.parent / "data", ARTICLES)
    at = run_app(dashboard_copy)

    at.text_input[0].input("agent").run()
    assert not at.exception
    assert "2 de 5 artigos" in captions(at)


def test_without_data_shows_error_and_stops(dashboard_copy, run_app):
    at = run_app(dashboard_copy)  # no data/ folder written

    assert not at.exception
    assert "Nenhuma extração encontrada" in at.error[0].value
    assert not at.subheader


def test_top_vs_all_tab_with_api_collection(dashboard_copy, run_app):
    root = dashboard_copy.parent.parent
    write_extraction(root / "data", ARTICLES)
    write_api_collection(root / "api_dev_to" / "data", API_POSTS)
    at = run_app(dashboard_copy)

    assert not at.exception
    subheaders = [h.value for h in at.subheader]
    for title in ("Top × todos os posts", "Organizações", "Tags", "Tempo de leitura"):
        assert title in subheaders
    # DEV team hidden by default in both sources: 20 API posts - 1 devteam
    assert "19" in [m.value for m in at.metric]

    at.toggle[1].set_value(True).run()  # ignore high-volume authors: the spammer's 12 posts go away
    assert not at.exception
    assert "7" in [m.value for m in at.metric]


def test_top_vs_all_tab_without_api_collection(dashboard_copy, run_app):
    write_extraction(dashboard_copy.parent.parent / "data", ARTICLES)
    at = run_app(dashboard_copy)

    assert not at.exception
    assert any("Ainda não há coleta da API" in i.value for i in at.info)
