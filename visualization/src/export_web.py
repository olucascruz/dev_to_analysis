"""Generates the JSON files of the static site (visualization/web/data/) from data/ and api_dev_to/data/.

Run from the repository root after collecting new data:
    uv run python visualization\\src\\export_web.py
Then commit visualization/web/data; GitHub Pages publishes visualization/web (see docs/site.md).
"""
import argparse
import os
import sys

from web_export.build import build

WEB_DATA_DIR = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "web", "data"))


def main() -> int:
    parser = argparse.ArgumentParser(description="Gera os JSONs do site estático.")
    parser.add_argument("--out", default=WEB_DATA_DIR, help=f"pasta de saída (padrão: {WEB_DATA_DIR})")
    args = parser.parse_args()

    dates = build(args.out)
    files = [os.path.join(root, name) for root, _, names in os.walk(args.out) for name in names]
    size_kb = sum(os.path.getsize(path) for path in files) / 1024
    print(f"{len(files)} arquivos ({size_kb:,.0f} KB) para {len(dates)} extração(ões) em {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
