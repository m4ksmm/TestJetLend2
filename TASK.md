# TASK.md

# Тестовое задание: импорт email-рассылок из XLSX

## Цель

Реализовать Django-проект для импорта email-рассылок из XLSX-файла через management command.

Проект должен выглядеть как аккуратная работа Python/Django backend-разработчика уровня Middle+/Senior: простая архитектура, понятный код, хорошие тесты, без лишнего overengineering.

---

## Функциональность

XLSX-файл содержит письма для отправки. Первая строка файла — заголовки.

Обязательные колонки:

| column | description |
|---|---|
| `external_id` | уникальный идентификатор записи во внешней системе |
| `user_id` | идентификатор пользователя |
| `email` | email получателя |
| `subject` | тема письма |
| `message` | текст письма |

---

## Идемпотентность

`external_id` обеспечивает идемпотентность.

Если запись с таким `external_id` уже была импортирована раньше:

- повторно создавать запись нельзя;
- повторно отправлять письмо нельзя;
- строку нужно засчитать как skipped.

---

## Отправка email

Реальная отправка email не нужна.

Нужно имитировать отправку:

```python
sleep(randint(5, 20))
```

Требования:

- использовать `logging`, не `print`;
- задержка обязательна;
- в тестах реального ожидания быть не должно — `sleep` нужно мокать.

---

## Management command

Команда импорта:

```bash
python manage.py import_mailings path/to/file.xlsx
```

Команда должна:

1. Принять путь к файлу.
2. Проверить существование файла.
3. Проверить расширение `.xlsx`.
4. Открыть XLSX memory-efficient способом.
5. Проверить обязательные headers.
6. Валидировать строки.
7. Ошибочные строки не должны останавливать импорт.
8. Новые валидные строки сохранять в БД.
9. Для новых валидных строк имитировать отправку email.
10. Повторные `external_id` пропускать.
11. В конце вывести статистику.

---

## Статистика

Вывести:

- processed rows;
- created;
- skipped;
- errors;
- краткий список ошибок строк.

---

## Critical errors

Критические ошибки останавливают command:

- файл не найден;
- файл не `.xlsx`;
- файл невозможно открыть как XLSX;
- отсутствуют обязательные headers.

---

## PostgreSQL only

Использовать только PostgreSQL.

SQLite запрещен полностью:

- не использовать SQLite в settings;
- не использовать SQLite fallback;
- не упоминать SQLite как вариант запуска в README.

Настройки БД через env:

- `POSTGRES_DB`
- `POSTGRES_USER`
- `POSTGRES_PASSWORD`
- `POSTGRES_HOST`
- `POSTGRES_PORT`

Добавить:

- `docker-compose.yml`;
- `.env.example`.

---

## Модели

Достаточно двух моделей.

### MailingMessage

Поля:

- `external_id`;
- `user_id`;
- `email`;
- `subject`;
- `message`;
- `status`;
- `error_message`;
- `created_at`;
- `updated_at`;
- `sent_at`.

`external_id` уникален.

### ImportRun

Поля:

- `file_name`;
- `status`;
- `started_at`;
- `finished_at`;
- `processed_rows`;
- `created_count`;
- `skipped_count`;
- `error_count`;
- `error_message`.

Дополнительную модель для ошибок строк не добавлять без необходимости.

---

## Статусы

Использовать `TextChoices`.

---

## Валидация строки

Проверить:

- `external_id` не пустой;
- `user_id` не пустой;
- `user_id` приводится к `int`;
- `email` не пустой;
- `email` валидный;
- `subject` не пустой;
- `message` не пустой.

---

## XLSX memory-efficiency

Использовать:

```python
openpyxl.load_workbook(
    filename=file_path,
    read_only=True,
    data_only=True,
)
```

Строки читать через:

```python
worksheet.iter_rows(values_only=True)
```

Нельзя загружать весь файл в список.

Workbook обязательно закрывать.

---

## Архитектура

Простая структура:

```text
config/
    settings.py
    urls.py
    wsgi.py
    asgi.py

apps/
    mailings/
        admin.py
        apps.py
        models.py
        services.py
        validators.py

        management/
            commands/
                import_mailings.py
                generate_sample_xlsx.py

        tests/
            test_validators.py
            test_services.py
            test_commands.py
```

Не создавать без необходимости:

- `dto.py`;
- `constants.py`;
- `selectors.py`;
- `repositories.py`;
- `use_cases.py`;
- `domain/`;
- `infrastructure/`.

Можно добавить `exceptions.py`, если это реально улучшает читаемость.

---

## Тесты

Использовать:

- pytest;
- pytest-django;
- pytest-mock;
- pytest-cov.

Не использовать:

- unittest.TestCase;
- factory_boy;
- faker;
- model_bakery.

Покрыть:

- успешный импорт;
- повторный импорт;
- duplicate external_id;
- файл не существует;
- файл не `.xlsx`;
- поврежденный XLSX;
- отсутствующие headers;
- пустую строку;
- пустой external_id;
- некорректный user_id;
- некорректный email;
- пустой subject;
- пустой message;
- mixed valid/invalid rows;
- статистику;
- отсутствие повторной отправки;
- mock sleep;
- import command;
- generate_sample_xlsx command.

---

## Type checking

Использовать `mypy`, но без чрезмерного strict-mode.

Требования:

- type hints в сервисах;
- type hints в валидаторе;
- type hints в публичных функциях/методах;
- mypy должен проходить по проектному коду;
- не превращать проект в борьбу с типами;
- не добавлять сложные generic/Protocol без необходимости.

---

## Линтеры и форматирование

Использовать:

- ruff;
- black;
- mypy;
- pre-commit.

Не использовать отдельный `isort`.

Сортировку импортов должен делать `ruff` через правило `I`.

Настройки разместить в `pyproject.toml`.

---

## README

README должен содержать:

- описание проекта;
- стек;
- архитектуру;
- env;
- запуск PostgreSQL через Docker Compose;
- миграции;
- генерацию sample XLSX;
- запуск импорта;
- формат XLSX;
- пример данных;
- пример вывода команды;
- тесты;
- pytest-cov;
- ruff;
- black;
- mypy;
- pre-commit.

---

## Главное

Не усложнять.

Один нормальный сервис и один валидатор лучше, чем много мелких файлов и искусственная clean architecture.
