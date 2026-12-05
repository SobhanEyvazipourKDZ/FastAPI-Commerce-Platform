"""Order-related background tasks."""
from app.tasks.celery_app import celery_app
from app.utils.email import send_email


@celery_app.task(name="orders.send_confirmation", bind=True, max_retries=3)
def send_order_confirmation(self, *, email: str, order_id: int, total: str) -> None:
    """Notify a customer that their order was placed."""
    send_email(
        to=email,
        subject=f"Order #{order_id} confirmed",
        body=(
            f"Thanks for your order!\n\n"
            f"Order number: {order_id}\n"
            f"Total charged: {total}\n\n"
            f"We'll email you again when it ships."
        ),
    )


@celery_app.task(name="orders.notify_status_change", bind=True, max_retries=3)
def notify_status_change(self, *, email: str, order_id: int, status: str) -> None:
    """Notify a customer that their order status changed."""
    send_email(
        to=email,
        subject=f"Order #{order_id} update",
        body=f"Your order #{order_id} is now: {status}.",
    )
