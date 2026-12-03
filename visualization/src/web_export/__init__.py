"""Builds the JSON files of the static site (visualization/web/data/).

Everything is computed here, with the same functions the Streamlit panel uses (metrics, texts,
labels). The site only fetches the files and draws them.

Modules:
- serialize.py   JSON writing (NaN -> null, numpy -> Python) and the atomic folder swap
- formatting.py  pt-BR display of values (tooltips), from labels.column_format
- blocks.py      the page building blocks (header, kpis, text, row, table, chart...)
- chart_data.py  the data of each chart type, ready to draw (points, labels, sizes)
- pages.py       one function per page/tab, returning its list of blocks
- build.py       walks the extractions and writes every file and variant
"""
