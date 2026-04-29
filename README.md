# Internal Tasks Demo (FastAPI + Next.js)

Мини-бэкенд + фронтенд для демонстрации флоу “internal task по проблеме бронирования”.

## Структура

- `backend/` — Python + FastAPI API
- `frontend/` — React + Next.js страница `/bookings/[booking_id]`

## Что реализовано

### Backend (FastAPI)

- Сущность `InternalTask`
- Эндпойнты:
  - `GET /bookings/{booking_id}/internal-tasks` — список задач
  - `POST /internal-tasks` — создание (уникальность по `booking_id`)
  - `PATCH /internal-tasks/{task_id}/status` — смена статуса
- Поведение:
  - При повторном создании для одного `booking_id` возвращается `409 Conflict` (запрет дубля)
  - При смене статуса обновляется запись и фиксируется событие в логах

### Frontend (Next.js)

- Страница: `frontend/app/bookings/[booking_id]/page.tsx`
- Блок `Internal Tasks`:
  - список задач
  - форма создания задачи
  - смена статуса (простая `select`)
  - отображение ошибок API и ошибок валидации

## Как запустить Backend

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt

uvicorn app.main:app --reload --port 8000
```

По умолчанию используется `in_memory` репозиторий (без MongoDB).

Если хотите MongoDB-режим:

```bash
export INTERNAL_TASKS_REPO=mongo
export MONGO_URI="mongodb://localhost:27017"
export MONGO_DB="keygo"
export MONGO_COLLECTION="internal_tasks"
uvicorn app.main:app --reload --port 8000
```

## Как запустить Frontend

```bash
cd frontend
npm install

# укажите адрес backend
export NEXT_PUBLIC_BACKEND_URL="http://localhost:8000"

npm run dev
```

Открыть: `http://localhost:3000/bookings/<booking_id>`

## Как запустить тесты

### Backend tests (pytest)

```bash
cd backend
source .venv/bin/activate
pytest -q
```

### Frontend tests (Jest + React Testing Library)

```bash
cd frontend
npm test
```

## Логи / Monitoring / Grafana / Sentry (как бы подключили)

### Какие события логировать

Рекомендуемые log-события (structured logging, поля одинакового формата):

- `internal_task_created`
  - `booking_id`, `task_id`, `status`
- `internal_task_create_failed`
  - `booking_id`, `error_type`, `error_message` (и/или `http_status`)
- `internal_task_status_changed`
  - `task_id`, `booking_id`, `old_status`, `new_status`
- `internal_task_status_change_failed`
  - `task_id`, `booking_id`, `error_type`, `error_message`

В демо-реализации уже есть базовые `logger.info` / `logger.exception` для этих точек.

### Какие ошибки отправлять в Sentry

Отправлять в Sentry:

- любые необработанные исключения (500)
- ошибки репозитория (например, проблемы с Mongo)
- ошибки интеграций (если появятся)

Технически обычно достаточно:
- поднять Sentry SDK и настроить FastAPI middleware/handler
- в `except`-ветках добавлять `sentry_sdk.capture_exception(e)` (или довериться интеграции, если middleware всё ловит)

В демо Sentry инициализируется только если задан `SENTRY_DSN`.

### Какие метрики вывести в Grafana

Минимальный набор:

- `Internal_task_active_count` (Gauge)
  - количество задач со статусом `active`
- `internal_task_create_failed_total` (Counter)
  - общее число неуспешных попыток создания
- `internal_task_status_change_failed_total` (Counter)
  - общее число неуспешных попыток смены статуса

В демо-реализации метрики сделаны так, что при наличии `prometheus_client` они включаются, иначе логика работает без метрик.

### Какой алерт настроить (пример)

Пример алерта для Tech Ops:

- условие:
  - если скорость роста `internal_task_create_failed_total` превышает `N` ошибок за 10 минут
- действие:
  - уведомить Tech Ops (email/Slack/PagerDuty)

Пример (как это формулируется для PromQL):

```text
rate(internal_task_create_failed_total[10m]) > N / (10 * 60)
```

