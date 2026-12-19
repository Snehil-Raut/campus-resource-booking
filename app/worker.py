import logging
import time
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.logging_config import setup_logging
from app.db.session import SessionLocal
from app.models.booking import Booking  # noqa: F401
from app.models.notification import Notification
from app.models.room import Room  # noqa: F401
from app.models.user import User  # noqa: F401

logger = logging.getLogger(__name__)

MAX_ATTEMPTS = 3

def send_notification(notification: Notification) -> None:
    logger.info(
        "Sending %s for booking %s", notification.type, notification.booking_id
    )
    

def process_pending_notifications(db: Session) -> None:
    statement = select(Notification).where(Notification.status == "pending")
    statement = statement.order_by(Notification.id).limit(10)
    notifications = db.scalars(statement).all()

    for notification in notifications:
        notification.attempts += 1
        try:
            send_notification(notification)
            notification.status = "sent"
            notification.sent_at = datetime.now(timezone.utc)
        except Exception:
            logger.exception("Sending Failed")
            if notification.attempts >= MAX_ATTEMPTS:
                notification.status = "failed"
        db.commit()


def run_worker() -> None:
    setup_logging()
    while True:
        db = SessionLocal()
        try:
            process_pending_notifications(db)
        finally:
            db.close()
        time.sleep(5)


if __name__ == "__main__":
    run_worker()
