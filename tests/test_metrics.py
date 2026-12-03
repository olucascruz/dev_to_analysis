"""Loading and aggregations, checked against the hand-made ARTICLES in conftest.py."""
import math

import pandas as pd

import utils as metrics  # the aggregations module
import utils as data  # the loading module
from conftest import ARTICLES, article, write_extraction


# ---------------------------------------------------------------- loading


def test_load_extraction_adds_derived_columns(articles_df):
    df = articles_df
    assert list(df["rank"]) == [1, 2, 3, 4, 5, 6]
    assert list(df["group"]) == ["Organização", "Independente", "Organização", "Organização", "Organização", "Independente"]
    assert df.loc[0, "comments_per_reaction"] == 0.1
    assert df.loc[1, "comments_per_reaction"] == 1.2
    assert math.isnan(df.loc[5, "comments_per_reaction"])  # 0 reactions: no ratio
    assert df.loc[0, "tags_text"] == "ai, python"


def test_load_extraction_without_url_column(tmp_path, monkeypatch):
    # Extractions saved before the bot collected the URL have no "url" field.
    write_extraction(tmp_path, [article(1, "Old", "zoe", 5, 1, 3, ["ai"], url=False)])
    monkeypatch.setattr(data, "DATA_DIR", str(tmp_path))
    _, df = data.load_extraction("2026-12-02/data.json")
    assert df["url"].isna().all()


def test_load_index_missing_returns_none(tmp_path, monkeypatch):
    monkeypatch.setattr(data, "INDEX_PATH", str(tmp_path / "index.json"))
    assert data.load_index() is None


# ---------------------------------------------------------------- aggregations


def test_group_summary(articles_df):
    summary = metrics.group_summary(articles_df).set_index("group")
    assert summary.loc["Organização", "artigos"] == 4
    assert summary.loc["Independente", "artigos"] == 2
    assert summary.loc["Organização", "reacoes_mediana"] == 65  # median of 100, 30, 20, 200
    assert summary.loc["Independente", "reacoes_mediana"] == 25  # median of 50, 0


def test_organization_summary_order_and_counts(articles_df):
    orgs = metrics.organization_summary(articles_df)
    assert orgs.loc[0, "organization_name"] == "Acme"  # 2 articles, the others have 1
    acme = orgs.set_index("organization_name").loc["Acme"]
    assert (acme["artigos"], acme["autores"], acme["reacoes_total"]) == (2, 2, 130)


def test_author_summary_publishers_and_order(articles_df):
    authors = metrics.author_summary(articles_df).set_index("author_username")
    # alice and bob both have 2 articles; alice has more reactions (150 x 30), so she comes first.
    assert list(authors.index[:2]) == ["alice", "bob"]
    assert authors.loc["alice", "organizacoes"] == "Acme, Independente"
    assert authors.loc["carol", "organizacoes"] == "Beta"


def test_top_articles_of_top_authors(articles_df):
    top = metrics.top_articles_of_top_authors(articles_df, n_authors=1, n_articles=3)
    assert list(top["title"]) == ["Why AI? 8 tips for AI agents", "My AI agent"]  # alice, most reacted first


def test_top_articles_of_top_organizations(articles_df):
    top = metrics.top_articles_of_top_organizations(articles_df, n_orgs=1, n_articles=1)
    assert list(top["title"]) == ["Why AI? 8 tips for AI agents"]


def test_reading_time_summary_ranges(articles_df):
    summary = metrics.reading_time_summary(articles_df).set_index("faixa")
    # minutes: 2, 5, 12, 8, 1, 4
    assert summary["artigos"].to_dict() == {"1–3 min": 2, "4–6 min": 2, "7–10 min": 1, "11+ min": 1}
    assert summary.loc["1–3 min", "reacoes_mediana"] == 150  # median of 100, 200


def test_tag_summary(articles_df):
    tags = metrics.tag_summary(articles_df).set_index("tag")
    assert tags.index[0] == "ai"
    assert tags.loc["ai", "artigos"] == 3
    assert tags.loc["python", "artigos"] == 2


def test_top_title_words():
    words = metrics.top_title_words(pd.Series([a["title"] for a in ARTICLES]), n=3)
    counts = dict(zip(words["palavra"], words["ocorrencias"]))
    assert counts["AI"] == 4  # case-insensitive, shown in the most common spelling
    assert "the" not in {w.lower() for w in counts}  # English stopword
    assert "8" not in counts  # pure number
    all_words = metrics.top_title_words(pd.Series([a["title"] for a in ARTICLES]), n=50)["palavra"]
    assert "C++" in set(all_words)  # symbols kept in the word
