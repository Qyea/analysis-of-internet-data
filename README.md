# Лабораторная работа 11. Итоговый проект: интерактивный дашборд

Курс «Анализ интернет-данных для магистрантов», модуль 4.

Итоговый проект объединяет методы курса в единый интерактивный продукт — дашборд
мониторинга бренда **NovaPay** на Streamlit с 5 типами визуализации и фильтрами.

## Тема и данные

Мониторинг бренда «NovaPay». Три условных источника (социальные сети, новости,
отзывы) объединены в **6878 упоминаний**; дополнительно — сеть аккаунтов (50
узлов, 71 ребро).

Применены **4 метода курса**: sentiment analysis, временной ряд + детекция
аномалий, графовый анализ (PageRank, Louvain), частотность тем/облако слов.

## Структура проекта

```
lab11/
├── Lab-11-Final-Dashboard-Project-Russian.docx  исходное задание
├── Lecture-11-...Russian.docx                   материалы лекции
├── README.md
├── requirements.txt                             зависимости
├── app.py                       Streamlit-дашборд (5 визуализаций, фильтры, KPI)
├── src/
│   ├── data_prep.py   консолидация данных (3 источника, сеть, темы)
│   ├── analysis.py    методы: временной ряд/аномалии, граф, темы, тональность
│   └── viz.py         Plotly-фигуры и облако слов
├── data/              mentions.csv, accounts.json, network_edges.json, topics.json
├── notebook/
│   └── Lab-11-Analysis.ipynb        консолидация методов (выполнен)
├── presentation/
│   └── presentation.html            слайды (10 минут, навигация стрелками)
├── report/
│   ├── report.md                итоговый отчёт
│   └── report.docx              итоговый отчёт в DOCX
└── tools/
    ├── generate_data.py      генерация данных
    ├── build_notebook.py     сборка ноутбука
    ├── run_notebook.py       исполнение ноутбука
    └── build_report_docx.py  генерация report.docx
```

## Окружение

Требуется Python 3.10+ (использована 3.12). Установка:

```
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

## Запуск

```
.venv/bin/python tools/generate_data.py     # сгенерировать данные
.venv/bin/python tools/build_notebook.py    # собрать ноутбук анализа
.venv/bin/python tools/run_notebook.py      # исполнить ноутбук
.venv/bin/streamlit run app.py              # запустить дашборд (браузер)
.venv/bin/python tools/build_report_docx.py # собрать report.docx
```

## Развёртывание

Дашборд задеплоен и доступно по ссылке:
[analysis-of-internet-data-6wt6nn5mtoh8rtjerfml7y.streamlit.app](https://analysis-of-internet-data-6wt6nn5mtoh8rtjerfml7y.streamlit.app/)

Локальный запуск:

```
.venv/bin/streamlit run app.py
```

## Выполненные задания

1. **Консолидация данных и методов.** 3 источника → 6878 упоминаний; 4 метода
   анализа (sentiment, временной ряд + аномалии, граф, темы).
2. **Дашборд.** Streamlit: 5 типов визуализации (временной ряд, donut тональности,
   облако слов, граф сети, география), фильтры (период/источник/тональность), KPI,
   детекция аномалий. Протестирован (0 исключений).
3. **Развёртывание и презентация.** Презентация `presentation/presentation.html`
   (10 минут); развёртывание на публичном хостинге — опубликовано, см. раздел
   Развёртывание.
