import pytest
from pydantic import ValidationError

from app.schemas.booking import BookingCreate


def test_valid_booking_is_accepted():
    booking = BookingCreate(
        user_id=1,
        room_id=1,
        start_time="2026-12-15T10:00:00+00:00",
        end_time="2026-12-15T12:00:00+00:00",
    )
    assert booking.room_id == 1
    assert booking.user_id == 1
    assert booking.start_time < booking.end_time


def test_end_equal_to_start_is_rejected():
    with pytest.raises(ValidationError) as error:
        BookingCreate(
            user_id=1,
            room_id=1,
            start_time="2026-12-15T11:00:00+00:00",
            end_time="2026-12-15T11:00:00+00:00",
        )
    assert "end_time must be after start_time" in str(error.value)


def test_end_before_start_is_rejected():
    with pytest.raises(ValidationError) as error:
        BookingCreate(
            user_id=1,
            room_id=1,
            start_time="2026-12-15T11:00:00+00:00",
            end_time="2026-12-15T10:00:00+00:00",
        )
    assert "end_time must be after start_time" in str(error.value)


def test_time_without_offset_is_rejected():
    with pytest.raises(ValidationError) as error:
        BookingCreate(
            user_id=1,
            room_id=1,
            start_time="2026-12-15T10:00:00",
            end_time="2026-12-15T11:00:00",
        )
    assert "Input should have timezone info" in str(error.value)
