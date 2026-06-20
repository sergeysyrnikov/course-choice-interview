# Interview Service — AGENTS.md

Ты в репозитории **interview_service** (сервис LLM-интервью для course-choice).

> **Ориентир:** [`README.md`](./README.md) — стек, слои и запуск.

---

## Возможности

- **REST** (`/api/v1/…`):
  - health — `/health/`
  - интервью — `POST /interviews/answers` (ответ респондента → реакция LLM)
- **Корень** `GET /api/v1/` — короткая диагностика (версия, timestamp)
- **OpenRouter** — исходящие вызовы LLM через [`app/infrastructure/llm/openrouter_client.py`](./app/infrastructure/llm/openrouter_client.py), порт [`IOpenRouterClient`](./app/domain/interfaces/llm/openrouter.py)
- **Метрики** — Prometheus: `GET /metrics` (через `prometheus-fastapi-instrumentator`)
- **Sentry** — при заданном `SENTRY_DSN` инициализируется в `lifespan` ([`app/app.py`](./app/app.py))
- **Frontend** — [`frontend/index.html`](./frontend/index.html) для ручного smoke-теста API

---

## Архитектура

- Clean Architecture: `domain` / `application` / `infrastructure` / `interfaces` / `core`
- DI: `dependency-injector` — [`app/core/di/containers.py`](./app/core/di/containers.py), сборка приложения — [`app/app.py`](./app/app.py)
- Async **SQLAlchemy** + **Alembic** и **PostgreSQL** подготовлены для расширения (репозитории, UoW, `migrations/`), но в текущем compose и DI БД **отключена** — см. закомментированные блоки в [`docker-compose.yml`](./docker-compose.yml) и `Container`
- Зависимости через `uv`

---

## Команды

```bash
make up                  # Docker: поднять сервисы
make down                # остановить
make test                # pytest + coverage
make validate            # format + lint + type-check
make migrations-create MSG="..."   # revision --autogenerate (когда БД включена)
make migrations-up       # upgrade head
make migrations-down     # downgrade -1
```

---

### OpenRouter

- Настройки: [`app/core/config/openrouter.py`](./app/core/config/openrouter.py) — `OPENROUTER_API_KEY`, `OPENROUTER_MODEL`, `OPENROUTER_TIMEOUT`
- Use-case: [`app/application/services/interview_service.py`](./app/application/services/interview_service.py)
- HTTP-схемы и роут: [`app/interfaces/api/schemas/interview.py`](./app/interfaces/api/schemas/interview.py), [`app/interfaces/api/routes/interview.py`](./app/interfaces/api/routes/interview.py)

### PostgreSQL / SQLAlchemy / Alembic (на будущее)

- Настройки БД: [`app/core/config/database.py`](./app/core/config/database.py) — `DATABASE_DSN` и параметры пула
- Менеджер сессий: [`app/infrastructure/persistence/database.py`](./app/infrastructure/persistence/database.py)
- Миграции: `migrations/`, `alembic.ini`; в compose — закомментированные `interview_service_postgres` и `interview_service_migrations`
