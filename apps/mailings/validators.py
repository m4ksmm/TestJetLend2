from dataclasses import dataclass
from typing import Any

from django.core.exceptions import ValidationError
from django.core.validators import validate_email


class RowValidationError(ValueError):
    pass


@dataclass(frozen=True)
class ValidatedRow:
    external_id: str
    user_id: int
    email: str
    subject: str
    message: str


def validate_mailing_row(row_data: dict[str, Any]) -> ValidatedRow:
    external_id = _required_string(row_data, "external_id")
    user_id = _required_int(row_data, "user_id")
    email = _required_string(row_data, "email")
    subject = _required_string(row_data, "subject")
    message = _required_string(row_data, "message")

    try:
        validate_email(email)
    except ValidationError as exc:
        raise RowValidationError("email must be a valid email address") from exc

    return ValidatedRow(
        external_id=external_id,
        user_id=user_id,
        email=email,
        subject=subject,
        message=message,
    )


def _required_string(row_data: dict[str, Any], field_name: str) -> str:
    value = row_data.get(field_name)
    if value is None:
        raise RowValidationError(f"{field_name} is required")

    normalized = str(value).strip()
    if not normalized:
        raise RowValidationError(f"{field_name} is required")

    return normalized


def _required_int(row_data: dict[str, Any], field_name: str) -> int:
    value = row_data.get(field_name)
    if value is None:
        raise RowValidationError(f"{field_name} is required")

    if isinstance(value, str) and not value.strip():
        raise RowValidationError(f"{field_name} is required")

    try:
        return int(value)
    except (TypeError, ValueError) as exc:
        raise RowValidationError(f"{field_name} must be an integer") from exc
