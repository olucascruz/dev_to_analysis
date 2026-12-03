"""Salvamento das extrações em data/<data>/ e atualização de data/index.json.

Estrutura:

    data/
    ├─ index.json            lista das extrações (o GitHub Pages não lista pastas)
    └─ 2026-12-02/
       ├─ data.json          extração completa, com tipos (números, listas)
       └─ data.csv           mesma extração em formato plano

Uma nova extração no mesmo dia substitui a anterior daquele dia.
"""
import csv
import json
from datetime import datetime
from pathlib import Path

CSV_FIELDS = [
    "id",
    "title",
    "url",
    "number_reactions",
    "number_comments",
    "tags",
    "minutes_to_read",
    "author_username",
    "author_name",
    "organization_slug",
    "organization_name",
]


def save_extraction(data_dir: Path, articles: list, source_url: str, extracted_at: datetime) -> Path:
    """Saves one extraction and updates the index. Returns the extraction folder."""
    date = extracted_at.date().isoformat()
    folder = data_dir / date
    folder.mkdir(parents=True, exist_ok=True)

    with open(folder / "data.json", "w", encoding="utf-8") as file:
        json.dump(
            {
                "extracted_at": extracted_at.isoformat(timespec="seconds"),
                "source": source_url,
                "count": len(articles),
                "articles": articles,
            },
            file,
            ensure_ascii=False,
            indent=2,
        )

    rows_written = 0
    with open(folder / "data.csv", "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=CSV_FIELDS)
        writer.writeheader()
        for article in articles:
            try:
                writer.writerow({**article, "tags": ", ".join(article["tags"])})
                rows_written += 1
            except Exception as err:
                print(f"[aviso] artigo {article.get('id')} não gravado no CSV: {type(err).__name__}: {err}")

    update_index(data_dir, date, len(articles), extracted_at)
    print(f"{len(articles)} artigos salvos em {folder} ({rows_written} no CSV)")
    return folder


def update_index(data_dir: Path, date: str, count: int, extracted_at: datetime) -> None:
    """Adds (or replaces) the extraction of `date` in data/index.json, newest first."""
    index_path = data_dir / "index.json"
    index = {"extractions": []}
    if index_path.exists():
        index = json.loads(index_path.read_text(encoding="utf-8"))

    extractions = [e for e in index["extractions"] if e["date"] != date]
    extractions.append({
        "date": date,
        "extracted_at": extracted_at.isoformat(timespec="seconds"),
        "count": count,
        "json": f"{date}/data.json",
        "csv": f"{date}/data.csv",
    })
    extractions.sort(key=lambda e: e["date"], reverse=True)

    index_path.write_text(
        json.dumps({"latest": extractions[0]["date"], "extractions": extractions}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
