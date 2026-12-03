"""Shared test data: a small, hand-made extraction in the same format the bot saves.

The numbers are chosen so every expected value in the tests can be checked by hand.
"""
import json
import shutil
from pathlib import Path

import pytest

SRC_DIR = Path(__file__).resolve().parent.parent / "visualization" / "src"


def article(id, title, author, reactions, comments, minutes, tags, org_slug="", org_name="", url=True):
    item = {
        "id": id,
        "title": title,
        "number_reactions": reactions,
        "number_comments": comments,
        "tags": tags,
        "minutes_to_read": minutes,
        "author_username": author,
        "author_name": author.capitalize(),
        "organization_slug": org_slug,
        "organization_name": org_name,
    }
    if url:
        item["url"] = f"https://dev.to/{org_slug or author}/article-{id}"
    return item


ARTICLES = [
    article(1, "Why AI? 8 tips for AI agents", "alice", 100, 10, 2, ["ai", "python"], "acme", "Acme"),
    article(2, "My AI agent", "alice", 50, 60, 5, ["ai"]),
    article(3, "Building with Python", "bob", 30, 3, 12, ["python"], "acme", "Acme"),
    article(4, "Web stuff", "carol", 20, 2, 8, ["webdev"], "beta", "Beta"),
    article(5, "We're hiring", "dave", 200, 40, 1, ["meta"], "devteam", "The DEV Team"),
    article(6, "The C++ and the ai", "bob", 0, 5, 4, ["ai"]),
]


def write_extraction(data_dir: Path, articles: list, date: str = "2026-12-02") -> None:
    """Writes data/index.json and data/<date>/data.json like bot_dev_to/storage.py does."""
    folder = data_dir / date
    folder.mkdir(parents=True)
    extracted_at = f"{date}T21:00:00-04:00"
    doc = {"extracted_at": extracted_at, "source": "https://dev.to/top/week", "count": len(articles), "articles": articles}
    (folder / "data.json").write_text(json.dumps(doc), encoding="utf-8")
    index = {
        "latest": date,
        "extractions": [{
            "date": date, "extracted_at": extracted_at, "count": len(articles),
            "json": f"{date}/data.json", "csv": f"{date}/data.csv",
        }],
    }
    (data_dir / "index.json").write_text(json.dumps(index), encoding="utf-8")


@pytest.fixture
def articles_df(tmp_path, monkeypatch):
    """ARTICLES loaded through the dashboard's own loader."""
    import utils

    write_extraction(tmp_path, ARTICLES)
    monkeypatch.setattr(utils, "DATA_DIR", str(tmp_path))
    _, df = utils.load_extraction("2026-12-02/data.json")
    return df


@pytest.fixture
def dashboard_copy(tmp_path):
    """A copy of visualization/src inside tmp_path/visualization/src, so the app's
    data folder resolves to tmp_path/data (empty until a test writes to it)."""
    src = tmp_path / "visualization" / "src"
    shutil.copytree(SRC_DIR, src, ignore=shutil.ignore_patterns("__pycache__"))
    return src
