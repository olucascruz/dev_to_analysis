"""One function per page of the site, returning its blocks. Same content and order as the
Streamlit sections (sections/*.py), built from the same metrics and texts."""
import pandas as pd

import metrics
import texts
from data import GROUP_INDEPENDENT

from . import blocks as b
from . import chart_data

TOP_ORGS_COLUMNS = ["organization_name", "title", "number_reactions", "number_comments", "url"]
USERS_TABLE_COLUMNS = ["author_name", "artigos", "reacoes_total", "reacoes_mediana", "comentarios_total", "organizacoes"]
HIGH_VOLUME_COLUMNS = ["author_name", "author_username", "url", "posts", "reacoes_total", "no_top"]


def overview(df: pd.DataFrame) -> dict:
    """General numbers and highlight cards."""
    cards = [
        {
            "label": card["label"],
            "title": card["article"]["title"],
            "url": card["article"]["url"],
            "author": metrics.author_line(card["article"]),
            "metric": card["metric"],
        }
        for card in metrics.highlights(df)
    ]
    return {"blocks": [
        b.kpis(metrics.overview_kpis(df)),
        b.divider(),
        b.header(*texts.HEADERS["highlights"]),
        {"type": "cards", "items": cards},
    ]}


# px: the list scrolls inside its box, with the header fixed, instead of stretching the page
ARTICLES_TABLE_HEIGHT = 560


def articles(df: pd.DataFrame) -> dict:
    """The articles list: the browser only searches, filters and sorts these rows."""
    hidden = {"tags": {"hidden": True}, "group": {"hidden": True}}
    table = b.table(
        df, metrics.ARTICLE_COLUMNS + ["tags", "group"],
        overrides={**b.progress("number_reactions", df["number_reactions"].max()), **hidden},
        max_height=ARTICLES_TABLE_HEIGHT,
    )
    return {
        "title": texts.ARTICLES_EXPANDER,
        "filters": {
            "tags": metrics.tag_summary(df)["tag"].tolist(),
            "publishers": metrics.publisher_options(df),
            "independent": GROUP_INDEPENDENT,
            "sort": [{"label": label, "key": key} for label, key in metrics.ARTICLE_SORT_OPTIONS.items()],
        },
        "table": table,
    }


def tags(df: pd.DataFrame) -> dict:
    tag_table = metrics.tag_summary(df)
    words = metrics.top_title_words(df["title"], n=10)
    return {"blocks": [
        b.header(*texts.HEADERS["tags"]),
        b.row([3, 2],
              b.chart("scatter-log", "Tags: artigos com a tag por mediana de reações",
                      chart_data.scatter_log(metrics.tag_chart_rows(tag_table))),
              b.table(tag_table, max_height=380)),
        b.divider(),
        b.header(*texts.HEADERS["title_words"]),
        b.row([2, 3], b.table(words, overrides=b.progress("ocorrencias", words["ocorrencias"].max()))),
    ]}


def users(df: pd.DataFrame) -> dict:
    authors = metrics.author_summary(df)
    top_articles = metrics.with_publisher(metrics.top_articles_of_top_authors(df, n_authors=5, n_articles=3))
    return {"blocks": [
        b.header(*texts.users_header(authors)),
        b.row([3, 2],
              b.chart("bubble", "Usuários: artigos no top por mediana de reações",
                      chart_data.bubble(metrics.author_chart_rows(authors), "author_name",
                                        ["author_name", "author_username", "organizacoes", "artigos",
                                         "reacoes_mediana", "reacoes_total", "comentarios_total"])),
              b.table(authors, USERS_TABLE_COLUMNS, max_height=380)),
        b.text(texts.TOP_AUTHORS_TABLE, "strong"),
        b.table(top_articles),
    ]}


def organizations(df: pd.DataFrame) -> dict:
    orgs = metrics.organization_summary(df)
    return {"blocks": [
        b.header(*texts.HEADERS["groups"]),
        b.row([1, 1],
              b.table(metrics.group_summary(df)),
              b.stack(b.chart("strip", "Reações por artigo, organização e independente", chart_data.strip(df)),
                      b.text(texts.GROUP_STRIP_NOTE, "caption"))),
        b.divider(),
        b.header(*texts.organizations_header(orgs)),
        b.row([3, 2],
              b.chart("bubble", "Organizações: artigos no top por mediana de reações",
                      chart_data.bubble(metrics.org_chart_rows(orgs), "organization_name",
                                        ["organization_name", "artigos", "autores", "reacoes_mediana",
                                         "reacoes_total", "comentarios_total"])),
              b.table(orgs, max_height=380)),
        b.text(texts.TOP_ORGS_TABLE, "strong"),
        b.table(metrics.top_articles_of_top_organizations(df, n_orgs=5, n_articles=3), TOP_ORGS_COLUMNS),
    ]}


def reading_time(df: pd.DataFrame) -> dict:
    summary = metrics.reading_time_summary(df)
    one_decimal = {column: {"kind": "decimal1"} for column in ("reacoes_mediana", "comentarios_mediana")}
    return {"blocks": [
        b.header(*texts.HEADERS["reading_time"]),
        b.row([2, 2, 2],
              b.chart("bars", "Mediana de reações por faixa de tempo de leitura",
                      chart_data.bars(summary, "reacoes_mediana")),
              b.chart("bars", "Mediana de comentários por faixa de tempo de leitura",
                      chart_data.bars(summary, "comentarios_mediana")),
              b.table(summary, overrides=one_decimal)),
    ]}


def top_vs_all(top: pd.DataFrame, collection, ignore_high_volume: bool) -> dict:
    """The week's top against every post of the period (API collection of the same date)."""
    header = b.header(*texts.HEADERS["top_vs_all"])
    if collection is None:
        return {"available": False, "blocks": [header, b.text(texts.NO_API_COLLECTION, "notice")]}

    meta, all_posts = collection
    posts = metrics.mark_top(all_posts, top)
    volume = metrics.high_volume_authors(posts, texts.HIGH_VOLUME_MIN_POSTS)
    if ignore_high_volume:
        posts = posts[~posts["author_username"].isin(volume["author_username"])]

    org_table = metrics.organization_comparison(posts)
    tag_table = metrics.tag_comparison(posts, min_posts=texts.COMPARISON_TAG_MIN_POSTS)
    reading_table = metrics.reading_time_comparison(posts)
    sentence = texts.organization_sentence(org_table)

    page = [
        header,
        {"type": "variant-toggle"},  # where the site puts the "ignore high-volume authors" switch
        b.text(texts.top_vs_all_caption(meta, posts, len(top)), "caption"),
        b.kpis(texts.reactions_kpis(metrics.reactions_overview(posts))),
        b.divider(),
        b.header(*texts.HEADERS["comparison_orgs"]),
        *([b.text(sentence)] if sentence else []),
        b.row([3, 2],
              b.chart("dumbbell", "Organizações: fatia em todos os posts e no top",
                      chart_data.dumbbell(org_table, "group")),
              b.table(org_table, ["group", "todos_pct", "top_pct", "chance", "posts", "no_top"])),
        b.divider(),
        b.header(*texts.HEADERS["comparison_tags"]),
        b.row([3, 2],
              b.chart("dumbbell", "Tags: fatia em todos os posts e no top",
                      chart_data.dumbbell(metrics.comparison_chart_rows(
                          tag_table, texts.COMPARISON_TAG_HEAD, texts.COMPARISON_TAG_TAIL), "tag")),
              b.table(tag_table, max_height=640)),
        b.divider(),
        b.header(*texts.HEADERS["comparison_reading"]),
        b.row([3, 2],
              b.chart("dumbbell", "Tempo de leitura: fatia em todos os posts e no top",
                      chart_data.dumbbell(reading_table, "faixa")),
              b.table(reading_table)),
        b.divider(),
        b.header(*texts.HEADERS["high_volume"]),
    ]
    if volume.empty:
        page.append(b.text("Nenhum autor nessa faixa.", "caption"))
    else:
        page += [b.text(texts.high_volume_sentence(volume)), b.table(volume.head(10), HIGH_VOLUME_COLUMNS)]
    return {"available": True, "blocks": page}
