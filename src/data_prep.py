"""Консолидация данных и методов курса для итогового дашборда.

Тема проекта — мониторинг бренда «NovaPay». Объединяются данные из трёх
условных источников (социальные сети, новости, отзывы) в единый набор
упоминаний, а также граф аккаунтов для сетевого анализа.

Методы анализа (минимум 4), применяемые к данным:
1. sentiment analysis (лексиконная модель);
2. временной ряд и детекция аномалий;
3. графовый анализ (влиятельные аккаунты, сообщества);
4. частотность ключевых слов (облако слов).

Корпус сконструирован для лабораторной работы: реальный сбор данных офлайн
недоступен, поэтому данные генерируются реалистично (сезонность, тональность,
инфоповод, сеть аккаунтов). Используется фиксированный random seed.
"""

from __future__ import annotations

import json
import random
from datetime import datetime, timedelta
from pathlib import Path

import networkx as nx
import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"

SEED = 2026
rng = random.Random(SEED)
rng_np = np.random.default_rng(SEED)

BRAND = "NovaPay"
START = datetime(2026, 9, 1, 0, 0, 0)
DAYS = 61  # сентябрь-октябрь 2026

SOURCES = {
    "social": ["twitter", "vk", "telegram"],
    "news": ["news"],
    "reviews": ["reviews"],
}
REGIONS = ["Москва", "Санкт-Петербург", "Новосибирск", "Екатеринбург", "Казань",
           "Краснодар", "Нижний Новгород", "Ростов-на-Дону", "Самара", "Челябинск"]

POS_KEYWORDS = ["удобно", "быстро", "отлично", "выгодно", "спасибо", "нравится", "качество", "надёжно"]
NEU_KEYWORDS = ["обновление", "тариф", "приложение", "новость", "сервис", "отчёт"]
NEG_KEYWORDS = ["сбой", "ошибка", "ужас", "проблема", "обман", "не работает", "задержка", "потерял"]

# Инфоповод: всплеск негатива (для детекции аномалий).
EVENT_DAY = 35  # день с резким ростом негатива


def baseline_rate(day: int, hour: int) -> float:
    """Базовая интенсивность упоминаний (суточная сезонность + тренд)."""
    daily = 1.0 + 0.9 * np.exp(-((hour - 19) / 4) ** 2) + 0.6 * np.exp(-((hour - 10) / 3) ** 2)
    trend = 1.0 + 0.25 * (day / DAYS)
    return daily * trend


def sentiment_weight(day: int, source: str) -> tuple[float, float, float]:
    """Вероятности (pos, neu, neg) для источника в день day."""
    base = {"social": (0.30, 0.55, 0.15), "news": (0.35, 0.55, 0.10), "reviews": (0.40, 0.30, 0.30)}
    pos, neu, neg = base[source]
    if day == EVENT_DAY:
        # Резкий всплеск негатива в день инцидента.
        return (pos * 0.3, neu * 0.4, neg + 0.6)
    if EVENT_DAY < day <= EVENT_DAY + 4:
        return (pos * 0.8, neu, neg + 0.15)
    return pos, neu, neg


def make_mentions() -> pd.DataFrame:
    rows = []
    for day in range(DAYS):
        for hour in range(24):
            dt = START + timedelta(days=day, hours=hour)
            rate = baseline_rate(day, hour)
            count = int(rng_np.poisson(rate * 3.0))
            for _ in range(count):
                source = rng.choices(list(SOURCES), weights=[0.6, 0.2, 0.2])[0]
                platform = rng.choice(SOURCES[source])
                pos, neu, neg = sentiment_weight(day, source)
                sentiment = rng.choices(["positive", "neutral", "negative"], weights=[pos, neu, neg])[0]
                keywords = {
                    "positive": POS_KEYWORDS, "neutral": NEU_KEYWORDS, "negative": NEG_KEYWORDS,
                }[sentiment]
                keyword = rng.choice(keywords)
                region = rng.choice(REGIONS)
                text = f"{BRAND}: {keyword} — упоминание в {platform}"
                rows.append({
                    "date": dt.date().isoformat(),
                    "hour": hour,
                    "source": source,
                    "platform": platform,
                    "region": region,
                    "sentiment": sentiment,
                    "keyword": keyword,
                    "text": text,
                    "reach": int(rng_np.poisson(120)) if sentiment == "positive" else int(rng_np.poisson(60)),
                })
    return pd.DataFrame(rows)


def make_network() -> tuple[nx.Graph, list[dict]]:
    """Сеть аккаунтов бренда: медиа-хабы, инфлюенсеры, пользователи."""
    graph = nx.Graph()
    accounts = []
    hubs = [f"media_{i}" for i in range(1, 4)]
    influencers = [f"influencer_{i}" for i in range(1, 8)]
    users = [f"user_{i}" for i in range(1, 41)]
    for name in hubs + influencers + users:
        accounts.append({"id": name, "role": "hub" if name in hubs else ("influencer" if name in influencers else "user")})
        graph.add_node(name, role="hub" if name in hubs else ("influencer" if name in influencers else "user"))
    for hub in hubs:
        for other in hubs + influencers[:4]:
            if hub != other:
                graph.add_edge(hub, other, weight=rng.randint(3, 10))
    for inf in influencers:
        for user in rng.sample(users, rng.randint(3, 8)):
            graph.add_edge(inf, user, weight=rng.randint(1, 4))
    for i in range(len(users)):
        for user in rng.sample(users, 2):
            if user != users[i] and rng.random() < 0.3:
                graph.add_edge(users[i], user, weight=1)
    return graph, accounts


def make_topics() -> list[dict]:
    topics = [
        {"topic": "сбой в приложении", "count": 1240},
        {"topic": "обновление", "count": 980},
        {"topic": "кешбэк и бонусы", "count": 860},
        {"topic": "скорость переводов", "count": 720},
        {"topic": "поддержка клиентов", "count": 640},
        {"topic": "безопасность", "count": 510},
        {"topic": "тарифы", "count": 470},
        {"topic": "мобильное приложение", "count": 430},
    ]
    return topics


def main() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    mentions = make_mentions()
    mentions.to_csv(DATA_DIR / "mentions.csv", index=False, encoding="utf-8-sig")

    graph, accounts = make_network()
    with open(DATA_DIR / "accounts.json", "w", encoding="utf-8") as file:
        json.dump(accounts, file, ensure_ascii=False, indent=2)
    # Сохраняем рёбра графа для пересборки в дашборде.
    edges = [{"source": u, "target": v, "weight": d.get("weight", 1)} for u, v, d in graph.edges(data=True)]
    with open(DATA_DIR / "network_edges.json", "w", encoding="utf-8") as file:
        json.dump(edges, file, ensure_ascii=False, indent=2)

    with open(DATA_DIR / "topics.json", "w", encoding="utf-8") as file:
        json.dump(make_topics(), file, ensure_ascii=False, indent=2)

    print(f"упоминаний: {len(mentions)}")
    print("по источникам:", mentions["source"].value_counts().to_dict())
    print("по тональности:", mentions["sentiment"].value_counts().to_dict())
    print(f"аккаунтов в сети: {len(accounts)}, рёбер: {len(edges)}")


if __name__ == "__main__":
    main()