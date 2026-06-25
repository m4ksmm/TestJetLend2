from collections.abc import Iterator
from pathlib import Path
from typing import Any

from openpyxl import load_workbook
from openpyxl.utils.exceptions import InvalidFileException
from openpyxl.workbook.workbook import Workbook

from apps.mailings.exceptions import CriticalImportError

REQUIRED_HEADERS = ("external_id", "user_id", "email", "subject", "message")


class XlsxMailingReader:
    def __init__(self, file_path: Path) -> None:
        self.file_path = file_path
        self.workbook: Workbook | None = None

    def __enter__(self) -> "XlsxMailingReader":
        try:
            self.workbook = load_workbook(
                filename=self.file_path,
                read_only=True,
                data_only=True,
            )
        except (InvalidFileException, OSError, ValueError) as exc:
            raise CriticalImportError(f"Unable to open XLSX file: {exc}") from exc

        return self

    def __exit__(self, *args: object) -> None:
        if self.workbook is not None:
            self.workbook.close()

    def iter_rows(self) -> Iterator[tuple[int, dict[str, Any]]]:
        if self.workbook is None:
            raise RuntimeError("Workbook is not opened")

        worksheet = self.workbook.active
        rows = worksheet.iter_rows(values_only=True)
        headers = self._read_headers(rows)
        header_map = self._build_header_map(headers)

        for row_number, row in enumerate(rows, start=2):
            yield row_number, self._build_row_data(row, header_map)

    def _read_headers(self, rows: Iterator[tuple[Any, ...]]) -> tuple[str, ...]:
        try:
            raw_headers = next(rows)
        except StopIteration as exc:
            raise CriticalImportError("XLSX file is empty") from exc

        return tuple(
            str(header).strip() if header is not None else "" for header in raw_headers
        )

    def _build_header_map(self, headers: tuple[str, ...]) -> dict[str, int]:
        header_map = {header: index for index, header in enumerate(headers) if header}
        missing_headers = [
            header for header in REQUIRED_HEADERS if header not in header_map
        ]
        if missing_headers:
            missing = ", ".join(missing_headers)
            raise CriticalImportError(f"Missing required headers: {missing}")

        return header_map

    def _build_row_data(
        self,
        row: tuple[Any, ...],
        header_map: dict[str, int],
    ) -> dict[str, Any]:
        return {
            header: row[index] if index < len(row) else None
            for header, index in header_map.items()
        }
