from pathlib import Path
from typing import Any

from django.core.management.base import BaseCommand, CommandError, CommandParser

from apps.mailings.services import (
    CriticalImportError,
    ImportResult,
    MailingImportService,
)


class Command(BaseCommand):
    help = "Import mailing messages from an XLSX file."

    def add_arguments(self, parser: CommandParser) -> None:
        parser.add_argument("file_path", type=Path)

    def handle(self, *args: Any, **options: Any) -> None:
        file_path = options["file_path"]

        try:
            result = MailingImportService().import_file(file_path)
        except CriticalImportError as exc:
            raise CommandError(str(exc)) from exc

        self._write_result(result)

    def _write_result(self, result: ImportResult) -> None:
        self.stdout.write(f"processed rows: {result.processed_rows}")
        self.stdout.write(f"created: {result.created}")
        self.stdout.write(f"skipped: {result.skipped}")
        self.stdout.write(f"errors: {result.errors}")

        if result.row_errors:
            self.stdout.write("row errors:")
            for row_error in result.row_errors:
                self.stdout.write(f"  row {row_error.row_number}: {row_error.message}")
