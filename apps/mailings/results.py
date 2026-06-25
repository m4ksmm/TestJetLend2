from dataclasses import dataclass, field


@dataclass(frozen=True)
class RowImportError:
    row_number: int
    message: str


@dataclass(frozen=True)
class ImportResult:
    processed_rows: int = 0
    created: int = 0
    skipped: int = 0
    errors: int = 0
    row_errors: list[RowImportError] = field(default_factory=list)
