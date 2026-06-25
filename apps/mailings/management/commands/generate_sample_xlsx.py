from pathlib import Path
from typing import Any

from django.core.management.base import BaseCommand, CommandParser
from openpyxl import Workbook

from apps.mailings.services import REQUIRED_HEADERS


class Command(BaseCommand):
    help = "Generate a sample XLSX file for mailing import."

    def add_arguments(self, parser: CommandParser) -> None:
        parser.add_argument("file_path", type=Path)

    def handle(self, *args: Any, **options: Any) -> None:
        file_path = options["file_path"]
        file_path.parent.mkdir(parents=True, exist_ok=True)

        workbook = Workbook()
        worksheet = workbook.active
        worksheet.title = "mailings"
        worksheet.append(REQUIRED_HEADERS)
        worksheet.append(
            (
                "sample-1",
                1001,
                "first@example.com",
                "Welcome",
                "Hello from sample mailing.",
            )
        )
        worksheet.append(
            (
                "sample-2",
                1002,
                "second@example.com",
                "Reminder",
                "This is a sample reminder message.",
            )
        )

        workbook.save(file_path)
        workbook.close()

        self.stdout.write(f"Sample XLSX file created: {file_path}")
