# База данных 


## Структура проекта

```text
├── create_db.py          # Генерация базы данных (1 000 000 записей)
├── run_analysis.py       # Выполнение SQL-запросов, генерация HTML-таблиц и графиков
├── sql/                  # SQL-запросы для анализа данных
│   ├── q_counts.sql
│   ├── q_by_device.sql
│   └── q_yearly_signal.sql
├── output/               # Результаты анализа (HTML-отчёты и PNG-графики)
│   ├── counts.html
│   ├── by_device.html
│   ├── yearly_signal.html
│   ├── signal_hist.png
│   └── yearly_signal_trend.png
├── data/                 # Папка для файла базы (исключена из Git через .gitignore)
└── .gitignore
```

## Схема базы данных

* **`measurements`** — основная таблица измерений (1 000 000 строк) с сигналами (mV), флагами качества, индексами для ускорения запросов и намеренно добавленными значениями `NULL` для проверки качества данных.
* **`devices_allowed`** — справочник допустимых измерительных приборов.
* **`modes_allowed`** — справочник допустимых режимов работы (CW, Pulsed и др.).

## Требования

* Python 3.x
* Библиотеки: `pandas`, `matplotlib` 


## Запуск

1. **Создать базу данных** (`data/database.sqlite`):

py create_db.py


2. **Запустить анализ и обновить отчёты/графики** в папке `output/`:

py run_analysis.py
