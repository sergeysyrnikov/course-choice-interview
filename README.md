# FastAPI Interview Service

Сервис для проведения короткого LLM-интервью: принимает ответ респондента, через OpenRouter возвращает уточняющий вопрос или благодарность с завершением.

## Как работает сейчас

### Сценарий интервью

1. Пользователь отвечает на вопрос «Расскажите, как вы выбирали последний онлайн-курс?» (текст задаётся на фронте в `frontend/index.html`).
2. Бэкенд отправляет ответ в LLM с system prompt: если ответ **достаточен** — благодарность и `finished: true`; если **поверхностный** — один уточняющий вопрос и `finished: false`.
3. При уточнении пользователь отвечает ещё раз; второй запрос всегда завершает интервью благодарностью.

На фронте после завершения показываются **все ответы пользователя** и финальная реакция исследователя.

### Stateless без БД

Сессий и базы данных **нет** — осознанное решение для двухшагового сценария:

| Шаг | Что отправляет клиент |
|-----|------------------------|
| 1 | `question`, `answer` |
| 2 | `question`, `answer`, `initial_answer`, `clarifying_question` |

Контекст первого шага клиент хранит сам (JS state). Сервер не помнит историю между запросами — достаточно для ТЗ и быстрого MVP.

### LLM и промпт

- Провайдер: **OpenRouter** (`OPENROUTER_MODEL`, `OPENROUTER_TEMPERATURE=0.2`).
- Исходный вопрос передаётся в user message, чтобы модель понимала контекст.
- На первом шаге модель возвращает `CLARIFY` / `FINISH` + текст; на втором — только благодарность.

### API

`POST /api/v1/interviews/answers` — заголовок `X-API-Key`, тело:

```json
{
  "question": "Расскажите, как вы выбирали последний онлайн-курс?",
  "answer": "Выбрал по совету друга"
}
```

Ответ: `feedback`, `finished`, `tokens` (расход prompt/completion).

## Стек и инструменты

- **Python** 3.14, **FastAPI**, **Pydantic v2**, **httpx**
- **OpenRouter** — LLM (`OPENROUTER_API_KEY`, `OPENROUTER_MODEL`, `OPENROUTER_TEMPERATURE`, `OPENROUTER_TIMEOUT`)
- **API-ключ** — доступ к интервью (`SECURITY_API_KEY`, заголовок `X-API-Key`)
- Наблюдаемость: **Prometheus** (`/metrics`), опционально **Sentry**
- Зависимости и окружение: **`uv`** (`uv sync`, `uv run`)

## Будущее развитие

План эволюции — от текущего stateless MVP к полноценному исследовательскому инструменту.

### Этап 1 — PostgreSQL и сессии (приоритет)

В проекте уже заложена инфраструктура, но в compose и DI **не активна**:

- **PostgreSQL** — сервис в `docker-compose.yml` закомментирован
- **SQLAlchemy 2.0** (async) — `app/infrastructure/persistence/`, UoW, базовый репозиторий
- **Alembic** — `migrations/`, цели в `Makefile` (`migrations-*`)

Что это даст:

- `interview_id` — сервер ведёт сессию, клиент не шлёт `initial_answer` / `clarifying_question` вручную
- сохранение всех ответов, timestamps, статуса (`in_progress` / `finished`)
- устойчивость к перезагрузке страницы (при связке с `session_id` или cookie)

### Этап 2 — продуктовые фичи

- несколько сценариев интервью (конфиг вопросов в БД или JSON)
- экспорт ответов (CSV/JSON) и простая аналитика
- админка или read-only API для просмотра результатов
- `sessionStorage` / resume flow на фронте (можно и до БД, как промежуточный шаг)

### Этап 3 — только при появлении задачи

**Векторная БД** — не следующий шаг по умолчанию. Имеет смысл, если появится:

- семантический поиск по архиву из сотен/тысяч интервью («похожие ответы»)
- **RAG** по методическим материалам или базе курсов
- длинные диалоги (10+ реплик) с выборкой релевантного контекста

Для текущего двухшагового интервью достаточно LLM + промпт + (опционально) PostgreSQL.

### Дорожная карта (кратко)

```
Сейчас     → stateless API + LLM + простой HTML-фронт
Далее      → PostgreSQL, сессии, персистентность ответов
Потом      → несколько сценариев, экспорт, аналитика
По demand  → vector DB / RAG, если нужен поиск по смыслу или большой архив
```

## Архитектура и код

Слои (clean architecture):

| Слой | Путь | Назначение |
|------|------|------------|
| Domain | `app/domain/` | модели, доменные интерфейсы (порты), исключения |
| Application | `app/application/` | use-case сервисы, `Command` DTO |
| Infrastructure | `app/infrastructure/` | ORM, репозитории, адаптеры (OpenRouter, БД) |
| Interfaces | `app/interfaces/` | HTTP-роутеры, схемы запросов/ответов |
| Core | `app/core/` | DI, настройки, логирование, exception handlers |

Зависимости: `interfaces → application → domain ← infrastructure` (инфраструктура не импортируется в application/domain).

## Запуск

```bash
cp .env.example .env   # задать OPENROUTER_API_KEY и SECURITY_API_KEY
make up                # Docker: interview_service на http://localhost:8001
```

Статическая страница для ручной проверки: `frontend/index.html`.

### Встроенная документация API

После запуска сервиса доступна OpenAPI-документация FastAPI (при `make up` — порт **8001**):

| Интерфейс | URL |
|-----------|-----|
| Swagger UI | http://localhost:8001/docs |
| ReDoc | http://localhost:8001/redoc |
| OpenAPI JSON | http://localhost:8001/openapi.json |

### API-ключ (`SECURITY_API_KEY`)

Эндпойнт интервью (`POST /api/v1/interviews/answers`) требует заголовок:

```http
X-API-Key: <значение из SECURITY_API_KEY>
```

- Ключ задаётся в `.env` как `SECURITY_API_KEY` (см. `.env.example`).
- Для `frontend/index.html` то же значение нужно указать в константе `API_KEY` в скрипте страницы.
- Если `SECURITY_API_KEY` пустой, проверка ключа отключена (удобно для локальной разработки).
- `/health` и корневой эндпойнт ключа не требуют.

## Тесты

- Юнит-тесты use-case сервисов и обработчиков: `tests/unit/`
- Интеграционные тесты API: `tests/integration/`

Краткий контекст для ассистентов: **`AGENTS.md`**.
