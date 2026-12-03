"""Walks every extraction of data/index.json and writes the site's JSON files.

Layout of the output folder (visualization/web/data/):
    index.json                         site texts, tabs, extractions available
    <date>/meta.json                   header caption of each variant
    <date>/<variant>/<page>.json       variant: community (no DEV team, default) | all

No timestamps of the build go in the files: building twice gives the same bytes, so git only
shows a change when the data changed.
"""
import os
import shutil
from datetime import datetime

import data
import texts

from . import pages
from .serialize import replace_folder, write_json

SCHEMA = 1

# variant folder -> include the DEV team's posts?
VARIANTS = {"community": False, "all": True}

PAGES = {
    "overview": pages.overview,
    "articles": pages.articles,
    "tags": pages.tags,
    "users": pages.users,
    "organizations": pages.organizations,
    "reading-time": pages.reading_time,
}

TOP_VS_ALL_FILES = {False: "top-vs-all.json", True: "top-vs-all.no-high-volume.json"}

# The tabs, in the order of the Streamlit panel (texts.TABS)
TABS = [
    {"id": "tags", "label": texts.TABS[0], "file": "tags.json"},
    {"id": "usuarios", "label": texts.TABS[1], "file": "users.json"},
    {"id": "organizacoes", "label": texts.TABS[2], "file": "organizations.json"},
    {"id": "leitura", "label": texts.TABS[3], "file": "reading-time.json"},
    {"id": "top-x-todos", "label": texts.TABS[4], "file": TOP_VS_ALL_FILES[False],
     "toggle": {"label": texts.HIGH_VOLUME_TOGGLE, "help": texts.HIGH_VOLUME_HELP, "file": TOP_VS_ALL_FILES[True]}},
]


def _date_label(date: str) -> str:
    return datetime.fromisoformat(date).strftime("%d/%m/%Y")


def _build_extraction(entry: dict, folder: str) -> None:
    meta, all_articles = data.load_extraction(entry["json"])
    collection = data.load_api_collection(entry["date"])
    captions = {}
    for variant, include_dev_team in VARIANTS.items():
        df = all_articles if include_dev_team else data.without_dev_team(all_articles)
        posts = collection
        if collection is not None and not include_dev_team:
            posts = (collection[0], data.without_dev_team(collection[1]))
        captions[variant] = texts.header_caption(meta, len(all_articles) - len(df))

        for name, build_page in PAGES.items():
            write_json(os.path.join(folder, variant, f"{name}.json"), {"schema": SCHEMA, **build_page(df)})
        for ignore_high_volume, file_name in TOP_VS_ALL_FILES.items():
            page = pages.top_vs_all(df, posts, ignore_high_volume)
            write_json(os.path.join(folder, variant, file_name), {"schema": SCHEMA, **page})

    write_json(os.path.join(folder, "meta.json"),
               {"schema": SCHEMA, "date": entry["date"], "label": _date_label(entry["date"]), "caption": captions})


def build(out_dir: str) -> list[str]:
    """Builds the whole data folder in out_dir (atomically). Returns the dates built."""
    index = data.load_index()
    if index is None:
        raise FileNotFoundError(f"Nenhuma extração encontrada em {data.INDEX_PATH}; rode o bot primeiro.")

    tmp = out_dir + ".tmp"
    if os.path.exists(tmp):
        shutil.rmtree(tmp)
    dates = [entry["date"] for entry in index["extractions"]]
    for entry in index["extractions"]:
        _build_extraction(entry, os.path.join(tmp, entry["date"]))

    write_json(os.path.join(tmp, "index.json"), {
        "schema": SCHEMA,
        "title": texts.SITE_TITLE,
        "devTeam": {"label": texts.DEV_TEAM_TOGGLE, "help": texts.DEV_TEAM_HELP,
                    "variants": {"off": "community", "on": "all"}},
        "articles": {"title": texts.ARTICLES_EXPANDER},
        "tabs": TABS,
        "extractions": [{"date": date, "label": _date_label(date)} for date in dates],
        "latest": index.get("latest") or dates[0],
    })
    replace_folder(tmp, out_dir)
    return dates
