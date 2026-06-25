from pathlib import Path

from django.db import IntegrityError, transaction
from django.utils import timezone

from apps.mailings.email_sender import EmailSender
from apps.mailings.exceptions import CriticalImportError
from apps.mailings.models import ImportRun, MailingMessage
from apps.mailings.results import ImportResult, RowImportError
from apps.mailings.validators import (
    RowValidationError,
    ValidatedRow,
    validate_mailing_row,
)
from apps.mailings.xlsx_reader import XlsxMailingReader


class MailingImportService:
    def __init__(
        self,
        sender: EmailSender | None = None,
        max_reported_errors: int = 10,
    ) -> None:
        self.sender = sender or EmailSender()
        self.max_reported_errors = max_reported_errors

    def import_file(self, file_path: str | Path) -> ImportResult:
        path = Path(file_path)
        self._validate_file_path(path)

        import_run = ImportRun.objects.create(file_name=path.name)
        row_errors: list[RowImportError] = []
        processed_rows = 0
        created = 0
        skipped = 0
        errors = 0

        try:
            with XlsxMailingReader(path) as reader:
                for row_number, row_data in reader.iter_rows():
                    processed_rows += 1

                    try:
                        validated_row = validate_mailing_row(row_data)
                    except RowValidationError as exc:
                        errors += 1
                        self._append_row_error(row_errors, row_number, str(exc))
                        continue

                    message = self._create_message(validated_row)
                    if message is None:
                        skipped += 1
                        continue

                    created += 1
                    try:
                        self.sender.send(message)
                    except Exception as exc:
                        errors += 1
                        error_message = str(exc)
                        message.status = MailingMessage.Status.FAILED
                        message.error_message = error_message
                        message.save(
                            update_fields=["status", "error_message", "updated_at"]
                        )
                        self._append_row_error(row_errors, row_number, error_message)
                        continue

                    message.status = MailingMessage.Status.SENT
                    message.sent_at = timezone.now()
                    message.save(update_fields=["status", "sent_at", "updated_at"])

        except CriticalImportError as exc:
            self._finish_import_run(
                import_run=import_run,
                status=ImportRun.Status.FAILED,
                processed_rows=processed_rows,
                created=created,
                skipped=skipped,
                errors=errors,
                error_message=str(exc),
            )
            raise
        else:
            self._finish_import_run(
                import_run=import_run,
                status=ImportRun.Status.COMPLETED,
                processed_rows=processed_rows,
                created=created,
                skipped=skipped,
                errors=errors,
            )

        return ImportResult(
            processed_rows=processed_rows,
            created=created,
            skipped=skipped,
            errors=errors,
            row_errors=row_errors,
        )

    def _validate_file_path(self, path: Path) -> None:
        if not path.exists():
            raise CriticalImportError(f"File not found: {path}")
        if path.suffix.lower() != ".xlsx":
            raise CriticalImportError("File must have .xlsx extension")

    def _create_message(self, row: ValidatedRow) -> MailingMessage | None:
        if MailingMessage.objects.filter(external_id=row.external_id).exists():
            return None

        try:
            with transaction.atomic():
                return MailingMessage.objects.create(
                    external_id=row.external_id,
                    user_id=row.user_id,
                    email=row.email,
                    subject=row.subject,
                    message=row.message,
                )
        except IntegrityError:
            return None

    def _append_row_error(
        self,
        row_errors: list[RowImportError],
        row_number: int,
        message: str,
    ) -> None:
        if len(row_errors) < self.max_reported_errors:
            row_errors.append(RowImportError(row_number=row_number, message=message))

    def _finish_import_run(
        self,
        import_run: ImportRun,
        status: ImportRun.Status,
        processed_rows: int,
        created: int,
        skipped: int,
        errors: int,
        error_message: str = "",
    ) -> None:
        import_run.status = status
        import_run.finished_at = timezone.now()
        import_run.processed_rows = processed_rows
        import_run.created_count = created
        import_run.skipped_count = skipped
        import_run.error_count = errors
        import_run.error_message = error_message
        import_run.save(
            update_fields=[
                "status",
                "finished_at",
                "processed_rows",
                "created_count",
                "skipped_count",
                "error_count",
                "error_message",
            ]
        )
