import logging
from random import randint
from time import sleep

from apps.mailings.models import MailingMessage

logger = logging.getLogger(__name__)


class EmailSender:
    def send(self, message: MailingMessage) -> None:
        delay_seconds = randint(5, 20)
        logger.info(
            "Simulating email sending",
            extra={
                "mailing_message_id": message.pk,
                "external_id": message.external_id,
                "email": message.email,
                "delay_seconds": delay_seconds,
            },
        )
        sleep(delay_seconds)
