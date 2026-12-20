"""Сборка ноутбука Lab-11-Analysis.ipynb из ячеек."""

import nbformat as nbf

notebook = nbf.v4.new_notebook()
notebook["metadata"] = {
    "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
    "language_info": {"name": "python", "version": "3.12"},
}

md = nbf.v4.new_markdown_cell
code = nbf.v4.new_code_cell
cells: list = []

# ------------------------------------------------------------------ титул
cells.append(
    md(
        "# Итоговый проект. Консолидация методов анализа (дашборд мониторинга бренда NovaPay)\n"
        "\n"
        "Курс «Анализ интернет-данных для магистрантов», модуль 4.\n"
        "\n"
        "**Тема:** мониторинг бренда «NovaPay». Объединены данные из трёх условных "
        "источников (социальные сети, новости, отзывы) и сеть аккаунтов. Применены "
        "минимум 4 метода курса: **sentiment analysis**, **временной ряд + детекция "
        "аномалий**, **графовый анализ** (влиятельные аккаунты, сообщества Louvain), "
        "**частотность тем/облако слов**.\n"
        "\n"
        "Данные сгенерированы для лабораторной работы (реальный сбор офлайн "
        "недоступен). Интерактивный дашборд — `app.py` (Streamlit)."
    )
)

# ------------------------------------------------------------------ настройка
cells.append(
    code(
        "import sys\n"
        "import warnings\n"
        "from pathlib import Path\n"
        "\n"
        "warnings.filterwarnings(\"ignore\")\n"
        "\n"
        "PROJECT_ROOT = Path.cwd()\n"
        "while not (PROJECT_ROOT / \"src\" / \"data_prep.py\").exists() and PROJECT_ROOT != PROJECT_ROOT.parent:\n"
        "    PROJECT_ROOT = PROJECT_ROOT.parent\n"
        "sys.path.insert(0, str(PROJECT_ROOT))\n"
        "\n"
        "import numpy as np\n"
        "import pandas as pd\n"
        "import matplotlib.pyplot as plt\n"
        "\n"
        "plt.rcParams[\"font.family\"] = \"DejaVu Sans\"\n"
        "plt.rcParams[\"figure.dpi\"] = 110\n"
        "\n"
        "(PROJECT_ROOT / \"results\" / \"figures\").mkdir(parents=True, exist_ok=True)\n"
        "print(\"корень проекта:\", PROJECT_ROOT)\n"
    )
)

# ------------------------------------------------------------- данные
cells.append(
    md("## Консолидация данных\n"
       "Данные из трёх источников объединены в единый набор упоминаний.")
)
cells.append(
    code(
        "df = pd.read_csv(PROJECT_ROOT / \"data\" / \"mentions.csv\")\n"
        "print(\"упоминаний:\", len(df))\n"
        "print(\"по источникам:\", df[\"source\"].value_counts().to_dict())\n"
        "print(\"по тональности:\", df[\"sentiment\"].value_counts().to_dict())\n"
        "df.head()\n"
    )
)

# ------------------------------------------------------------- метод 1
cells.append(
    md("## Метод 1. Sentiment analysis\n"
       "Распределение тональности и охват.")
)
cells.append(
    code(
        "from src.analysis import sentiment_summary\n"
        "summary = sentiment_summary(df)\n"
        "print(\"всего:\", summary['total'])\n"
        "print(\"позитивных:\", summary['counts'].get('positive'), \"| негативных:\", summary['counts'].get('negative'))\n"
        "print(f\"доля позитивных: {summary['positive_share']:.0%}, доля негативных: {summary['negative_share']:.0%}\")\n"
        "print(\"охват (reach):\", summary['reach'])\n"
    )
)

# ------------------------------------------------------------- метод 2
cells.append(
    md("## Метод 2. Временной ряд и детекция аномалий\n"
       "Дневной ряд негативных упоминаний; Z-score в скользящем окне выделяет день "
       "инфоповода.")
)
cells.append(
    code(
        "from src.analysis import daily_series, detect_anomalies\n"
        "daily = daily_series(df)\n"
        "neg = daily['negative']\n"
        "anomalies = detect_anomalies(neg, window=7, threshold=2.0)\n"
        "print(\"дней с аномальным негативом:\", len(anomalies))\n"
        "if len(anomalies):\n"
        "    print(\"аномальные дни:\", [str(d) for d in anomalies.index])\n"
        "\n"
        "fig, ax = plt.subplots(figsize=(11, 4))\n"
        "ax.plot(neg.index, neg.values, color='#e74c3c', label='негативные упоминания')\n"
        "ax.scatter(anomalies.index, anomalies.values, color='black', zorder=5, label='аномалии')\n"
        "ax.set_title('Дневной ряд негативных упоминаний и аномалии (Z-score)')\n"
        "ax.set_xlabel('Дата'); ax.set_ylabel('Число упоминаний'); ax.legend()\n"
        "fig.tight_layout()\n"
        "fig.savefig(PROJECT_ROOT / \"results\" / \"figures\" / \"anomalies.png\", bbox_inches=\"tight\")\n"
        "plt.show()\n"
    )
)

# ------------------------------------------------------------- метод 3
cells.append(
    md("## Метод 3. Графовый анализ\n"
       "Сеть аккаунтов бренда: PageRank (влиятельные), сообщества Louvain.")
)
cells.append(
    code(
        "from src.analysis import build_graph, graph_analysis\n"
        "graph = build_graph(PROJECT_ROOT / \"data\" / \"accounts.json\", PROJECT_ROOT / \"data\" / \"network_edges.json\")\n"
        "ga = graph_analysis(graph)\n"
        "print(\"вершин:\", ga['nodes'], \"| рёбер:\", ga['edges'])\n"
        "print(\"сообществ (Louvain):\", len(set(ga['communities'].values())))\n"
        "print(\"топ влиятельных аккаунтов:\", ga['top_influencers'])\n"
    )
)
cells.append(
    code(
        "from src.viz import network_plot\n"
        "fig = network_plot(graph, ga['pagerank'], ga['communities'])\n"
        "fig.write_html(str(PROJECT_ROOT / \"results\" / \"figures\" / \"network.html\"))\n"
        "fig.show()\n"
    )
)

# ------------------------------------------------------------- метод 4
cells.append(
    md("## Метод 4. Частотность тем и облако слов")
)
cells.append(
    code(
        "from src.analysis import keyword_frequencies\n"
        "kw = keyword_frequencies(df).head(8)\n"
        "print(\"Топ-8 ключевых слов:\")\n"
        "print(kw.to_string(index=False))\n"
    )
)
cells.append(
    code(
        "from src.viz import make_wordcloud\n"
        "make_wordcloud(keyword_frequencies(df), str(PROJECT_ROOT / \"results\" / \"figures\" / \"wordcloud.png\"))\n"
        "from IPython.display import Image, display\n"
        "display(Image(str(PROJECT_ROOT / \"results\" / \"figures\" / \"wordcloud.png\")))\n"
    )
)

# ------------------------------------------------------------- выводы
cells.append(
    md(
        "## Выводы\n"
        "\n"
        "1. **Консолидация.** 6878 упоминаний из трёх источников (social 4149, news 1370, "
        "reviews 1359); распределение тональности: позитивных 33%, нейтральных 49%, "
        "негативных 18%; общий охват ~547 тыс.\n"
        "\n"
        "2. **Sentiment.** Доля негатива 18% — заметная, требует мониторинга.\n"
        "\n"
        "3. **Аномалии.** Z-score в скользящем окне выделил 1 день с аномально высоким "
        "негативом — совпадает с заложенным инцидентом (инфоповод).\n"
        "\n"
        "4. **Графовый анализ.** В сети из 50 аккаунтов выделены влиятельные "
        "медиа-хабы и инфлюенсеры (PageRank); Louvain обнаружил сообщества.\n"
        "\n"
        "5. **Темы.** Частотность выделяет ключевые темы (тарифы, обновление, сбой в "
        "приложении, кешбэк) — основа для облака слов и трендов.\n"
        "\n"
        "Эти методы объединены в интерактивный дашборд `app.py` (Streamlit) с 5 типами "
        "визуализации и фильтрами. Развёртывание на публичном хостинге (Streamlit "
        "Community Cloud / Render) требует внешней среды."
    )
)

notebook["cells"] = cells

with open(
    "/Applications/Developer/work/stalev/lab11/notebook/Lab-11-Analysis.ipynb",
    "w", encoding="utf-8",
) as file:
    nbf.write(notebook, file)

print("ноутбук собран: notebook/Lab-11-Analysis.ipynb")