# Arsenkin API - Python Client

Простая Python-библиотека для работы с API Arsenkin.ru и выгрузки результатов в pandas DataFrame.

## Установка

### 1) Установка из GitHub

```bash
pip install "git+https://github.com/GeorgeShilov/arsenkin-api.git#egg=arsenkin-api[pandas]"
```

### 2) Установка в Jupyter Notebook

```python
!pip install "git+https://github.com/GeorgeShilov/arsenkin-api.git#egg=arsenkin-api[pandas]"
```

---

## Самый простой пример

```python
from arsenkin_api import ArsenkinClient

# 1. Создаем клиент
client = ArsenkinClient(api_key="ВАШ_API_KEY")

# 2. Запускаем проверку ТОП
result = client.get_checktop(
    queries=["ремонт киа", "сервис киа"],
    search_engines=[
        {"type": 1, "region": 213}  # Яндекс, Москва
    ],
    depth=10,
    is_snippet=True
)

# 3. Преобразуем в DataFrame
df = client.get_results_dataframe(result)

# 4. Смотрим результат
print(df.head())
print("Строк в таблице:", len(df))
```

---

## Пример: сохранить в CSV

```python
from arsenkin_api import ArsenkinClient

client = ArsenkinClient(api_key="ВАШ_API_KEY")

result = client.get_checktop(
    queries=["купить ноутбук"],
    search_engines=[{"type": 11, "region": 1011969}],  # Google, Москва
    depth=10,
    is_snippet=True
)

df = client.get_results_dataframe(result)
df.to_csv("results.csv", index=False, encoding="utf-8-sig")

print("Файл сохранен: results.csv")
```

---

## Пример: фильтрация в pandas

```python
from arsenkin_api import ArsenkinClient

client = ArsenkinClient(api_key="ВАШ_API_KEY")

result = client.get_checktop(
    queries=["python курсы", "обучение python"],
    search_engines=[{"type": 1, "region": 213}],
    is_snippet=True
)

df = client.get_results_dataframe(result)

# Только ТОП-5
top5 = df[df["position"] <= 5]

# Только строки с непустым title
with_title = df[df["title"].notna() & (df["title"] != "")]

print("ТОП-5 строк:", len(top5))
print("С title:", len(with_title))
```

---

## Типы поисковых систем (`type`)

- `1` — Яндекс XML
- `2` — Яндекс Desktop
- `3` — Яндекс Mobile
- `11` — Google Desktop
- `12` — Google Mobile
- `20` — YouTube Desktop
- `21` — YouTube Mobile

`region` — ID региона (пример: Яндекс Москва = `213`, Google Москва = `1011969`).

---

## Что возвращает DataFrame

Основные колонки:

- `query` — поисковый запрос
- `search_engine` — поисковая система
- `region` — регион
- `position` — позиция в выдаче
- `url` — ссылка
- `title` — заголовок
- `snippet` — сниппет

---

## Поддержка

- Репозиторий: https://github.com/GeorgeShilov/arsenkin-api
- Issues: https://github.com/GeorgeShilov/arsenkin-api/issues
