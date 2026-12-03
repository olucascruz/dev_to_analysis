"""Gráficos do painel em Altair (com tooltip ao passar o mouse).

Paleta (validada com o validador da skill de dataviz, modo claro, todos os pares):
- slot 1 azul #257de0: série única e "Organização"
- slot 2 laranja #f47230: "Independente" (contraste < 3:1 com o fundo: por isso todo
  gráfico tem legenda, tooltip e uma tabela com os mesmos valores)
"""
import altair as alt
import pandas as pd

from utils import GROUP_INDEPENDENT, GROUP_ORG

BLUE = "#257de0"
ORANGE = "#f47230"
SURFACE = "#ffffff"
INK = "#191919"
INK_SECONDARY = "#666666"
GRID = "#e7e7e7"
AXIS = "#c2c2c2"
FONT = 'system-ui, -apple-system, "Segoe UI", sans-serif'

GROUP_SCALE = alt.Scale(domain=[GROUP_ORG, GROUP_INDEPENDENT], range=[BLUE, ORANGE])

POINT_SIZE = 90  # ~10px de diâmetro (mínimo de 8px)


def _style(chart: alt.Chart, height: int) -> alt.Chart:
    """Recessive chrome: hairline solid grid, secondary ink for axes and legend."""
    return (
        chart.properties(height=height, background=SURFACE)
        .configure_view(stroke=None)
        .configure_axis(
            gridColor=GRID, gridWidth=1, domainColor=AXIS, tickColor=AXIS,
            labelColor=INK_SECONDARY, titleColor=INK_SECONDARY,
            labelFont=FONT, titleFont=FONT, labelFontSize=12, titleFontSize=12, titleFontWeight="normal",
        )
        .configure_legend(
            labelColor=INK_SECONDARY, titleColor=INK_SECONDARY, labelFont=FONT, titleFont=FONT,
            labelFontSize=12, titleFontSize=12, orient="top", direction="horizontal",
        )
        .configure_text(font=FONT, color=INK_SECONDARY, fontSize=11)
    )


def volume_engagement_scatter(summary: pd.DataFrame, name_field: str, tooltip: list) -> alt.Chart:
    """Articles in the top (x) x median reactions (y); point size = total reactions.

    Used for organizations (A) and authors. `summary` needs the columns artigos,
    reacoes_mediana, reacoes_total, the name column and a boolean `label` column
    marking which points get a text label.
    """
    # Extra room on the right so the labels of the points at the far right are not clipped.
    x_max = int(summary["artigos"].max() * 1.3) + 1
    base = alt.Chart(summary).encode(
        x=alt.X(
            "artigos:Q", title="Artigos no top",
            scale=alt.Scale(domain=[0, x_max], nice=False),
            axis=alt.Axis(tickMinStep=1, format="d"),
        ),
        y=alt.Y("reacoes_mediana:Q", title="Mediana de reações por artigo", scale=alt.Scale(zero=True)),
    )
    points = base.mark_circle(color=BLUE, opacity=0.75, stroke=SURFACE, strokeWidth=2).encode(
        size=alt.Size("reacoes_total:Q", title="Total de reações", scale=alt.Scale(range=[80, 900])),
        tooltip=tooltip,
    )
    # dx clears the radius of the biggest bubble (size 900 -> ~17px radius).
    labels = base.transform_filter(alt.datum.label).mark_text(align="left", dx=19, dy=-2).encode(
        text=f"{name_field}:N"
    )
    return _style(points + labels, height=380)


def organizations_scatter(orgs: pd.DataFrame, label_min_articles: int = 3) -> alt.Chart:
    """A: organizations. Labels on the ones with label_min_articles+ articles."""
    return volume_engagement_scatter(
        orgs.assign(label=orgs["artigos"] >= label_min_articles),
        "organization_name",
        [
            alt.Tooltip("organization_name:N", title="Organização"),
            alt.Tooltip("artigos:Q", title="Artigos"),
            alt.Tooltip("autores:Q", title="Autores"),
            alt.Tooltip("reacoes_mediana:Q", title="Mediana de reações"),
            alt.Tooltip("reacoes_total:Q", title="Total de reações"),
            alt.Tooltip("comentarios_total:Q", title="Total de comentários"),
        ],
    )


def authors_scatter(authors: pd.DataFrame, min_articles: int = 2) -> alt.Chart:
    """Authors with min_articles+ articles (with 1 article they would all pile up at x=1).

    Labels on the 3 authors with most articles and the 3 with most total reactions.
    """
    data = authors[authors["artigos"] >= min_articles].copy()
    labeled = data.nlargest(3, ["artigos", "reacoes_total"]).index.union(data.nlargest(3, "reacoes_total").index)
    data["label"] = data.index.isin(labeled)
    return volume_engagement_scatter(
        data,
        "author_name",
        [
            alt.Tooltip("author_name:N", title="Usuário"),
            alt.Tooltip("author_username:N", title="Perfil"),
            alt.Tooltip("organizacoes:N", title="Publicou por"),
            alt.Tooltip("artigos:Q", title="Artigos"),
            alt.Tooltip("reacoes_mediana:Q", title="Mediana de reações"),
            alt.Tooltip("reacoes_total:Q", title="Total de reações"),
            alt.Tooltip("comentarios_total:Q", title="Total de comentários"),
        ],
    )


def tags_scatter(tags: pd.DataFrame, min_articles: int = 2) -> alt.Chart:
    """C: articles with the tag (x, log scale) x median reactions (y). Tags in only 1 article are left out (noise).

    Labels only on the 3 most frequent tags and on the 3 that engage the most (among tags
    with 5+ articles): labeling every point would overlap. The rest is in the tooltip and the table.
    """
    data = tags[tags["artigos"] >= min_articles].copy()
    most_frequent = data.nlargest(3, "artigos").index
    most_engaging = data[data["artigos"] >= 5].nlargest(3, "reacoes_mediana").index
    data["label"] = data.index.isin(most_frequent.union(most_engaging))
    x_max = int(data["artigos"].max() * 1.6)  # room for the label of the most frequent tag
    base = alt.Chart(data).encode(
        x=alt.X(
            "artigos:Q", title="Artigos com a tag · escala logarítmica",
            scale=alt.Scale(type="log", domain=[min_articles, x_max], nice=False),
            axis=alt.Axis(values=[2, 3, 5, 10, 20, 30, 50], format="d"),
        ),
        y=alt.Y("reacoes_mediana:Q", title="Mediana de reações", scale=alt.Scale(zero=True)),
    )
    points = base.mark_circle(color=BLUE, size=POINT_SIZE, opacity=0.8, stroke=SURFACE, strokeWidth=2).encode(
        tooltip=[
            alt.Tooltip("tag:N", title="Tag"),
            alt.Tooltip("artigos:Q", title="Artigos"),
            alt.Tooltip("reacoes_mediana:Q", title="Mediana de reações"),
            alt.Tooltip("comentarios_mediana:Q", title="Mediana de comentários"),
        ]
    )
    labels = base.transform_filter(alt.datum.label).mark_text(align="left", dx=9, dy=-2).encode(text="tag:N")
    return _style(points + labels, height=380)


def reading_time_bars(summary: pd.DataFrame, field: str, title: str) -> alt.Chart:
    """Median of `field` per reading time range: one blue bar per range, value on top.

    Reactions and comments go in two separate charts (small multiples), each with its own
    scale, instead of two colors in one chart: orange already means "Independente" in the panel.
    """
    base = alt.Chart(summary).encode(
        x=alt.X("faixa:N", title="Tempo de leitura", sort=list(summary["faixa"]), axis=alt.Axis(labelAngle=0)),
        y=alt.Y(f"{field}:Q", title=title, scale=alt.Scale(zero=True), axis=alt.Axis(tickCount=5)),
        tooltip=[
            alt.Tooltip("faixa:N", title="Leitura"),
            alt.Tooltip("artigos:Q", title="Artigos"),
            alt.Tooltip(f"{field}:Q", title=title, format=".1f"),
        ],
    )
    bars = base.mark_bar(color=BLUE, size=48, cornerRadiusTopLeft=4, cornerRadiusTopRight=4)
    # Only 4 bars: the value on each one reads faster than the axis.
    # ".1~f": one decimal only when there is one (32.5, 29), the same values as the table.
    values = base.mark_text(dy=-8, color=INK).encode(text=alt.Text(f"{field}:Q", format=".1~f"))
    return _style(bars + values, height=300)


def group_strip(df: pd.DataFrame) -> alt.Chart:
    """B: distribution of reactions per group (one dot per article, with the median as a tick)."""
    jitter = alt.Chart(df).mark_circle(size=60, opacity=0.6, stroke=SURFACE, strokeWidth=1.5).encode(
        x=alt.X("number_reactions:Q", title="Reações por artigo", axis=alt.Axis(tickCount=10)),
        y=alt.Y("group:N", title=None, sort=[GROUP_ORG, GROUP_INDEPENDENT]),
        yOffset=alt.YOffset("jitter:Q"),
        color=alt.Color("group:N", title=None, scale=GROUP_SCALE, legend=None),
        tooltip=[
            alt.Tooltip("title:N", title="Artigo"),
            alt.Tooltip("author_name:N", title="Autor"),
            alt.Tooltip("organization_name:N", title="Organização"),
            alt.Tooltip("number_reactions:Q", title="Reações"),
        ],
    ).transform_calculate(jitter="random()")
    median = alt.Chart(df).mark_tick(color=INK, thickness=2, size=34).encode(
        x=alt.X("median(number_reactions):Q"),
        y=alt.Y("group:N", sort=[GROUP_ORG, GROUP_INDEPENDENT]),
        tooltip=[alt.Tooltip("group:N", title="Grupo"), alt.Tooltip("median(number_reactions):Q", title="Mediana")],
    )
    return _style(jitter + median, height=170)
