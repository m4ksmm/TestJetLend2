from io import StringIO
from pathlib import Path

import pytest
from django.core.management import call_command
from django.core.management.base import CommandError
from openpyxl import load_workbook
from pytest_mock import MockerFixture

from apps.mailings.models import MailingMessage
from apps.mailings.tests.helpers import XlsxFactory


@pytest.mark.django_db
def test_import_mailings_outputs_statistics(
    tmp_path: Path,
    mocker: MockerFixture,
    create_xlsx: XlsxFactory,
    mailing_headers: tuple[str, ...],
) -> None:
    file_path = create_xlsx(
        tmp_path / "mailings.xlsx",
        [
            mailing_headers,
            ("mailing-1", "1", "one@example.com", "Subject 1", "Message 1"),
            ("mailing-2", "bad-user-id", "two@example.com", "Subject 2", "Message 2"),
        ],
    )
    mocker.patch("apps.mailings.email_sender.sleep")
    out = StringIO()

    call_command("import_mailings", file_path, stdout=out)

    output = out.getvalue()
    assert "processed rows: 2" in output
    assert "created: 1" in output
    assert "skipped: 0" in output
    assert "errors: 1" in output
    assert "row 3: user_id must be an integer" in output
    assert MailingMessage.objects.count() == 1


def test_import_mailings_raises_command_error_for_missing_file(tmp_path: Path) -> None:
    with pytest.raises(CommandError, match="File not found"):
        call_command("import_mailings", tmp_path / "missing.xlsx")


def test_import_mailings_raises_command_error_for_wrong_extension(
    tmp_path: Path,
) -> None:
    file_path = tmp_path / "mailings.csv"
    file_path.write_text("not xlsx")

    with pytest.raises(CommandError, match="File must have .xlsx extension"):
        call_command("import_mailings", file_path)


@pytest.mark.django_db
def test_import_mailings_raises_command_error_for_missing_headers(
    tmp_path: Path,
    create_xlsx: XlsxFactory,
) -> None:
    file_path = create_xlsx(
        tmp_path / "mailings.xlsx",
        [
            ("external_id", "email", "subject", "message"),
            ("mailing-1", "one@example.com", "Subject 1", "Message 1"),
        ],
    )

    with pytest.raises(CommandError, match="Missing required headers: user_id"):
        call_command("import_mailings", file_path)


def test_generate_sample_xlsx_creates_file_with_required_headers(
    tmp_path: Path,
    mailing_headers: tuple[str, ...],
) -> None:
    file_path = tmp_path / "samples" / "mailings.xlsx"
    out = StringIO()

    call_command("generate_sample_xlsx", file_path, stdout=out)

    assert file_path.exists()
    assert f"Sample XLSX file created: {file_path}" in out.getvalue()

    workbook = load_workbook(file_path, read_only=True, data_only=True)
    try:
        worksheet = workbook.active
        rows = worksheet.iter_rows(values_only=True)

        assert next(rows) == mailing_headers
        assert next(rows)[0] == "sample-1"
        assert next(rows)[0] == "sample-2"
    finally:
        workbook.close()
