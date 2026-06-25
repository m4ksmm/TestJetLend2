from pathlib import Path
from unittest.mock import Mock

import pytest
from pytest_mock import MockerFixture

from apps.mailings.models import ImportRun, MailingMessage
from apps.mailings.services import (
    CriticalImportError,
    EmailSender,
    MailingImportService,
)
from apps.mailings.tests.helpers import XlsxFactory


def test_email_sender_simulates_sending_with_delay(mocker: MockerFixture) -> None:
    randint_mock = mocker.patch("apps.mailings.email_sender.randint", return_value=7)
    sleep_mock = mocker.patch("apps.mailings.email_sender.sleep")
    message = MailingMessage(
        external_id="mailing-1",
        user_id=1,
        email="user@example.com",
        subject="Subject",
        message="Message",
    )

    EmailSender().send(message)

    randint_mock.assert_called_once_with(5, 20)
    sleep_mock.assert_called_once_with(7)


@pytest.mark.django_db
def test_import_file_creates_messages_and_sends_emails(
    tmp_path: Path,
    create_xlsx: XlsxFactory,
    mailing_headers: tuple[str, ...],
) -> None:
    file_path = create_xlsx(
        tmp_path / "mailings.xlsx",
        [
            mailing_headers,
            ("mailing-1", "1", "one@example.com", "Subject 1", "Message 1"),
            ("mailing-2", 2, "two@example.com", "Subject 2", "Message 2"),
        ],
    )
    sender = Mock()

    result = MailingImportService(sender=sender).import_file(file_path)

    assert result.processed_rows == 2
    assert result.created == 2
    assert result.skipped == 0
    assert result.errors == 0
    assert result.row_errors == []
    assert MailingMessage.objects.count() == 2
    assert MailingMessage.objects.filter(status=MailingMessage.Status.SENT).count() == 2
    assert sender.send.call_count == 2

    import_run = ImportRun.objects.get()
    assert import_run.status == ImportRun.Status.COMPLETED
    assert import_run.processed_rows == 2
    assert import_run.created_count == 2
    assert import_run.skipped_count == 0
    assert import_run.error_count == 0
    assert import_run.finished_at is not None


@pytest.mark.django_db
def test_import_file_skips_existing_external_id(
    tmp_path: Path,
    create_xlsx: XlsxFactory,
    mailing_headers: tuple[str, ...],
) -> None:
    MailingMessage.objects.create(
        external_id="mailing-1",
        user_id=1,
        email="existing@example.com",
        subject="Existing",
        message="Existing",
        status=MailingMessage.Status.SENT,
    )
    file_path = create_xlsx(
        tmp_path / "mailings.xlsx",
        [
            mailing_headers,
            ("mailing-1", "1", "one@example.com", "Subject 1", "Message 1"),
            ("mailing-2", "2", "two@example.com", "Subject 2", "Message 2"),
        ],
    )
    sender = Mock()

    result = MailingImportService(sender=sender).import_file(file_path)

    assert result.processed_rows == 2
    assert result.created == 1
    assert result.skipped == 1
    assert result.errors == 0
    assert MailingMessage.objects.count() == 2
    sender.send.assert_called_once()


@pytest.mark.django_db
def test_import_file_does_not_stop_on_invalid_rows(
    tmp_path: Path,
    create_xlsx: XlsxFactory,
    mailing_headers: tuple[str, ...],
) -> None:
    file_path = create_xlsx(
        tmp_path / "mailings.xlsx",
        [
            mailing_headers,
            ("mailing-1", "bad-user-id", "one@example.com", "Subject 1", "Message 1"),
            ("mailing-2", "2", "two@example.com", "Subject 2", "Message 2"),
        ],
    )
    sender = Mock()

    result = MailingImportService(sender=sender).import_file(file_path)

    assert result.processed_rows == 2
    assert result.created == 1
    assert result.skipped == 0
    assert result.errors == 1
    assert result.row_errors[0].row_number == 2
    assert result.row_errors[0].message == "user_id must be an integer"
    assert MailingMessage.objects.count() == 1
    sender.send.assert_called_once()


def test_import_file_requires_existing_file(tmp_path: Path) -> None:
    service = MailingImportService(sender=Mock())

    with pytest.raises(CriticalImportError, match="File not found"):
        service.import_file(tmp_path / "missing.xlsx")


def test_import_file_requires_xlsx_extension(tmp_path: Path) -> None:
    file_path = tmp_path / "mailings.csv"
    file_path.write_text("not xlsx")

    with pytest.raises(CriticalImportError, match="File must have .xlsx extension"):
        MailingImportService(sender=Mock()).import_file(file_path)


@pytest.mark.django_db
def test_import_file_requires_headers(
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

    with pytest.raises(CriticalImportError, match="Missing required headers: user_id"):
        MailingImportService(sender=Mock()).import_file(file_path)

    import_run = ImportRun.objects.get()
    assert import_run.status == ImportRun.Status.FAILED
    assert import_run.error_message == "Missing required headers: user_id"


@pytest.mark.django_db
def test_import_file_reports_sender_errors(
    tmp_path: Path,
    create_xlsx: XlsxFactory,
    mailing_headers: tuple[str, ...],
) -> None:
    file_path = create_xlsx(
        tmp_path / "mailings.xlsx",
        [
            mailing_headers,
            ("mailing-1", "1", "one@example.com", "Subject 1", "Message 1"),
        ],
    )
    sender = Mock()
    sender.send.side_effect = RuntimeError("send failed")

    result = MailingImportService(sender=sender).import_file(file_path)

    assert result.processed_rows == 1
    assert result.created == 1
    assert result.errors == 1
    assert result.row_errors[0].message == "send failed"

    message = MailingMessage.objects.get()
    assert message.status == MailingMessage.Status.FAILED
    assert message.error_message == "send failed"
