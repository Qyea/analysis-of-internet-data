"""Построение интерактивных Plotly-фигур для дашборда.

Реализованы типы визуализации из лекции и задания: временной ряд (area), 
распределение тональности (donut), топ-тем (bar), граф сети (force-directed),
географическое распределение (bar по регионам) и облако слов (matplotlib PNG).
"""

from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

SENTIMENT_COLORS = {"positive": "#2ecc71", "neutral": "#95a5a6", "negative": "#e74c3c"}


def sentiment_timeline(daily: pd.DataFrame) -> go.Figure:
    """Динамика упоминаний по дням, разложенная по тональности."""
    idx = pd.to_datetime(daily.index)
    fig = go.Figure()
    for sentiment in ("positive", "neutral", "negative"):
        fig.add_trace(go.Scatter(
            x=idx, y=daily[sentiment], name=sentiment,
            mode="lines", stackgroup="one", line=dict(width=0.5),
            fillcolor=SENTIMENT_COLORS[sentiment],
        ))
    fig.update_layout(
        title="Динамика упоминаний NovaPay по тональности",
        xaxis_title="Дата", yaxis_title="Число упоминаний",
        hovermode="x unified", template="plotly_white",
    )
    return fig


def sentiment_donut(counts: dict) -> go.Figure:
    """Распределение тональности (donut chart)."""
    labels = [k for k in ("positive", "neutral", "negative") if counts.get(k, 0) > 0]
    values = [counts.get(k, 0) for k in labels]
    fig = go.Figure(go.Pie(
        labels=labels, values=values, hole=0.45,
        marker=dict(colors=[SENTIMENT_COLORS[k] for k in labels]),
        textinfo="percent",
    ))
    fig.update_layout(title="Распределение тональности", template="plotly_white")
    return fig


def topics_bar(topics: pd.DataFrame) -> go.Figure:
    """Топ обсуждаемых тем (горизонтальная диаграмма)."""
    fig = px.bar(
        topics.sort_values("count"), x="count", y="keyword", orientation="h",
        color_discrete_sequence=["#4C72B0"],
    )
    fig.update_layout(
        title="Топ обсуждаемых тем",
        xaxis_title="Число упоминаний", yaxis_title="",
        template="plotly_white", height=400,
    )
    return fig


def network_plot(graph, pagerank: dict, communities: dict) -> go.Figure:
    """Граф аккаунтов, раскрашенный по сообществам (force-directed)."""
    import networkx as nx

    pos = nx.spring_layout(graph, seed=42, k=0.6)
    edge_x, edge_y = [], []
    for u, v in graph.edges():
        x0, y0 = pos[u]; x1, y1 = pos[v]
        edge_x += [x0, x1, None]; edge_y += [y0, y1, None]
    edge_trace = go.Scatter(x=edge_x, y=edge_y, mode="lines",
                            line=dict(width=0.6, color="#cccccc"), hoverinfo="none")

    node_x = [pos[n][0] for n in graph.nodes()]
    node_y = [pos[n][1] for n in graph.nodes()]
    node_color = [communities.get(n, 0) for n in graph.nodes()]
    node_size = [8 + 22 * pagerank.get(n, 0) / max(0.001, max(pagerank.values())) for n in graph.nodes()]
    node_trace = go.Scatter(
        x=node_x, y=node_y, mode="markers",
        marker=dict(size=node_size, color=node_color, colorscale="Viridis",
                    showscale=True, colorbar=dict(title="Сообщество")),
        text=[f"{n} (PR={pagerank.get(n,0):.3f})" for n in graph.nodes()],
        hoverinfo="text",
    )
    fig = go.Figure(data=[edge_trace, node_trace])
    fig.update_layout(
        title="Сеть аккаунтов по сообществам (размер — PageRank)",
        showlegend=False, template="plotly_white", height=460,
        xaxis=dict(visible=False), yaxis=dict(visible=False),
    )
    return fig


def regions_bar(regional: pd.DataFrame) -> go.Figure:
    """Географическое распределение упоминаний по регионам."""
    fig = px.bar(regional.sort_values("reach"), x="reach", y="region", orientation="h",
                 color="reach", color_continuous_scale="Blues")
    fig.update_layout(
        title="Охват по регионам",
        xaxis_title="Охват (reach)", yaxis_title="",
        template="plotly_white", height=400,
    )
    return fig


def make_wordcloud(keyword_freq: pd.DataFrame, save_path: str) -> None:
    """Генерирует облако слов (matplotlib) и сохраняет PNG."""
    import matplotlib.pyplot as plt
    from wordcloud import WordCloud

    weights = dict(zip(keyword_freq["keyword"], keyword_freq["count"]))
    wc = WordCloud(width=900, height=450, background_color="white",
                   colormap="viridis", random_state=42).generate_from_frequencies(weights)
    plt.figure(figsize=(10, 5))
    plt.imshow(wc, interpolation="bilinear")
    plt.axis("off")
    plt.title("Облако ключевых слов упоминаний NovaPay")
    plt.tight_layout()
    plt.savefig(save_path, dpi=120, bbox_inches="tight")
    plt.close()