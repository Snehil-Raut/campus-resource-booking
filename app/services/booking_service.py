from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.exceptions import (
    BusinessRuleError,
    ConflictError,
    ForbiddenError,
    NotFoundError,
)
from app.models.booking import Booking
from app.models.user import User
from app.schemas.booking import BookingCreate, BookingStatus
from app.services.audit_service import create_auditlog_service
from app.services.notification_service import create_notification_service
from app.services.room_service import get_room_or_404


def check_booking_access(booking: Booking, current_user: User) -> None:
    if (booking.user_id != current_user.id) and (current_user.role != "admin"):
        raise ForbiddenError("You do not have access for bookings")


def create_booking_service(
    new_booking: BookingCreate, current_user: User, db: Session
) -> Booking:

    # first check if room is exists
    room = get_room_or_404(new_booking.room_id, db)

    # check the status
    if not room.is_active:
        raise BusinessRuleError("Room is not available for booking")

    # Only future booking allowed
    now = datetime.now(timezone.utc)

    if new_booking.start_time <= now:
        raise BusinessRuleError("Booking must be in the future")

    # Extract the data and save to Db
    data = new_booking.model_dump()
    booking = Booking(**data, user_id=current_user.id)
    db.add(booking)
    try:
        db.flush()

        create_auditlog_service(
            current_user, "booking.created", "booking", booking.id, db
        )

        create_notification_service(booking.id, "booking.confirmed", db)

        db.commit()
    except IntegrityError as e:
        db.rollback()
        raise ConflictError("Room already booked for this time") from e

    db.refresh(booking)

    return booking


def get_all_bookings_service(
    current_user: User, db: Session, limit: int = 10
) -> list[Booking]:

    statement = select(Booking)
    if current_user.role != "admin":
        statement = statement.where(Booking.user_id == current_user.id)

    statement = statement.order_by(Booking.id).limit(limit)
    return db.scalars(statement).all()


def get_booking_or_404(booking_id: int, current_user: User, db: Session) -> Booking:
    statement = select(Booking).where(Booking.id == booking_id)
    booking = db.execute(statement).scalar_one_or_none()

    if booking is None:
        raise NotFoundError(f"Booking id: {booking_id} NOT FOUND")

    check_booking_access(booking, current_user)
    return booking


def cancel_booking_service(booking_id: int, current_user: User, db: Session) -> Booking:
    booking = get_booking_or_404(booking_id, current_user, db)

    # Prevent redundant cancellations
    if booking.status == BookingStatus.CANCELLED:
        raise BusinessRuleError(f"Booking is already cancelled for ID: {booking_id}")

    # update the booking status
    booking.status = BookingStatus.CANCELLED
    create_auditlog_service(
        current_user, "booking.cancelled", "booking", booking.id, db
    )

    create_notification_service(booking.id, "booking.cancelled", db)

    db.commit()
    db.refresh(booking)
    return booking
