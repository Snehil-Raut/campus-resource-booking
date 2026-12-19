from sqlalchemy.orm import Session

from app.models.notification import Notification


def create_notification_service(
    booking_id: int, notification_type: str, db: Session
) -> None:
    notification = Notification(
        booking_id=booking_id,
        type=notification_type,
    )
    db.add(notification)
