"""Методы анализа, применяемые к данным дашборда.

Интеграция методов курса:
- временной ряд и детекция аномалий (скользящее окно + Z-score);
- графовый анализ (центральность, сообщества Louvain);
- частотность ключевых слов (для облака слов);
- базовая статистика по тональности.
"""

from __future__ import annotations

import json
from pathlib import Path

import networkx as nx
import numpy as np
import pandas as pd

try:
    import community as community_louvain
except ImportError:  # pragma: no cover
    community_louvain = None


def daily_series(df: pd.DataFrame) -> pd.DataFrame:
    """Дневной ряд числа упоминаний по тональности."""
    df = df.copy()
    df["date"] = pd.to_datetime(df["date"])
    daily = df.groupby([df["date"].dt.date, "sentiment"]).size().unstack(fill_value=0)
    daily = daily.reindex(columns=["positive", "neutral", "negative"], fill_value=0)
    daily["total"] = daily.sum(axis=1)
    return daily


def detect_anomalies(series: pd.Series, window: int = 7, threshold: float = 2.0) -> pd.Series:
    """Аномалии по Z-score в скользящем окне."""
    rolling_mean = series.rolling(window).mean()
    rolling_std = series.rolling(window).std()
    z = (series - rolling_mean) / (rolling_std + 1e-8)
    return series[z.abs() > threshold]


def sentiment_summary(df: pd.DataFrame) -> dict:
    """Сводка по тональности."""
    counts = df["sentiment"].value_counts().to_dict()
    total = len(df)
    return {
        "total": total,
        "counts": counts,
        "positive_share": round(counts.get("positive", 0) / total, 3) if total else 0.0,
        "negative_share": round(counts.get("negative", 0) / total, 3) if total else 0.0,
        "reach": int(df["reach"].sum()),
    }


def keyword_frequencies(df: pd.DataFrame) -> pd.DataFrame:
    """Частотность ключевых слов."""
    return df["keyword"].value_counts().rename("count").reset_index()


def build_graph(accounts_path: Path, edges_path: Path) -> nx.Graph:
    """Собирает граф аккаунтов из сохранённых данных."""
    accounts = json.load(open(accounts_path, encoding="utf-8"))
    edges = json.load(open(edges_path, encoding="utf-8"))
    graph = nx.Graph()
    for acc in accounts:
        graph.add_node(acc["id"], role=acc["role"])
    for e in edges:
        graph.add_edge(e["source"], e["target"], weight=e.get("weight", 1))
    return graph


def graph_analysis(graph: nx.Graph) -> dict:
    """Центральности и сообщества графа аккаунтов."""
    pagerank = nx.pagerank(graph, weight="weight")
    degree = dict(graph.degree())
    communities = {}
    if community_louvain is not None:
        communities = community_louvain.best_partition(graph, weight="weight")
    nodes = list(graph.nodes())
    return {
        "nodes": len(nodes),
        "edges": graph.number_of_edges(),
        "pagerank": pagerank,
        "degree": degree,
        "communities": communities,
        "top_influencers": sorted(pagerank, key=pagerank.get, reverse=True)[:8],
    }


def regional_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Упоминания по регионам."""
    return df.groupby("region")["reach"].sum().sort_values(ascending=False).reset_index()