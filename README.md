Ежедневная выгрузка заказов Wildberries: API → CSV + ClickHouse → уведомление в Telegram.
В текущей реализации я решил сделать это обычным python-скриптом. 

## Быстрый старт

### 1. Запустить ClickHouse

```bash
docker compose up -d
```

### 2. Установить зависимости

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 3. Настроить переменные окружения

```bash
cp .env.example .env
```

Заполните `.env`:

| Переменная | Описание |
|------------|----------|
| `WB_API_TOKEN` | Токен WB Statistics API |
| `TELEGRAM_BOT_TOKEN` | Токен бота от @BotFather |
| `TELEGRAM_CHAT_ID` | ID чата или группы |
| `CLICKHOUSE_HOST` | Хост ClickHouse (по умолчанию `localhost`) |
| `CLICKHOUSE_PORT` | HTTP-порт (по умолчанию `8123`) |
| `CLICKHOUSE_DATABASE` | База данных (по умолчанию `wb`) |

### 4. Запустить пайплайн

```bash
python main.py
```

Скрипт:
1. Забирает заказы за **вчера** (по часовому поясу Europe/Moscow)
2. Сохраняет CSV в `data/orders_YYYY-MM-DD.csv`
3. Загружает данные в ClickHouse (`wb.orders`), вместо Excel таблицы
4. Отправляет сообщение в Telegram с топ-3 артикулами

## Формат Telegram-сообщения

```
📦 Заказы WB за 18.06.2026
Всего: 47

Топ-3 артикула:
1. ART-001 — 12 заказов
2. ART-002 — 8 заказов
3. ART-003 — 5 заказов
```

Если заказов нет, отправляется сообщение с текстом «Заказов за вчера нет.»

## Выбор хранилища (п. 3 задания)

Вместо Google Sheets выбран **ClickHouse**. ClickHouse хранит данные колоночно со сжатием и выполняет агрегации (`GROUP BY`, топ-N) за миллисекунды даже на сотнях миллионов строк.

**Альтернативы:** PostgreSQL — надёжен для транзакций, но дороже и медленнее на аналитических запросах; Google Sheets — не масштабируется.

**Для ИИ:** из ClickHouse можно выгружать только нужный срез (`SELECT ... LIMIT` или `FORMAT Parquet`) и передавать в prompt — это экономит токены и даёт релевантный контекст. В проде поверх ClickHouse можно добавить FastAPI-эндпоинт. 

## Что бы доделал в проде

- **Airflow** — оркестрация DAG'ов по клиентам, retry при 429 от WB (лимит 1 req/min), backfill, алерты
- **FastAPI** — REST для дашбордов, ручной re-run выгрузки, API для ИИ-агентов, асинхронка
- **S3/MinIO** — сырой JSON от WB для аудита и переобработки
- **Идемпотентность** — дедупликация по `srid` перед INSERT
- **Multi-tenant** — изоляция данных клиентов, Vault для токенов
- **Мониторинг** — Prometheus/Grafana, алерты в Telegram при падении пайплайна
