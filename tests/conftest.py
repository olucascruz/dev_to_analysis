"""Shared test data: a small, hand-made extraction in the same format the bot saves.

The numbers are chosen so every expected value in the tests can be checked by hand.
"""
import csv
import gzip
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


# API collection for the same date: the 6 ARTICLES (all in the top) + 14 posts outside it.
# 6 of 20 from organizations; "spammer" has 12 posts with 0 reactions.
API_POSTS = [
    {**a, "tags": " ".join(a["tags"]), "published_at": f"2026-12-0{1 + a['id'] % 2}T10:00:00Z", "language": "en"}
    for a in ARTICLES
] + [
    article(100 + i, f"News {i}", "spammer", 0, 0, 1, ["news"]) | {"tags": "news", "published_at": "2026-12-01T12:00:00Z", "language": "pt"}
    for i in range(12)
] + [
    article(200 + i, f"Acme post {i}", "erin", 1, 0, 3, ["ai"], "acme", "Acme") | {"tags": "ai", "published_at": "2026-12-02T08:00:00Z", "language": "en"}
    for i in range(2)
]
API_FIELDS = ["id", "title", "url", "published_at", "language", "number_reactions", "number_comments", "minutes_to_read",
              "tags", "author_username", "author_name", "organization_slug", "organization_name"]


def write_api_collection(api_data_dir: Path, posts: list, date: str = "2026-12-02") -> None:
    """Writes api_dev_to/data/<date>/articles.csv.gz + meta.json like api_dev_to/collect.py does."""
    folder = api_data_dir / date
    folder.mkdir(parents=True)
    with gzip.open(folder / "articles.csv.gz", "wt", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=API_FIELDS, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(posts)
    meta = {"collected_at": f"{date}T23:00:00-04:00", "source": "https://dev.to/api/articles/latest",
            "requested_since": "2026-11-25T23:00:00-04:00", "covered_since": "2026-12-01T10:00:00Z",
            "complete": False, "stopped_by": "HTTP 401 na página 32", "requests": 32, "count": len(posts)}
    (folder / "meta.json").write_text(json.dumps(meta), encoding="utf-8")


@pytest.fixture
def articles_df(tmp_path, monkeypatch):
    """ARTICLES loaded through the dashboard's own loader."""
    import data

    write_extraction(tmp_path, ARTICLES)
    monkeypatch.setattr(data, "DATA_DIR", str(tmp_path))
    _, df = data.load_extraction("2026-12-02/data.json")
    return df


@pytest.fixture
def dashboard_copy(tmp_path):
    """A copy of visualization/src inside tmp_path/visualization/src, so the app's
    data folder resolves to tmp_path/data (empty until a test writes to it)."""
    src = tmp_path / "visualization" / "src"
    shutil.copytree(SRC_DIR, src, ignore=shutil.ignore_patterns("__pycache__"))
    return src


@pytest.fixture
def api_posts(tmp_path, monkeypatch, articles_df):
    """API_POSTS loaded through the dashboard's loader, with in_top marked against ARTICLES."""
    import data
    import metrics

    write_api_collection(tmp_path / "api", API_POSTS)
    monkeypatch.setattr(data, "API_DATA_DIR", str(tmp_path / "api"))
    _, posts = data.load_api_collection("2026-12-02")
    return metrics.mark_top(posts, articles_df)
