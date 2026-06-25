import pytest

from apps.mailings.tests.helpers import XlsxFactory, create_xlsx_file


@pytest.fixture
def create_xlsx() -> XlsxFactory:
    return create_xlsx_file


@pytest.fixture
def mailing_headers() -> tuple[str, ...]:
    return ("external_id", "user_id", "email", "subject", "message")
