"""Итоговый дашборд мониторинга бренда NovaPay.

Запуск:  streamlit run app.py
Объединяет методы курса: sentiment analysis, временной ряд + детекция аномалий,
графовый анализ, частотность тем. Минимум 4 типа визуализации: временной ряд,
распределение тональности, облако слов, граф сети, география (по регионам).

Развёртывание вне песочницы: загрузить папку проекта в репозиторий и подключить
в Streamlit Community Cloud (https://share.streamlit.io) или Render.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parent
import sys

sys.path.insert(0, str(PROJECT_ROOT))

from src.analysis import (  # noqa: E402
    daily_series,
    detect_anomalies,
    sentiment_summary,
    keyword_frequencies,
    build_graph,
    graph_analysis,
    regional_summary,
)
from src.viz import (  # noqa: E402
    sentiment_timeline,
    sentiment_donut,
    topics_bar,
    network_plot,
    regions_bar,
    make_wordcloud,
)

st.set_page_config(page_title="Мониторинг бренда NovaPay", layout="wide")


@st.cache_data
def load_data() -> pd.DataFrame:
    return pd.read_csv(PROJECT_ROOT / "data" / "mentions.csv")


@st.cache_resource
def load_network():
    graph = build_graph(PROJECT_ROOT / "data" / "accounts.json",
                        PROJECT_ROOT / "data" / "network_edges.json")
    return graph


df = load_data()
graph = load_network()
ga = graph_analysis(graph)

st.title("📊 Дашборд мониторинга бренда NovaPay")
st.caption("Итоговый проект: интеграция методов анализа интернет-данных курса.")

# ---------------------------------------------------------------- фильтры
with st.sidebar:
    st.header("Фильтры")
    dates = pd.to_datetime(df["date"])
    default_start, default_end = dates.min().date(), dates.max().date()
    date_range = st.date_input("Период", value=[default_start, default_end],
                               min_value=default_start, max_value=default_end)
    if isinstance(date_range, (list, tuple)) and len(date_range) == 2:
        start_d, end_d = pd.Timestamp(date_range[0]), pd.Timestamp(date_range[1])
    else:
        start_d, end_d = pd.Timestamp(default_start), pd.Timestamp(default_end)

    platforms = st.multiselect(
        "Источник",
        ["social", "news", "reviews"],
        default=["social", "news", "reviews"],
    )
    sentiment_filter = st.radio(
        "Тональность", ["Все", "Позитивные", "Негативные", "Нейтральные"]
    )
    st.caption("Данные: сгенерированный корпус для лабораторной работы.")

# Применяем фильтры.
mask = (pd.to_datetime(df["date"]).dt.date >= start_d.date()) & (
    pd.to_datetime(df["date"]).dt.date <= end_d.date()
)
mask &= df["source"].isin(platforms)
if sentiment_filter == "Позитивные":
    mask &= df["sentiment"] == "positive"
elif sentiment_filter == "Негативные":
    mask &= df["sentiment"] == "negative"
elif sentiment_filter == "Нейтральные":
    mask &= df["sentiment"] == "neutral"
filtered = df[mask]

summary = sentiment_summary(filtered)

# ---------------------------------------------------------------- KPI
col1, col2, col3, col4 = st.columns(4)
col1.metric("Всего упоминаний", f"{summary['total']:,}".replace(",", " "))
col2.metric("Доля позитивных", f"{summary['positive_share']:.0%}")
col3.metric("Доля негативных", f"{summary['negative_share']:.0%}")
col4.metric("Охват (reach)", f"{summary['reach']:,}".replace(",", " "))

st.markdown("---")

# ---------------------------------------------------------------- графики
left, right = st.columns(2)

with left:
    daily = daily_series(filtered)
    if not daily.empty:
        st.plotly_chart(sentiment_timeline(daily), width="stretch")
        neg_anom = detect_anomalies(daily["negative"])
        if not neg_anom.empty:
            st.info(
                f"Детекция аномалий: {len(neg_anom)} день(дня) с аномально высоким "
                f"негативом (в т.ч. {neg_anom.index[-1]})."
            )

with right:
    st.plotly_chart(sentiment_donut(summary["counts"]), width="stretch")

col_left, col_right = st.columns(2)
with col_left:
    st.plotly_chart(topics_bar(keyword_frequencies(filtered)), width="stretch")
with col_right:
    st.plotly_chart(network_plot(graph, ga["pagerank"], ga["communities"]),
                    width="stretch")

# Облако слов и география.
col_w, col_r = st.columns(2)
with col_w:
    st.subheader("Облако ключевых слов")
    wc_path = PROJECT_ROOT / "results" / "wordcloud.png"
    make_wordcloud(keyword_frequencies(filtered), str(wc_path))
    st.image(str(wc_path), width="stretch")
with col_r:
    st.plotly_chart(regions_bar(regional_summary(filtered)), width="stretch")

st.markdown("---")
st.subheader("Топ влиятельных аккаунтов (графовый анализ)")
st.write(" | ".join(ga["top_influencers"]))
st.caption("PageRank и сообщества (Louvain) по сети аккаунтов бренда.")