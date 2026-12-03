"""Reading of the extractions saved by the bot in data/ (index.json + <date>/data.json)."""
import json
import os

import pandas as pd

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
