# Импорт email-рассылок из XLSX

Небольшой Django-проект для импорта email-рассылок из `.xlsx` файла через
management command.

Файл должен содержать строку с заголовками и обязательные колонки:

- `external_id`
- `user_id`
- `email`
- `subject`
- `message`

`external_id` используется для идемпотентности: если запись уже была
импортирована, повторно она не создается и письмо не отправляется.

## Требования

- Python 3.10+
- PostgreSQL
- Docker / Docker Compose для локальной базы

## Настройка

Создать `.env` по примеру:

```bash
cp .env.example .env
```

Переменные для базы данных:

```env
POSTGRES_DB=mailings
POSTGRES_USER=mailings
POSTGRES_PASSWORD=mailings
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
```

## Установка зависимостей

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Запуск базы

```bash
docker compose --env-file .env up -d postgres
```

Перед запуском Django-команд загрузить переменные окружения:

```bash
set -a
source .env
set +a
```

## Миграции

```bash
python manage.py migrate
```

## Генерация примера XLSX

```bash
python manage.py generate_sample_xlsx sample_mailings.xlsx
```

Команда создаст файл с нужными заголовками и несколькими тестовыми строками.

## Импорт XLSX

```bash
python manage.py import_mailings sample_mailings.xlsx
```

В конце команда выводит статистику:

- processed rows;
- created;
- skipped;
- errors;
- краткий список ошибок строк.

Ошибки в отдельных строках не останавливают импорт. Критические ошибки, например
отсутствующий файл или неверные заголовки, останавливают команду.

## Тесты

```bash
pytest
```

В тестах отправка писем и задержка мокируются, реального ожидания нет.

## Проверки кода

```bash
ruff check .
black --check .
mypy .
```
