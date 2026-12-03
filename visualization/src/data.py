"""Reading of the data the dashboard shows.

- The bot's extractions (the week's top): data/index.json + data/<date>/data.json.
- The API collections (every post of the period): api_dev_to/data/<date>/articles.csv.gz + meta.json.

The two sources are read apart and never written together; the "Top × todos os posts"
tab compares them in memory, by article id.
"""
import json
import os

import pandas as pd

_ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
DATA_DIR = os.path.join(_ROOT, "data")
INDEX_PATH = os.path.join(DATA_DIR, "index.json")
API_DATA_DIR = os.path.join(_ROOT, "api_dev_to", "data")
API_TEXT_COLUMNS = ["title", "url", "language", "tags", "author_username", "author_name",
                    "organization_slug", "organization_name"]

# Organization of dev.to's own staff: announcements, weekly threads, "Top 7 Featured" etc.
DEV_TEAM_SLUG = "devteam"

GROUP_ORG = "Organização"
GROUP_INDEPENDENT = "Independente"


def without_dev_team(df: pd.DataFrame) -> pd.DataFrame:
    """The articles/posts that are not from the DEV team's organization (the default view)."""
    return df[df["organization_slug"] != DEV_TEAM_SLUG]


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


def load_api_collection(date: str):
    """Every post collected by api_dev_to/collect.py on `date` (YYYY-MM-DD).

    Returns (meta, DataFrame), or None when there is no collection for that date.
    """
    folder = os.path.join(API_DATA_DIR, date)
    try:
        with open(os.path.join(folder, "meta.json"), encoding="utf-8") as file:
            meta = json.load(file)
        df = pd.read_csv(
            os.path.join(folder, "articles.csv.gz"),  # gzip, inferred from the extension
            keep_default_na=False,  # empty organization/language stay "" instead of NaN
            dtype={column: str for column in API_TEXT_COLUMNS},
        )
    except (OSError, ValueError):
        return None
    df["published_at"] = pd.to_datetime(df["published_at"], utc=True)
    df["tags"] = df["tags"].str.split()  # same list format as the bot's data
    df["group"] = df["organization_slug"].map(lambda slug: GROUP_ORG if slug else GROUP_INDEPENDENT)
    return meta, df
