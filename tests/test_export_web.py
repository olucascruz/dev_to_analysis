"""The static site's data: export_web builds every file, for every variant, from the test extraction."""
import json
import math
from pathlib import Path

import pytest

from conftest import API_POSTS, ARTICLES, write_api_collection, write_extraction

DATE = "2026-12-02"
PAGE_FILES = ["overview", "articles", "tags", "users", "organizations", "reading-time",
              "top-vs-all", "top-vs-all.no-high-volume"]


@pytest.fixture
def site(tmp_path, monkeypatch):
    """Builds the site data from ARTICLES + API_POSTS into tmp_path/web/data."""
    import data
    from web_export import build

    write_extraction(tmp_path / "data", ARTICLES)
    write_api_collection(tmp_path / "api", API_POSTS)
    monkeypatch.setattr(data, "DATA_DIR", str(tmp_path / "data"))
    monkeypatch.setattr(data, "INDEX_PATH", str(tmp_path / "data" / "index.json"))
    monkeypatch.setattr(data, "API_DATA_DIR", str(tmp_path / "api"))
    out = tmp_path / "web" / "data"
    assert build.build(str(out)) == [DATE]
    return out


def read(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def blocks_of(blocks, block_type):
    """Every block of a type, also inside rows and stacks."""
    found = []
    for block in blocks:
        if block["type"] == block_type:
            found.append(block)
        found += blocks_of(block.get("items", []) if block["type"] in ("row", "stack") else [], block_type)
    return found


def test_every_file_of_every_variant(site):
    index = read(site / "index.json")
    assert index["latest"] == DATE
    assert [e["date"] for e in index["extractions"]] == [DATE]
    assert [t["id"] for t in index["tabs"]] == ["tags", "usuarios", "organizacoes", "leitura", "top-x-todos"]
    for variant in index["devTeam"]["variants"].values():
        for name in PAGE_FILES:
            page = read(site / DATE / variant / f"{name}.json")
            assert page["schema"] == 1
    for tab in index["tabs"]:
        assert (site / DATE / "community" / tab["file"]).exists()
    assert not (site.parent / "data.tmp").exists()


def test_json_is_strict(site):
    """No NaN/Infinity: the browser's JSON.parse rejects them."""
    def check(value):
        if isinstance(value, float):
            assert math.isfinite(value)
        elif isinstance(value, dict):
            for item in value.values():
                check(item)
        elif isinstance(value, list):
            for item in value:
                check(item)

    for path in site.rglob("*.json"):
        text = path.read_text(encoding="utf-8")
        assert "NaN" not in text and "Infinity" not in text, path
        check(json.loads(text))


def test_dev_team_variants(site):
    """community drops the DEV team's post (article 5); all keeps it."""
    community = read(site / DATE / "community" / "articles.json")["table"]
    everything = read(site / DATE / "all" / "articles.json")["table"]
    assert len(community["rows"]) == 5
    assert len(everything["rows"]) == 6
    kpis = blocks_of(read(site / DATE / "community" / "overview.json")["blocks"], "kpis")[0]
    assert kpis["items"][0]["value"] == "5"
    meta = read(site / DATE / "meta.json")
    assert meta["label"] == "02/12/2026"
    assert meta["caption"]["community"] != meta["caption"]["all"]


def test_numbers_match_metrics(site, articles_df):
    import data
    import metrics

    df = data.without_dev_team(articles_df)
    page = read(site / DATE / "community" / "tags.json")
    table = blocks_of(page["blocks"], "table")[0]
    keys = [c["key"] for c in table["columns"]]
    expected = metrics.tag_summary(df)
    first = dict(zip(keys, table["rows"][0]))
    assert first["tag"] == expected.iloc[0]["tag"]
    assert first["artigos"] == expected.iloc[0]["artigos"]


def test_top_vs_all(site):
    page = read(site / DATE / "community" / "top-vs-all.json")
    assert page["available"] is True
    assert blocks_of(page["blocks"], "variant-toggle")
    charts = blocks_of(page["blocks"], "chart")
    assert {c["chart"] for c in charts} == {"dumbbell"}
    # without authors with 10+ posts the "spammer" (12 posts) leaves the base
    base = blocks_of(page["blocks"], "kpis")[0]["items"][0]["value"]
    filtered = blocks_of(read(site / DATE / "community" / "top-vs-all.no-high-volume.json")["blocks"], "kpis")[0]
    assert int(filtered["items"][0]["value"]) == int(base) - 12


def test_without_api_collection(tmp_path, monkeypatch):
    import data
    from web_export import build

    write_extraction(tmp_path / "data", ARTICLES)
    monkeypatch.setattr(data, "DATA_DIR", str(tmp_path / "data"))
    monkeypatch.setattr(data, "INDEX_PATH", str(tmp_path / "data" / "index.json"))
    monkeypatch.setattr(data, "API_DATA_DIR", str(tmp_path / "api"))
    out = tmp_path / "out"
    build.build(str(out))
    assert read(out / DATE / "community" / "top-vs-all.json")["available"] is False


def test_build_is_deterministic(site, tmp_path):
    from web_export import build

    again = tmp_path / "again"
    build.build(str(again))
    for path in site.rglob("*.json"):
        assert path.read_bytes() == (again / path.relative_to(site)).read_bytes(), path


def test_sync_folder_when_rename_is_blocked(tmp_path, monkeypatch):
    """Windows fallback: files are copied over and the stale ones removed."""
    import os

    from web_export import serialize

    new, target = tmp_path / "new", tmp_path / "target"
    (new / "a").mkdir(parents=True)
    (new / "a" / "x.json").write_text("new")
    (target / "a").mkdir(parents=True)
    (target / "a" / "x.json").write_text("old")
    (target / "gone").mkdir()
    (target / "gone" / "y.json").write_text("stale")

    def blocked(*_):
        raise PermissionError("in use")

    monkeypatch.setattr(os, "replace", blocked)
    serialize.replace_folder(str(new), str(target))
    assert (target / "a" / "x.json").read_text() == "new"
    assert not (target / "gone").exists()
    assert not new.exists()
