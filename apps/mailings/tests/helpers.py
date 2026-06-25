from collections.abc import Callable
from pathlib import Path

from openpyxl import Workbook

XlsxFactory = Callable[[Path, list[tuple[object, ...]]], Path]


def create_xlsx_file(path: Path, rows: list[tuple[object, ...]]) -> Path:
    workbook = Workbook()
    worksheet = workbook.active
    for row in rows:
        worksheet.append(row)
    workbook.save(path)
    workbook.close()
    return path
