# ARCHITECTURE.md

# Архитектура

Проект должен быть простым Django-приложением, а не DDD/Clean Architecture демонстрацией.

Сеньорность здесь — это не количество слоев, а простота, читаемость и поддерживаемость.

---

## Рекомендуемая структура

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

Можно добавить `exceptions.py`, если это действительно полезно.

Не добавлять без необходимости:

- `dto.py`;
- `constants.py`;
- `selectors.py`;
- `repositories.py`;
- `interfaces.py`;
- `use_cases.py`;
- `domain/`;
- `infrastructure/`.

---

## Слои

### models.py

Только хранение данных:

- TextChoices;
- constraints;
- indexes;
- `__str__`;
- Meta.

Без бизнес-логики импорта.

### validators.py

Валидация одной строки.

Можно держать dataclass `ValidatedRow` прямо здесь, не выносить в отдельный `dto.py`.

### services.py

Бизнес-логика:

- `MailingImportService`;
- `EmailSender`;
- dataclass результата импорта, если нужен.

Сервис должен:

- читать XLSX;
- валидировать headers;
- валидировать строки;
- создавать записи;
- вызывать sender;
- считать статистику;
- обновлять ImportRun.

### management commands

Тонкий слой:

- принять аргументы;
- вызвать сервис;
- вывести статистику;
- превратить critical errors в `CommandError`.

---

## Транзакции

Не держать одну большую транзакцию на весь файл.

Использовать `transaction.atomic()` для создания одной записи.

Не держать транзакцию во время `sleep`.

---

## Идемпотентность

- unique constraint на `external_id`;
- проверка существования перед созданием;
- обработка `IntegrityError`;
- дубликаты считать skipped.

---

## PostgreSQL

PostgreSQL only.

Никакого SQLite fallback.

---

## Типизация

Использовать type hints умеренно:

- сервисы;
- валидатор;
- dataclasses;
- command helper methods, если есть.

Не использовать сложные абстракции только ради mypy.

Mypy должен помогать читать код, а не усложнять архитектуру.

---

## Что считается overengineering

Плохо:

- много файлов по 10 строк;
- repository pattern поверх Django ORM;
- selector layer для одного запроса;
- отдельный DTO-модуль ради одной dataclass;
- кастомные exceptions на каждую мелочь;
- generic/Protocol без реальной необходимости.

Хорошо:

- простая структура;
- понятные имена;
- минимум слоев;
- код легко читать.
