"""On-screen name of every column the dashboard shows, in tables and chart tooltips.

One place to rename a column everywhere. Kept free of Streamlit so charts.py can use it too.
"""

LABELS = {
    # article fields
    "rank": "#",
    "title": "Título",
    "url": "Link",
    "author_name": "Usuário",
    "author_username": "Perfil",
    "organization_name": "Organização",
    "number_reactions": "Reações",
    "number_comments": "Comentários",
    "comments_per_reaction": "Coment. por reação",
    "minutes_to_read": "Leitura",
    "tags_text": "Tags",
    # aggregations
    "group": "Grupo",
    "tag": "Tag",
    "faixa": "Leitura",
    "palavra": "Palavra",
    "publicado_por": "Publicado por",
    "organizacoes": "Publicou por",
    "artigos": "Artigos",
    "autores": "Autores",
    "ocorrencias": "Ocorrências",
    "reacoes_total": "Total de reações",
    "reacoes_mediana": "Mediana de reações",
    "comentarios_total": "Total de comentários",
    "comentarios_mediana": "Mediana de comentários",
    "leitura_mediana": "Mediana de leitura",
    # top x every post (API collection)
    "posts": "Posts no período",
    "no_top": "No top",
    "todos_pct": "% de todos os posts",
    "top_pct": "% do top",
    "peso": "Peso no top",
    "chance": "Chance de entrar no top",
}

# How each column is shown, for both front-ends (Streamlit and the static site).
# kind: link | text | int | decimal1 | decimal2 | percent1 | percent2 | times | minutes
# (None = default: the front-end's own number/text display). width: small | large.
_FORMATS = {
    "url": {"kind": "link", "width": "small"},
    "title": {"kind": "text", "width": "large"},
    "rank": {"kind": "int", "width": "small"},
    "comments_per_reaction": {"kind": "decimal2"},
    "minutes_to_read": {"kind": "minutes"},
    "leitura_mediana": {"kind": "minutes"},
    "todos_pct": {"kind": "percent1"},
    "top_pct": {"kind": "percent1"},
    "chance": {"kind": "percent2"},
    "peso": {"kind": "times"},
}


def column_format(column: str) -> dict:
    """{"label", "kind", "width", "help"} for a column; medians default to whole numbers."""
    fmt = dict(_FORMATS.get(column) or ({"kind": "int"} if column.endswith("_mediana") else {}))
    return {"label": LABELS.get(column, column), "kind": fmt.get("kind"), "width": fmt.get("width"),
            "help": HELP.get(column)}


HELP = {
    "rank": "Posição na página do dev.to",
    "comments_per_reaction": "Acima de 1, o artigo teve mais comentários do que reações",
    "peso": "Quantas vezes é mais comum no top do que em todos os posts. 1× é igual ao geral; abaixo de 1×, aparece menos no top.",
    "chance": "Dos posts publicados no período, quantos por cento entraram no top",
}
