"""Loading and aggregations, checked against the hand-made ARTICLES in conftest.py."""
import math

import pandas as pd

import data
import metrics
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


# ---------------------------------------------------------------- top x every post (API)


def test_load_api_collection_missing_returns_none(tmp_path, monkeypatch):
    monkeypatch.setattr(data, "API_DATA_DIR", str(tmp_path))
    assert data.load_api_collection("2026-12-02") is None


def test_load_api_collection_types(api_posts):
    assert len(api_posts) == 20
    assert api_posts.loc[0, "tags"] == ["ai", "python"]  # same list format as the bot
    assert api_posts["in_top"].sum() == 6  # matched by id
    assert (api_posts["organization_slug"] == "").sum() == 14  # empty stays "", not NaN


def test_organization_comparison(api_posts):
    table = metrics.organization_comparison(api_posts).set_index("group")
    org, independent = table.loc["Organização"], table.loc["Independente"]
    assert (org["posts"], org["no_top"]) == (6, 4)
    assert org["todos_pct"] == 30  # 6 of 20
    assert round(org["top_pct"], 1) == 66.7  # 4 of 6
    assert round(org["chance"], 1) == 66.7  # 4 of its 6 posts made it
    assert round(independent["chance"], 1) == 14.3  # 2 of 14


def test_tag_comparison_weight(api_posts):
    assert "webdev" not in set(metrics.tag_comparison(api_posts, min_posts=2)["tag"])  # 1 post only
    tags = metrics.tag_comparison(api_posts, min_posts=1).set_index("tag")
    # ai: 5 of 20 posts (25%), 3 of the 6 top (50%) -> 2x
    assert (tags.loc["ai", "posts"], tags.loc["ai", "no_top"]) == (5, 3)
    assert tags.loc["ai", "peso"] == 2
    assert tags.loc["news", "peso"] == 0
    assert tags.index[-1] == "news"  # least over-represented last


def test_reading_time_comparison(api_posts):
    table = metrics.reading_time_comparison(api_posts).set_index("faixa")
    # minutes: top 2,5,12,8,1,4; spammer 12x 1; erin 2x 3 -> 1–3 min: 2 top + 14 others = 16
    assert table.loc["1–3 min", "posts"] == 16
    assert round(table.loc["1–3 min", "top_pct"], 1) == 33.3


def test_high_volume_authors_and_reactions(api_posts):
    volume = metrics.high_volume_authors(api_posts, min_posts=10)
    assert list(volume["author_username"]) == ["spammer"]
    assert (volume.loc[0, "posts"], volume.loc[0, "reacoes_total"]) == (12, 0)
    assert volume.loc[0, "url"] == "https://dev.to/spammer"
    overview = metrics.reactions_overview(api_posts)
    assert overview["zero_reactions_pct"] == 65  # 12 spammer + 1 top article with 0 reactions
    assert overview["top_min_reactions"] == 0


# ---------------------------------------------------------------- choices shared by both front-ends


def test_overview_kpis_and_highlights(articles_df):
    kpis = {k["label"]: k["value"] for k in metrics.overview_kpis(articles_df)}
    assert kpis["Artigos"] == "6"
    assert kpis["Publicados por organizações"] == "67%"  # 4 of 6
    cards = {c["label"]: c for c in metrics.highlights(articles_df)}
    assert cards["Mais reagido"]["article"]["title"] == "We're hiring"  # 200 reactions
    assert cards["Mais reagido"]["metric"] == "200 reações"
    # pool = reactions >= median (40): 100, 50, 200 -> best comments/reaction is "My AI agent" (60/50)
    assert cards["Mais conversa por reação"]["article"]["title"] == "My AI agent"
    assert metrics.author_line(cards["Mais reagido"]["article"]) == "Dave · The DEV Team"


def test_chart_rows_choose_points_and_labels(articles_df):
    authors = metrics.author_chart_rows(metrics.author_summary(articles_df))
    assert set(authors["author_username"]) == {"alice", "bob"}  # 2+ articles only
    assert authors["label"].all()
    tags = metrics.tag_chart_rows(metrics.tag_summary(articles_df))
    assert set(tags["tag"]) == {"ai", "python"}  # tags in 2+ articles
    orgs = metrics.org_chart_rows(metrics.organization_summary(articles_df), label_min_articles=2)
    assert list(orgs.loc[orgs["label"], "organization_name"]) == ["Acme"]


def test_with_publisher_and_comparison_rows(articles_df):
    top = metrics.with_publisher(metrics.top_articles_of_top_authors(articles_df, n_authors=1))
    assert list(top["publicado_por"]) == ["Acme", "Independente"]
    table = pd.DataFrame({"tag": list("abcdefgh"), "peso": range(8, 0, -1)})
    assert list(metrics.comparison_chart_rows(table, head=2, tail=1)["tag"]) == ["a", "b", "h"]
    assert len(metrics.comparison_chart_rows(table, head=5, tail=5)) == 8  # small table: everything


def test_column_format_shared_rules():
    from labels import column_format

    assert column_format("url")["kind"] == "link"
    assert column_format("reacoes_mediana") == {"label": "Mediana de reações", "kind": "int", "width": None, "help": None}
    assert column_format("leitura_mediana")["kind"] == "minutes"
    assert column_format("peso")["help"].startswith("Quantas vezes")
    assert column_format("artigos")["kind"] is None  # default display


def test_texts_with_numbers(api_posts):
    import texts

    sentence = texts.organization_sentence(metrics.organization_comparison(api_posts))
    assert texts.markdown(sentence).startswith("**30,0%** de todos os posts são de organizações, contra **66,7%** do top")
    assert texts.number(30981) == "30.981"
    assert texts.times(23.04) == "23,0×"
