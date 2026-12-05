"""Minimal SMTP email sender.

Swap the transport for a provider SDK (SES, SendGrid, ...) without touching the
callers, which only depend on ``send_email``.
"""
import logging
import smtplib
from email.message import EmailMessage

from app.core.config import settings

logger = logging.getLogger(__name__)


def send_email(*, to: str, subject: str, body: str) -> None:
    message = EmailMessage()
    message["From"] = f"{settings.EMAILS_FROM_NAME} <{settings.EMAILS_FROM_EMAIL}>"
    message["To"] = to
    message["Subject"] = subject
    message.set_content(body)

    host = getattr(settings, "SMTP_HOST", None)
    if not host:
        # No SMTP configured (typical in development): log instead of sending.
        logger.info("Email to %s | %s\n%s", to, subject, body)
        return

    with smtplib.SMTP(host, getattr(settings, "SMTP_PORT", 587)) as server:
        server.starttls()
        user = getattr(settings, "SMTP_USER", "")
        password = getattr(settings, "SMTP_PASSWORD", "")
        if user:
            server.login(user, password)
        server.send_message(message)
