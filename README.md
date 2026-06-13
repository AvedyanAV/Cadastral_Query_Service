# Cadastral Query Service

Сервис принимает запрос с кадастровым номером, широтой и долготой, эмулирует обращение к внешнему серверу (до 60 секунд) и сохраняет запрос/ответ в PostgreSQL.

## Стек

- Python 3.11
- FastAPI (async)
- PostgreSQL
- asyncpg
- Alembic
- Docker / Docker Compose
- Pytest

## Быстрый запуск (Docker Compose)

```bash
docker compose up --build
```

Сервис будет доступен на `http://localhost:8000`.

Документация API: `http://localhost:8000/docs`

## Эндпоинты

| Метод | Путь | Описание |
|-------|------|----------|
| GET | `/ping` | Проверка, что сервер запущен |
| POST | `/query` | Запрос по кадастровому номеру |
| GET | `/history` | История всех запросов |
| GET | `/history?cadastral_number=...` | История по кадастровому номеру |
| POST | `/result` | Эмуляция внешнего сервера (`true` / `false`) |

### Пример запроса

```bash
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{
    "cadastral_number": "77:01:0001001:1001",
    "latitude": 55.7558,
    "longitude": 37.6173
  }'
```

Ответ:

```json
{
  "id": 1,
  "cadastral_number": "77:01:0001001:1001",
  "latitude": 55.7558,
  "longitude": 37.6173,
  "result": true,
  "created_at": "2026-06-13T12:00:00+00:00",
  "completed_at": "2026-06-13T12:00:45+00:00"
}
```

### История

```bash
# все запросы
curl http://localhost:8000/history

# по кадастровому номеру
curl "http://localhost:8000/history?cadastral_number=77:01:0001001:1001"
```

## Локальный запуск без Docker

1. Поднять PostgreSQL и создать БД `cadastral_db`.
2. Установить зависимости:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

3. Применить миграции:

```bash
export DATABASE_URL=postgresql://postgres:postgres@localhost:5432/cadastral_db
alembic upgrade head
```

4. Запустить сервер:

```bash
export EXTERNAL_SERVER_URL=http://localhost:8000/result
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## Переменные окружения

| Переменная | По умолчанию | Описание |
|------------|--------------|----------|
| `DATABASE_URL` | `postgresql://postgres:postgres@localhost:5432/cadastral_db` | Строка подключения к PostgreSQL |
| `EXTERNAL_SERVER_URL` | `http://localhost:8000/result` | URL эмулируемого внешнего сервера |
| `EXTERNAL_TIMEOUT` | `65.0` | Таймаут HTTP-запроса к внешнему серверу (сек) |
| `RESULT_MIN_DELAY` | `1.0` | Минимальная задержка эмуляции (сек) |
| `RESULT_MAX_DELAY` | `60.0` | Максимальная задержка эмуляции (сек) |

В `docker-compose.yml` задержки уменьшены до `0.1–1.0` сек для удобства проверки.

## Тесты

### Без PostgreSQL (быстрые unit-тесты)

```bash
pip install -r requirements.txt
pytest -v -m "not integration"
```

### Полный набор (нужен PostgreSQL)

```bash
docker compose up -d db
export DATABASE_URL=postgresql://postgres:postgres@localhost:5432/cadastral_db
pytest -v
```

## Структура проекта

```
app/
  main.py           # FastAPI приложение
  config.py         # Настройки
  database.py       # asyncpg pool
  repository.py     # SQL-запросы
  services.py       # HTTP к внешнему серверу и эмуляция
  schemas.py        # Pydantic модели
  routers/          # /ping, /query, /history, /result
alembic/            # Миграции БД
tests/              # Pytest
Dockerfile
docker-compose.yml
```
