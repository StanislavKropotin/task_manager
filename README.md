# Task Manager (FastAPI)

Простое CRUD API менеджера задач на FastAPI. Покрыто тестами (pytest). Есть Swagger-документация, Docker, Makefile, линтеры и тайпчеки.

## Стек и ключевые решения

- Backend: FastAPI (Python 3.12).
- Схемы: Pydantic v2.
- Тесты: pytest.
- Линтинг/форматирование: ruff.
- Тайпчеки: mypy.
- Контейнеризация: Docker + docker compose.
- Хранилище: in-memory репозиторий (без внешней БД).
- Swagger/OpenAPI: из коробки в FastAPI (/docs и /redoc).

## Функциональность

- Модель задачи: id (UUID), title (1..200), description (<=1000, опционально), status ∈ {created, in_progress, completed}.
- Операции:
  - POST /tasks — создать задачу.
  - GET /tasks/{id} — получить задачу по ID.
  - GET /tasks — получить список с фильтрацией по статусу и пагинацией offset/limit.
  - PATCH /tasks/{id} — частичное обновление (title/description/status).
  - DELETE /tasks/{id} — удалить задачу.
  - GET /health — проверка живости сервиса.

## Быстрый старт (локально)

Требуется Python 3.12.

- Создать виртуальное окружение и установить зависимости:
  - make venv
  - Активировать окружение:
    - Linux/macOS: source .venv/bin/activate
    - Windows (PowerShell): .\.venv\Scripts\Activate.ps1

- Запустить приложение:
  - make run
  - Открыть Swagger: http://localhost:8000/docs
  - Проверка живости: http://localhost:8000/health

- Запустить тесты, линты и тайпчеки:
  - make test
  - make lints
  - make format
  - make typechecks

## Makefile: команды

- make venv — создать виртуальное окружение и установить зависимости из requirements.txt.
- make run — запустить приложение локально (uvicorn 0.0.0.0:8000).
- make test — запустить тесты pytest.
- make lints — ruff format --check и ruff check.
- make format — отформатировать код (ruff format) и применить автофиксы (ruff check --fix).
- make typechecks — статическая типизация mypy для app и tests.
- make build — сборка Docker-образа (docker compose build).
- make up — запуск сервиса в Docker (docker compose up -d app).
- make down — остановка и удаление контейнеров (docker compose down).
- make logs — просмотр логов приложения (docker compose logs -f app).
- make app — интерактивный запуск сервиса с TTY внутри Docker (удобно для отладки).
- make test-docker — выполнить make test внутри контейнера.

## Запуск в Docker

- Собрать и запустить:
  - make build
  - make up
  - Открыть http://localhost:8000/docs

- Логи и остановка:
  - make logs
  - make down

- Запуск тестов внутри контейнера:
  - make test-docker

## Зависимости

Используется один файл зависимостей requirements.txt, который устанавливается:
- Локально: make venv.
- В контейнере: через pip install -r requirements.txt на этапе сборки Docker-образа.

## Эндпоинты: примеры

- Создать задачу:
curl -sX POST http://localhost:8000/tasks
-H "Content-Type: application/json"
-d '{"title": "Write tests"}'


- Получить задачу:
curl -s http://localhost:8000/tasks/<UUID>


- Список задач (фильтр по статусу и пагинация):
curl -s "http://localhost:8000/tasks?status=completed&offset=0&limit=10"


- Частичное обновление:
curl -sX PATCH http://localhost:8000/tasks/<UUID>
-H "Content-Type: application/json"
-d '{"status": "in_progress", "title": "Updated title"}'


- Удалить задачу:
curl -sX DELETE http://localhost:8000/tasks/<UUID> -i


- Проверка живости:
curl -s http://localhost:8000/health


## Качество кода и проверки

- PEP8 и чистый код: ruff используется как форматтер и линтер.
- Типы: mypy проверяет app и tests.
- Тесты: pytest покрывает happy-path и ошибки 404/422, фильтры статуса, пагинацию, частичные обновления, заголовок Location и корректность UUID.

## Как устроено внутри

- models.py — Pydantic v2-схемы: TaskCreate, TaskUpdate, TaskRead и enum TaskStatus.
- storage.py — InMemoryTaskRepository с Lock для потокобезопасности; CRUD-методы, ошибки TaskNotFoundError.
- main.py — DI через Depends(get_repo); обработка ошибок 404 для несуществующих задач; список с фильтром status и offset/limit; заголовок Location в ответе на создание.
