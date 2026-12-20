# Мониторинг отзывов и конкурентов на маркетплейсах

Система собирает отзывы и данные конкурентов на маркетплейсах, анализирует отзывы и выявляет тренды.

- `backend/` — серверная часть: Python, FastAPI, Pydantic.
- `frontend/` — веб-интерфейс: TypeScript, Vue 3, Vite.
- `final.md` — описание акторов, прецедентов, требований и архитектуры.

## Требования

- Python 3.11+ и [uv](https://docs.astral.sh/uv/)
- Node.js 18+ и npm

## Запуск backend

```bash
cd backend
uv sync
uv run uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

- API: http://127.0.0.1:8000/api
- Swagger UI: http://127.0.0.1:8000/api/docs
- Проверка: http://127.0.0.1:8000/api/health

Настройки задаются переменными среды с префиксом `APP_` (например, `APP_DATABASE_URL`) или файлом `backend/.env`.

Данные хранятся в памяти и заполняются mock-генератором (`backend/app/mock_data.py`). Сеть не используется. После перезапуска backend данные и созданные пользователи сбрасываются.

Демо-учётные записи:

| Логин | Пароль | Роль |
|-------|--------|------|
| `admin` | `admin12345` | Администратор |
| `manager` | `manager12345` | Пользователь |
| `analyst` | `analyst12345` | Пользователь |

Реализованные прецеденты: UC-1 (вход, выход, блокировка после 5 неудачных попыток на 10 минут), UC-2 (список и карточка отзывов и вопросов), UC-3 (фильтры и поиск), UC-8 (управление пользователями, только Администратор), UC-14 (список своих товаров), UC-15 (подробная аналитика товара за период).

## Запуск frontend

```bash
cd frontend
npm install
npm run dev
```

Интерфейс откроется на http://127.0.0.1:5173. Запросы к `/api` Vite проксирует на backend (`http://127.0.0.1:8000`), поэтому backend должен быть запущен.

Сборка для продакшена:

```bash
npm run build
npm run preview
```

## Типы API

Типы задаются один раз — в Pydantic-моделях `backend/app/schemas/`. Дальше они передаются во frontend автоматически:

1. `backend/scripts/export_openapi.py` выгружает схему OpenAPI в `backend/openapi.json`.
2. `openapi-typescript` превращает её в `frontend/src/api/schema.d.ts`.
3. `frontend/src/api/types.ts` берёт из этого файла готовые типы (`User`, `Review` и др.).

`npm run generate:types` запускает шаги 1–2 вручную. Перед `npm run dev` и `npm run build` он выполняется сам.

Файлы `backend/openapi.json` и `frontend/src/api/schema.d.ts` хранятся в репозитории. `schema.d.ts` не редактируется вручную: после правки Pydantic-моделей запустите `npm run generate:types`.

Скрипт `generate:types` вызывает `uv`, поэтому перед ним нужен установленный `uv` и выполненный `uv sync` в `backend/`.
