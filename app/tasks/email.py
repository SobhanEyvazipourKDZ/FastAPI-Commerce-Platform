"""Transactional email tasks."""
from app.tasks.celery_app import celery_app
from app.utils.email import send_email


@celery_app.task(
    name="email.send",
    bind=True,
    autoretry_for=(Exception,),
    retry_backoff=True,
    max_retries=3,
)
def send_email_task(self, *, to: str, subject: str, body: str) -> None:
    send_email(to=to, subject=subject, body=body)
