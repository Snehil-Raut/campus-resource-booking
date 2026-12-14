from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.exceptions import BusinessRuleError, ConflictError, NotFoundError
from app.models.booking import Booking
from app.models.user import User
from app.schemas.booking import BookingCreate, BookingStatus
from app.services.room_service import get_room_or_404


def create_booking_service(new_booking: BookingCreate, db: Session) -> Booking:

    # first check if room is exists
    room = get_room_or_404(new_booking.room_id, db)

    # check the status
    if not room.is_active:
        raise BusinessRuleError("Room is not available for booking")

    # check if user is present
    user = db.get(User, new_booking.user_id)
    if user is None:
        raise NotFoundError(f"User with id: {new_booking.user_id} not found")

    if not user.is_active:
        raise BusinessRuleError("User account is inactive to book the room.")

    # Only future booking allowed
    now = datetime.now(timezone.utc)

    if new_booking.start_time <= now:
        raise BusinessRuleError("Booking must be in the future")

    # Extract the data and save to Db
    data = new_booking.model_dump()
    booking = Booking(**data)
    db.add(booking)
    try:
        db.commit()
    except IntegrityError as e:
        db.rollback()
        raise ConflictError("Room already booked for this time") from e

    db.refresh(booking)

    return booking


def get_all_bookings_service(db: Session, limit: int = 10) -> list[Booking]:

    statement = select(Booking)

    statement = statement.order_by(Booking.id).limit(limit)
    return db.scalars(statement).all()


def get_booking_or_404(booking_id: int, db: Session) -> Booking:
    statement = select(Booking).where(Booking.id == booking_id)
    booking = db.execute(statement).scalar_one_or_none()
    if booking is None:
        raise NotFoundError(f"Booking id: {booking_id} NOT FOUND")

    return booking


def cancel_booking_service(booking_id: int, db: Session) -> Booking:
    booking = get_booking_or_404(booking_id, db)

    # Prevent redundant cancellations
    if booking.status == BookingStatus.CANCELLED:
        raise BusinessRuleError(f"Booking is already cancelled for ID: {booking_id}")

    # update the booking status
    booking.status = BookingStatus.CANCELLED
    db.commit()
    db.refresh(booking)
    return booking
