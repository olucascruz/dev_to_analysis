"""Collects every post published on dev.to in the last days through the public API.

This is the comparison base for the bot's "top da semana": the bot gets the 150 most
reacted posts of the week (scraping dev.to/top/week); this script gets all the posts
of the week. The two sources are stored apart and are only compared in the analysis.

Run from the repository root:
    uv run python api_dev_to\\collect.py            # last 7 days
    uv run python api_dev_to\\collect.py --days 3

Output: api_dev_to/data/<date>/articles.csv.gz and meta.json (see docs/api.md).
"""
import argparse
import csv
import gzip
import json
import os
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone

API_URL = "https://dev.to/api/articles/latest?per_page={per_page}&page={page}"
PER_PAGE = 1000  # largest page the API accepts
PAUSE_SECONDS = 1.0  # between pages, to be polite with the API
MAX_RETRIES = 3
# Without an API key the API stops paging after ~30,000 posts (about 5 days) and answers 401.
# The collection ends there and keeps what it got; meta.json says how far it went.
PAGE_LIMIT_STATUS = (401, 403)


class PageLimitReached(Exception):
    """The API refused to go further back without a key."""
USER_AGENT = "dev-to-analysis-collector"

DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")

# Same names as the bot's fields where they mean the same thing, plus what only the API has.
CSV_FIELDS = [
    "id", "title", "url", "published_at", "language",
    "number_reactions", "number_comments", "minutes_to_read", "tags",
    "author_username", "author_name", "organization_slug", "organization_name",
]


def fetch_page(page: int) -> list[dict]:
    """One page of /articles/latest (newest first), retrying on rate limit and server errors."""
    url = API_URL.format(per_page=PER_PAGE, page=page)
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            with urllib.request.urlopen(request, timeout=60) as response:
                return json.load(response)
        except urllib.error.HTTPError as ex:
            if ex.code in PAGE_LIMIT_STATUS:
                raise PageLimitReached(f"HTTP {ex.code} na página {page}") from ex
            if ex.code != 429 and ex.code < 500:
                raise
            wait = int(ex.headers.get("Retry-After") or 0) or 5 * attempt
            print(f"  página {page}: HTTP {ex.code}, nova tentativa em {wait}s")
        except (urllib.error.URLError, TimeoutError) as ex:
            wait = 5 * attempt
            print(f"  página {page}: {ex}, nova tentativa em {wait}s")
        time.sleep(wait)
    raise RuntimeError(f"página {page} falhou {MAX_RETRIES} vezes")


def normalize(post: dict) -> dict:
    """Keeps only the fields the analysis uses, with the bot's names."""
    org = post.get("organization") or {}
    user = post.get("user") or {}
    return {
        "id": post["id"],
        "title": post["title"],
        "url": post["url"],
        "published_at": post["published_at"],
        "language": post.get("language") or "",
        "number_reactions": post.get("public_reactions_count", 0),
        "number_comments": post.get("comments_count", 0),
        "minutes_to_read": post.get("reading_time_minutes", 0),
        "tags": " ".join(post.get("tag_list") or []),
        "author_username": user.get("username", ""),
        "author_name": user.get("name", ""),
        "organization_slug": org.get("slug", ""),
        "organization_name": org.get("name", ""),
    }


def collect(days: int) -> tuple[list[dict], dict]:
    """Pages back from the newest post until the posts are older than `days` (or the API stops)."""
    collected_at = datetime.now(timezone.utc)
    since = collected_at - timedelta(days=days)
    posts, seen, page = [], set(), 1
    complete, stopped_by = True, ""
    while True:
        try:
            batch = fetch_page(page)
        except PageLimitReached as ex:
            complete, stopped_by = False, str(ex)
            print(f"A API parou de paginar ({ex}); gravando o que foi coletado.")
            break
        if not batch:
            break
        for post in batch:
            published = datetime.fromisoformat(post["published_at"].replace("Z", "+00:00"))
            # New posts arriving during the run shift the pages: the same post can show up twice.
            if published >= since and post["id"] not in seen:
                seen.add(post["id"])
                posts.append(normalize(post))
        oldest = batch[-1]["published_at"]
        print(f"página {page}: {len(batch)} posts, mais antigo {oldest} · total {len(posts)}")
        if datetime.fromisoformat(oldest.replace("Z", "+00:00")) < since:
            break
        page += 1
        time.sleep(PAUSE_SECONDS)

    local = collected_at.astimezone()
    meta = {
        "collected_at": local.isoformat(timespec="seconds"),
        "source": "https://dev.to/api/articles/latest",
        "requested_since": since.astimezone().isoformat(timespec="seconds"),
        # The real start of the data: older than requested only if the API stopped first.
        "covered_since": min(p["published_at"] for p in posts) if posts else None,
        "complete": complete,
        "stopped_by": stopped_by,
        "requests": page,
        "count": len(posts),
    }
    return posts, meta


def save(posts: list[dict], meta: dict) -> str:
    """api_dev_to/data/<date>/articles.csv.gz + meta.json. Never touches the bot's data/ folder."""
    folder = os.path.join(DATA_DIR, meta["collected_at"][:10])
    os.makedirs(folder, exist_ok=True)
    # Compressed: 8.5 MB of CSV for 5 days becomes 3.3 MB. pandas reads it directly.
    with gzip.open(os.path.join(folder, "articles.csv.gz"), "wt", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=CSV_FIELDS)
        writer.writeheader()
        writer.writerows(posts)
    with open(os.path.join(folder, "meta.json"), "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=2)
    return folder


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--days", type=int, default=7, help="dias para trás a partir de agora (padrão: 7)")
    args = parser.parse_args()

    posts, meta = collect(args.days)
    if not posts:
        print("Nenhum post coletado; nada foi gravado.")
        return 1
    folder = save(posts, meta)
    print(f"{meta['count']} posts publicados desde {meta['covered_since']} gravados em {folder} "
          f"({meta['requests']} requests{'' if meta['complete'] else ', período incompleto'})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
