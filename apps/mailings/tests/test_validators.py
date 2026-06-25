import pytest

from apps.mailings.validators import (
    RowValidationError,
    ValidatedRow,
    validate_mailing_row,
)


def valid_row(**overrides: object) -> dict[str, object]:
    row: dict[str, object] = {
        "external_id": "mailing-1",
        "user_id": "42",
        "email": "user@example.com",
        "subject": "Welcome",
        "message": "Hello",
    }
    row.update(overrides)
    return row


def test_validate_mailing_row_returns_validated_row() -> None:
    result = validate_mailing_row(valid_row())

    assert result == ValidatedRow(
        external_id="mailing-1",
        user_id=42,
        email="user@example.com",
        subject="Welcome",
        message="Hello",
    )


def test_validate_mailing_row_trims_string_values() -> None:
    result = validate_mailing_row(
        valid_row(
            external_id=" mailing-1 ",
            email=" user@example.com ",
            subject=" Welcome ",
            message=" Hello ",
        )
    )

    assert result.external_id == "mailing-1"
    assert result.email == "user@example.com"
    assert result.subject == "Welcome"
    assert result.message == "Hello"


@pytest.mark.parametrize(
    ("field_name", "value"),
    [
        ("external_id", None),
        ("external_id", ""),
        ("external_id", "   "),
        ("user_id", None),
        ("user_id", ""),
        ("user_id", "   "),
        ("email", None),
        ("email", ""),
        ("email", "   "),
        ("subject", None),
        ("subject", ""),
        ("subject", "   "),
        ("message", None),
        ("message", ""),
        ("message", "   "),
    ],
)
def test_validate_mailing_row_rejects_required_empty_values(
    field_name: str,
    value: object,
) -> None:
    with pytest.raises(RowValidationError, match=f"{field_name} is required"):
        validate_mailing_row(valid_row(**{field_name: value}))


@pytest.mark.parametrize("value", ["abc", "12.5", object()])
def test_validate_mailing_row_rejects_invalid_user_id(value: object) -> None:
    with pytest.raises(RowValidationError, match="user_id must be an integer"):
        validate_mailing_row(valid_row(user_id=value))


def test_validate_mailing_row_accepts_integer_user_id() -> None:
    result = validate_mailing_row(valid_row(user_id=42))

    assert result.user_id == 42


@pytest.mark.parametrize("email", ["invalid", "user@", "@example.com"])
def test_validate_mailing_row_rejects_invalid_email(email: str) -> None:
    with pytest.raises(
        RowValidationError,
        match="email must be a valid email address",
    ):
        validate_mailing_row(valid_row(email=email))
