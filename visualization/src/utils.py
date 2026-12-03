"""Leitura das extrações em data/ e agregações usadas pelo painel."""
import json
import os
import re
from collections import Counter

import pandas as pd
from wordcloud import STOPWORDS  # English stopword list, the same one the old word cloud used

DATA_DIR = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "data"))
INDEX_PATH = os.path.join(DATA_DIR, "index.json")

# Organization of dev.to's own staff: announcements, weekly threads, "Top 7 Featured" etc.
DEV_TEAM_SLUG = "devteam"

GROUP_ORG = "Organização"
GROUP_INDEPENDENT = "Independente"


def load_index():
    """Returns data/index.json as a dict, or None if it does not exist or is invalid."""
    try:
        with open(INDEX_PATH, encoding="utf-8") as file:
            index = json.load(file)
        return index if index.get("extractions") else None
    except (OSError, ValueError):
        return None


def load_extraction(json_relative_path: str):
    """Loads one extraction (path relative to data/). Returns (metadata, DataFrame)."""
    with open(os.path.join(DATA_DIR, os.path.normpath(json_relative_path)), encoding="utf-8") as file:
        doc = json.load(file)
    df = pd.DataFrame(doc["articles"])
    if "url" not in df:  # extractions made before the bot collected the article URL
        df["url"] = None
    df["rank"] = range(1, len(df) + 1)
    df["group"] = df["organization_slug"].map(lambda slug: GROUP_ORG if slug else GROUP_INDEPENDENT)
    # Comments per reaction: > 1 means the article generated more conversation than applause.
    df["comments_per_reaction"] = (df["number_comments"] / df["number_reactions"].where(df["number_reactions"] > 0)).round(2)
    df["tags_text"] = df["tags"].map(lambda tags: ", ".join(tags))
    meta = {key: value for key, value in doc.items() if key != "articles"}
    return meta, df


def group_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Organization vs independent: number of articles and medians."""
    return (
        df.groupby("group")
        .agg(
            artigos=("id", "count"),
            reacoes_mediana=("number_reactions", "median"),
            comentarios_mediana=("number_comments", "median"),
            leitura_mediana=("minutes_to_read", "median"),
        )
        .reindex([GROUP_ORG, GROUP_INDEPENDENT])
        .dropna(how="all")
        .reset_index()
    )


def organization_summary(df: pd.DataFrame) -> pd.DataFrame:
    """One row per organization: articles, authors and reactions."""
    orgs = df[df["organization_slug"] != ""]
    return (
        orgs.groupby("organization_name")
        .agg(
            artigos=("id", "count"),
            autores=("author_username", "nunique"),
            reacoes_total=("number_reactions", "sum"),
            reacoes_mediana=("number_reactions", "median"),
            comentarios_total=("number_comments", "sum"),
        )
        .sort_values(["artigos", "reacoes_total"], ascending=False)
        .reset_index()
    )


def author_summary(df: pd.DataFrame) -> pd.DataFrame:
    """One row per author: articles, organizations they published for, and reactions."""

    def publishers(names: pd.Series) -> str:
        # "Independente" for posts without organization; organizations in alphabetical order.
        labels = {name if name else GROUP_INDEPENDENT for name in names}
        return ", ".join(sorted(labels - {GROUP_INDEPENDENT}) + sorted(labels & {GROUP_INDEPENDENT}))

    return (
        df.groupby("author_username")
        .agg(
            author_name=("author_name", "first"),
            organizacoes=("organization_name", publishers),
            artigos=("id", "count"),
            reacoes_total=("number_reactions", "sum"),
            reacoes_mediana=("number_reactions", "median"),
            comentarios_total=("number_comments", "sum"),
        )
        .sort_values(["artigos", "reacoes_total"], ascending=False)
        .reset_index()
    )


def top_articles_of_top_organizations(df: pd.DataFrame, n_orgs: int = 5, n_articles: int = 3) -> pd.DataFrame:
    """The n_articles most reacted articles of each of the n_orgs organizations with most articles in the top.

    Organizations keep the order of organization_summary (articles, then total reactions).
    """
    top_orgs = organization_summary(df)["organization_name"].head(n_orgs).tolist()
    return _top_articles_of(df, "organization_name", top_orgs, n_articles)[
        ["organization_name", "title", "number_reactions", "number_comments", "url"]
    ]


def top_articles_of_top_authors(df: pd.DataFrame, n_authors: int = 5, n_articles: int = 3) -> pd.DataFrame:
    """The n_articles most reacted articles of each of the n_authors authors with most articles in the top.

    Authors keep the order of author_summary (articles, then total reactions).
    """
    top_authors = author_summary(df)["author_username"].head(n_authors).tolist()
    return _top_articles_of(df, "author_username", top_authors, n_articles)[
        ["author_name", "title", "organization_name", "number_reactions", "number_comments", "url"]
    ]


def _top_articles_of(df: pd.DataFrame, column: str, values: list, n_articles: int) -> pd.DataFrame:
    """The n_articles most reacted articles of each value, in the order of `values`."""
    rows = [df[df[column] == value].nlargest(n_articles, "number_reactions") for value in values]
    return pd.concat(rows) if rows else df.head(0)


# Reading time ranges (minutes): label -> inclusive upper bound.
READING_TIME_RANGES = {"1–3 min": 3, "4–6 min": 6, "7–10 min": 10, "11+ min": float("inf")}


def reading_time_summary(df: pd.DataFrame) -> pd.DataFrame:
    """One row per reading time range: articles and median reactions/comments."""

    def range_of(minutes: int) -> str:
        return next(label for label, upper in READING_TIME_RANGES.items() if minutes <= upper)

    return (
        df.assign(faixa=df["minutes_to_read"].map(range_of))
        .groupby("faixa")
        .agg(
            artigos=("id", "count"),
            reacoes_mediana=("number_reactions", "median"),
            comentarios_mediana=("number_comments", "median"),
        )
        .reindex(list(READING_TIME_RANGES))
        .dropna(how="all")
        .reset_index()
    )


def tag_summary(df: pd.DataFrame) -> pd.DataFrame:
    """One row per tag: articles and median reactions/comments."""
    tags = df.explode("tags").dropna(subset=["tags"])
    return (
        tags.groupby("tags")
        .agg(
            artigos=("id", "count"),
            reacoes_mediana=("number_reactions", "median"),
            comentarios_mediana=("number_comments", "median"),
        )
        .sort_values(["artigos", "reacoes_mediana"], ascending=False)
        .reset_index()
        .rename(columns={"tags": "tag"})
    )


# Words like "c++", "c#", "node.js" and "don't" stay whole; surrounding punctuation is dropped.
WORD_PATTERN = re.compile(r"\w[\w+#'.-]*[\w+#]|\w")


def top_title_words(titles: pd.Series, n: int = 10) -> pd.DataFrame:
    """The n most frequent words in the titles, ignoring English stopwords and pure numbers.

    Counting is case-insensitive; each word is shown in its most common spelling (e.g. "AI").
    """
    counts, spellings = Counter(), {}
    for title in titles:
        for word in WORD_PATTERN.findall(title):
            key = word.lower()
            if key in STOPWORDS or key.isdigit() or len(key) < 2:
                continue
            counts[key] += 1
            spellings.setdefault(key, Counter())[word] += 1
    return pd.DataFrame(
        [(spellings[key].most_common(1)[0][0], total) for key, total in counts.most_common(n)],
        columns=["palavra", "ocorrencias"],
    )
