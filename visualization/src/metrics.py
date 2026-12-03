"""Aggregations the dashboard shows: per group, organization, user, tag, reading time and title word."""
import re
from collections import Counter

import pandas as pd
from wordcloud import STOPWORDS  # English stopword list, the same one the old word cloud used

from data import GROUP_INDEPENDENT, GROUP_ORG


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


def _reading_range(minutes: int) -> str:
    return next(label for label, upper in READING_TIME_RANGES.items() if minutes <= upper)


def reading_time_summary(df: pd.DataFrame) -> pd.DataFrame:
    """One row per reading time range: articles and median reactions/comments."""
    return (
        df.assign(faixa=df["minutes_to_read"].map(_reading_range))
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


# ---------------------------------------------------------------- top x every post (API collection)
#
# `posts` is the API collection (every post of the period) with an `in_top` column saying
# which of them are in the bot's top. Shares are in percent: "todos_pct" of every post,
# "top_pct" of the top posts; "peso" = top_pct / todos_pct (1 = as common in the top as overall).


def mark_top(posts: pd.DataFrame, top: pd.DataFrame) -> pd.DataFrame:
    """The API posts with `in_top`: True for the ones in the bot's top (matched by article id)."""
    return posts.assign(in_top=posts["id"].isin(top["id"]))


def high_volume_authors(posts: pd.DataFrame, min_posts: int = 10) -> pd.DataFrame:
    """Authors with min_posts+ posts in the period, the most prolific first."""
    authors = (
        posts.groupby("author_username")
        .agg(
            author_name=("author_name", "first"),
            posts=("id", "count"),
            reacoes_total=("number_reactions", "sum"),
            no_top=("in_top", "sum"),
        )
        .reset_index()
    )
    authors = authors[authors["posts"] >= min_posts].sort_values(["posts", "reacoes_total"], ascending=False)
    authors["url"] = "https://dev.to/" + authors["author_username"]
    return authors.reset_index(drop=True)


def reactions_overview(posts: pd.DataFrame) -> dict:
    """How rare reactions are, and how many reactions it took to be in the top."""
    top_min = int(posts.loc[posts["in_top"], "number_reactions"].min()) if posts["in_top"].any() else None
    return {
        "posts": len(posts),
        "zero_reactions_pct": (posts["number_reactions"] == 0).mean() * 100,
        "top_min_reactions": top_min,
        "above_top_min": int((posts["number_reactions"] >= top_min).sum()) if top_min is not None else 0,
    }


def _share_comparison(posts: pd.DataFrame, category: pd.Series, name: str) -> pd.DataFrame:
    """Share of every post and of the top in each category. `category` is aligned with posts
    and may repeat a post (one row per tag)."""
    rows = pd.DataFrame({name: category, "id": posts.loc[category.index, "id"], "in_top": posts.loc[category.index, "in_top"]})
    table = rows.groupby(name).agg(posts=("id", "count"), no_top=("in_top", "sum")).reset_index()
    table["todos_pct"] = table["posts"] / len(posts) * 100
    table["top_pct"] = table["no_top"] / max(int(posts["in_top"].sum()), 1) * 100
    table["peso"] = table["top_pct"] / table["todos_pct"]
    return table[[name, "todos_pct", "top_pct", "peso", "posts", "no_top"]]


def organization_comparison(posts: pd.DataFrame) -> pd.DataFrame:
    """Organization x independent: share of every post, share of the top and the chance
    (in %) that a post of the group made it to the top."""
    table = _share_comparison(posts, posts["group"], "group")
    table["chance"] = table["no_top"] / table["posts"] * 100
    return table.set_index("group").reindex([GROUP_ORG, GROUP_INDEPENDENT]).dropna(how="all").reset_index()


def tag_comparison(posts: pd.DataFrame, min_posts: int = 150) -> pd.DataFrame:
    """Tags with min_posts+ posts in the period, the most over-represented in the top first.

    Rarer tags are left out: with a handful of posts, one or two in the top already make
    the weight jump (7 posts, 6 in the top -> 263x) without meaning much.
    """
    tags = posts["tags"].explode().dropna()
    table = _share_comparison(posts, tags, "tag")
    table = table[table["posts"] >= min_posts]
    return table.sort_values(["peso", "top_pct"], ascending=False).reset_index(drop=True)


def reading_time_comparison(posts: pd.DataFrame) -> pd.DataFrame:
    """Share of every post and of the top per reading time range."""
    table = _share_comparison(posts, posts["minutes_to_read"].map(_reading_range), "faixa")
    return table.set_index("faixa").reindex(list(READING_TIME_RANGES)).dropna(how="all").reset_index()


# ---------------------------------------------------------------- choices shared by both front-ends
#
# Which articles become highlight cards, which chart points get a label, which tag rows go in
# the comparison chart: decided here once, used by the Streamlit sections and by export_web.py.


def overview_kpis(df: pd.DataFrame) -> list[dict]:
    """The general numbers at the top: label and value, already formatted."""
    return [
        {"label": "Artigos", "value": str(len(df))},
        {"label": "Publicados por organizações", "value": f"{(df['group'] == GROUP_ORG).mean():.0%}"},
        {"label": "Mediana de reações", "value": f"{df['number_reactions'].median():.0f}"},
        {"label": "Mediana de comentários", "value": f"{df['number_comments'].median():.0f}"},
        {"label": "Mediana de leitura", "value": f"{df['minutes_to_read'].median():.0f} min"},
    ]


def highlights(df: pd.DataFrame) -> list[dict]:
    """The highlight cards: {"label", "article" (row of df), "metric"}."""
    most_reacted = df.loc[df["number_reactions"].idxmax()]
    most_commented = df.loc[df["number_comments"].idxmax()]
    # Conversation needs a minimum audience, otherwise 3 reactions + 6 comments would win.
    conversation_pool = df[df["number_reactions"] >= df["number_reactions"].median()]
    most_conversation = conversation_pool.loc[conversation_pool["comments_per_reaction"].idxmax()]
    longest_read = df.loc[df["minutes_to_read"].idxmax()]
    return [
        {"label": "Mais reagido", "article": most_reacted, "metric": f"{most_reacted['number_reactions']} reações"},
        {"label": "Mais comentado", "article": most_commented,
         "metric": f"{most_commented['number_comments']} comentários"},
        {"label": "Mais conversa por reação", "article": most_conversation,
         "metric": f"{most_conversation['number_comments']} comentários para "
                   f"{most_conversation['number_reactions']} reações"},
        {"label": "Leitura mais longa", "article": longest_read,
         "metric": f"{longest_read['minutes_to_read']} min de leitura"},
    ]


def author_line(article) -> str:
    """'Jess Lee · The DEV Team', or just the author's name for independent posts."""
    if article["organization_name"]:
        return f"{article['author_name']} · {article['organization_name']}"
    return article["author_name"]


def org_chart_rows(orgs: pd.DataFrame, label_min_articles: int = 3) -> pd.DataFrame:
    """Organizations chart: every organization; labels on the ones with label_min_articles+ articles."""
    return orgs.assign(label=orgs["artigos"] >= label_min_articles)


def author_chart_rows(authors: pd.DataFrame, min_articles: int = 2) -> pd.DataFrame:
    """Users chart: authors with min_articles+ articles (with 1 they would all pile up at x=1).

    Labels on the 3 with most articles and the 3 with most total reactions.
    """
    rows = authors[authors["artigos"] >= min_articles].copy()
    labeled = rows.nlargest(3, ["artigos", "reacoes_total"]).index.union(rows.nlargest(3, "reacoes_total").index)
    rows["label"] = rows.index.isin(labeled)
    return rows


def tag_chart_rows(tags: pd.DataFrame, min_articles: int = 2) -> pd.DataFrame:
    """Tags chart: tags in min_articles+ articles (1 is noise).

    Labels on the 3 most frequent and the 3 that engage the most (among tags with 5+ articles):
    labeling every point would overlap.
    """
    rows = tags[tags["artigos"] >= min_articles].copy()
    most_frequent = rows.nlargest(3, "artigos").index
    most_engaging = rows[rows["artigos"] >= 5].nlargest(3, "reacoes_mediana").index
    rows["label"] = rows.index.isin(most_frequent.union(most_engaging))
    return rows


def with_publisher(articles: pd.DataFrame) -> pd.DataFrame:
    """organization_name -> publicado_por, saying "Independente" when there is no organization."""
    articles = articles.rename(columns={"organization_name": "publicado_por"})
    articles["publicado_por"] = articles["publicado_por"].replace("", GROUP_INDEPENDENT)
    return articles


def comparison_chart_rows(table: pd.DataFrame, head: int = 12, tail: int = 8) -> pd.DataFrame:
    """The head most and tail least over-represented rows of a comparison already sorted by weight."""
    return table if len(table) <= head + tail else pd.concat([table.head(head), table.tail(tail)])


# The articles list: columns shown, sort options and the "Publicado por" filter.
ARTICLE_COLUMNS = [
    "rank", "title", "url", "author_name", "author_username", "organization_name",
    "number_reactions", "number_comments", "comments_per_reaction", "minutes_to_read", "tags_text",
]
ARTICLE_SORT_OPTIONS = {
    "Reações": "number_reactions",
    "Comentários": "number_comments",
    "Comentários por reação": "comments_per_reaction",
    "Tempo de leitura": "minutes_to_read",
}


def publisher_options(df: pd.DataFrame) -> list[str]:
    """'Todos', 'Independente' and the organizations in alphabetical order."""
    return ["Todos", GROUP_INDEPENDENT] + sorted(df.loc[df["organization_name"] != "", "organization_name"].unique())
