"""Every text the dashboard shows that is not a column name: section titles, subtitles and the
sentences with numbers. Shared by the Streamlit panel and the static site (export_web.py).

Sentences with highlighted numbers are lists of segments: (text, bold). Streamlit turns them
into markdown with `markdown()`; the site renders <strong> without parsing any HTML.
"""
from datetime import datetime

import pandas as pd

from data import GROUP_ORG

# Thresholds that also appear in the texts
HIGH_VOLUME_MIN_POSTS = 10
COMPARISON_TAG_MIN_POSTS = 150
COMPARISON_TAG_HEAD, COMPARISON_TAG_TAIL = 12, 8

SITE_TITLE = "Top da semana no dev.to"
DEV_TEAM_TOGGLE = "Incluir posts da equipe DEV"
DEV_TEAM_HELP = ("Anúncios, threads semanais e o Top 7 publicados pela The DEV Team. "
                 "Ficam ocultos por padrão para destacar os artigos da comunidade.")
ARTICLES_EXPANDER = "🔎 Explorar todos os artigos — buscar, filtrar e ordenar"
TABS = ["Tags e títulos", "Usuários", "Organizações", "Tempo de leitura", "Top × todos os posts"]

# (title, subtitle) of the sections whose texts have no numbers
HEADERS = {
    "highlights": ("Destaques", "Os artigos que se destacaram em cada critério"),
    "tags": ("Tags: popularidade × engajamento",
             "Quanto mais à direita, mais frequente o assunto; quanto mais alto, mais reações por artigo. "
             "O gráfico mostra as tags presentes em 2 ou mais artigos."),
    "title_words": ("Palavras mais frequentes nos títulos",
                    "As 10 palavras mais usadas nos títulos, sem contar números e palavras comuns do inglês, "
                    "como the, to e how."),
    "groups": ("Organização vs. independente",
               "Artigos publicados por organizações comparados aos publicados pelos próprios autores."),
    "reading_time": ("Tempo de leitura × engajamento",
                     "Mediana de reações e de comentários por faixa de tempo de leitura estimado pelo dev.to."),
    "top_vs_all": ("Top × todos os posts",
                   "O top comparado com tudo o que foi publicado no dev.to no mesmo período. "
                   "Mostra o que é comum no top porque se destaca, e não só porque é comum em todo lugar."),
    "comparison_orgs": ("Organizações", "Fatia dos posts publicados por organizações, no geral e no top."),
    "comparison_tags": ("Tags",
                        f"Só tags com {COMPARISON_TAG_MIN_POSTS} ou mais posts no período: nas mais raras, um ou "
                        f"dois posts no top já fazem o peso disparar. O gráfico mostra as {COMPARISON_TAG_HEAD} "
                        f"mais comuns no top em relação ao geral e as {COMPARISON_TAG_TAIL} menos; a tabela traz "
                        "todas."),
    "comparison_reading": ("Tempo de leitura",
                           "Fatia dos posts em cada faixa de tempo de leitura, no geral e no top."),
    "high_volume": (f"Autores com {HIGH_VOLUME_MIN_POSTS} ou mais posts no período",
                    "Contas que publicam em volume muito alto. Somam uma parte grande de todos os posts, "
                    "mas quase nenhuma reação."),
}

GROUP_STRIP_NOTE = "Cada ponto é um artigo; o traço escuro marca a mediana do grupo."
TOP_ORGS_TABLE = "Os 3 artigos mais reagidos das 5 organizações com mais artigos no top"
TOP_AUTHORS_TABLE = "Os 3 artigos mais reagidos dos 5 usuários com mais artigos no top"
HIGH_VOLUME_TOGGLE = f"Desconsiderar autores com {HIGH_VOLUME_MIN_POSTS} ou mais posts no período"
HIGH_VOLUME_HELP = ("Contas que publicam dezenas de posts por dia, quase sempre sem nenhuma reação. "
                    "Ligado, os posts delas saem da comparação.")
NO_API_COLLECTION = ("Ainda não há coleta da API para a data desta extração. "
                     "Rode `uv run python api_dev_to\\collect.py` no mesmo dia do bot.")


# ---------------------------------------------------------------- number formats (pt-BR)


def number(value: int) -> str:
    """30981 -> '30.981'."""
    return f"{int(value):,}".replace(",", ".")


def decimal(value: float, decimals: int = 1) -> str:
    """32.5 -> '32,5'."""
    return f"{value:.{decimals}f}".replace(".", ",")


def percent(value: float, decimals: int = 1) -> str:
    """2.83 -> '2,8%' (value already in percent)."""
    return f"{decimal(value, decimals)}%"


def times(value: float) -> str:
    """23.04 -> '23,0×'."""
    return f"{decimal(value, 1)}×"


def markdown(segments: list) -> str:
    """Segments -> Streamlit markdown."""
    return "".join(f"**{text}**" if bold else text for text, bold in segments)


# ---------------------------------------------------------------- texts with numbers


def header_caption(meta: dict, hidden_dev_team: int) -> str:
    """'147 artigos mais reagidos da semana · 3 posts da equipe DEV ocultos · coletados em ... · fonte: ...'."""
    extracted_at = datetime.fromisoformat(meta["extracted_at"])
    hidden = f" · {hidden_dev_team} posts da equipe DEV ocultos" if hidden_dev_team else ""
    return (f"{meta['count']} artigos mais reagidos da semana{hidden} · coletados em "
            f"{extracted_at.strftime('%d/%m/%Y às %H:%M')} · fonte: {meta['source']}")


def organizations_header(orgs: pd.DataFrame) -> tuple:
    return ("Organizações: volume × engajamento",
            f"{len(orgs)} organizações no top. Quanto mais à direita, mais artigos; quanto mais alto, "
            "mais reações por artigo. O tamanho do ponto indica o total de reações.")


def users_header(authors: pd.DataFrame, min_articles: int = 2) -> tuple:
    recurring = int((authors["artigos"] >= min_articles).sum())
    return ("Usuários: volume × engajamento",
            f"{len(authors)} usuários no top; o gráfico mostra os {recurring} com {min_articles} ou mais artigos. "
            "Quanto mais à direita, mais artigos; quanto mais alto, mais reações por artigo. "
            "O tamanho do ponto indica o total de reações.")


def top_vs_all_caption(meta: dict, posts: pd.DataFrame, top_count: int) -> str:
    """Period covered by the API collection and how many top articles are inside it."""
    local_tz = datetime.fromisoformat(meta["collected_at"]).tzinfo
    start = posts["published_at"].min().tz_convert(local_tz)
    end = posts["published_at"].max().tz_convert(local_tz)
    in_period = int(posts["in_top"].sum())
    days = round((end - start).total_seconds() / 86400)
    limited = "" if meta.get("complete", True) else (
        f" O período tem cerca de {days} dias, e não 7, porque sem chave a API só libera uns 30 mil posts."
    )
    return (f"Comparação com {number(len(posts))} posts publicados no dev.to entre {start:%d/%m %H:%M} e "
            f"{end:%d/%m %H:%M}, coletados pela API. {in_period} artigos do top saíram nesse período e entram "
            f"na comparação; os outros {top_count - in_period} são mais antigos e ficam de fora.{limited}")


def reactions_kpis(overview: dict) -> list[dict]:
    """The numbers at the top of the "Top × todos os posts" tab."""
    top_min = overview["top_min_reactions"]
    return [
        {"label": "Posts no período", "value": number(overview["posts"])},
        {"label": "Sem nenhuma reação", "value": percent(overview["zero_reactions_pct"])},
        {"label": "Reações para entrar no top", "value": f"{top_min}+" if top_min is not None else "–",
         "help": "Menos reações entre os artigos do top publicados no período"},
        {"label": "Posts com essa quantidade", "value": number(overview["above_top_min"]),
         "help": "Posts do período que chegaram ao mínimo de reações do top"},
    ]


def organization_sentence(table: pd.DataFrame) -> list | None:
    """'2,8% de todos os posts são de organizações, contra 51,5% do top...' (None without both groups)."""
    by_group = table.set_index("group")
    if GROUP_ORG not in by_group.index or len(by_group) < 2:
        return None
    org = by_group.loc[GROUP_ORG]
    independent = by_group.drop(GROUP_ORG).iloc[0]
    return [
        (percent(org["todos_pct"]), True), (" de todos os posts são de organizações, contra ", False),
        (percent(org["top_pct"]), True), (" do top. Um post de organização teve ", False),
        (percent(org["chance"], 2), True), (" de chance de entrar no top; um independente, ", False),
        (percent(independent["chance"], 2), True), (".", False),
    ]


def high_volume_sentence(volume: pd.DataFrame) -> list:
    """'418 autores publicaram 10.841 posts e receberam 2.177 reações no total. Os 10 que mais publicaram:'."""
    return [
        (f"{number(len(volume))} autores", True),
        (f" publicaram {number(volume['posts'].sum())} posts e receberam "
         f"{number(volume['reacoes_total'].sum())} reações no total. Os 10 que mais publicaram:", False),
    ]
