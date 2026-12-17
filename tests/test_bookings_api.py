from datetime import datetime, timedelta, timezone


def test_create_booking(client, booking_data):
    body = {
        "room_id": booking_data["room_id"],
        "start_time": "2030-01-15T10:00:00+00:00",
        "end_time": "2030-01-15T11:00:00+00:00",
    }

    response = client.post("/bookings", json=body, headers=booking_data["headers"])
    assert response.status_code == 201
    assert response.json()["status"] == "confirmed"


def test_overlap_bookings_rejected(client, booking_data):

    # body 1 - states normal booking
    body = {
        "room_id": booking_data["room_id"],
        "start_time": "2030-01-15T10:00:00+00:00",
        "end_time": "2030-01-15T11:00:00+00:00",
    }

    response = client.post("/bookings", json=body, headers=booking_data["headers"])
    assert response.status_code == 201

    # body 2 - states overlap booking
    body2 = {
        "room_id": booking_data["room_id"],
        "start_time": "2030-01-15T10:30:00+00:00",
        "end_time": "2030-01-15T11:30:00+00:00",
    }

    overlap_response = client.post(
        "/bookings", json=body2, headers=booking_data["headers"]
    )
    assert overlap_response.status_code == 409
    assert overlap_response.json()["error"] == "Room already booked for this time"


def test_back_to_back_booking_allowed(client, booking_data):

    # body 1 - normal 10 to 11 booking
    body = {
        "room_id": booking_data["room_id"],
        "start_time": "2030-01-15T10:00:00+00:00",
        "end_time": "2030-01-15T11:00:00+00:00",
    }

    response = client.post("/bookings", json=body, headers=booking_data["headers"])
    assert response.status_code == 201

    # body 2 - Exact next booking at 11 allowed
    body2 = {
        "room_id": booking_data["room_id"],
        "start_time": "2030-01-15T11:00:00+00:00",
        "end_time": "2030-01-15T11:30:00+00:00",
    }

    back_to_back_response = client.post(
        "/bookings", json=body2, headers=booking_data["headers"]
    )
    assert back_to_back_response.status_code == 201
    assert back_to_back_response.json()["status"] == "confirmed"


def test_booking_missing_room_returns_404(client, booking_data):
    body = {
        "room_id": 999,
        "start_time": "2030-01-15T10:00:00+00:00",
        "end_time": "2030-01-15T11:00:00+00:00",
    }
    response = client.post("/bookings", json=body, headers=booking_data["headers"])
    assert response.status_code == 404
    assert response.json()["error"] == f"Room {body['room_id']} NOT FOUND"


def test_booking_in_past_returns_400(client, booking_data):
    past_time = (datetime.now(timezone.utc) - timedelta(hours=1)).isoformat()
    body = {
        "room_id": booking_data["room_id"],
        "start_time": past_time,
        "end_time": "2030-01-15T11:00:00+00:00",
    }
    response = client.post("/bookings", json=body, headers=booking_data["headers"])
    assert response.status_code == 400
    assert response.json()["error"] == "Booking must be in the future"


def test_cancel_twice_returns_400(client, booking_data):
    body = {
        "room_id": booking_data["room_id"],
        "start_time": "2030-01-15T10:00:00+00:00",
        "end_time": "2030-01-15T11:00:00+00:00",
    }
    response = client.post("/bookings", json=body, headers=booking_data["headers"])
    booking_id = response.json()["id"]
    new_response = client.patch(
        f"/bookings/{booking_id}/cancel", headers=booking_data["headers"]
    )
    assert new_response.status_code == 200
    assert new_response.json()["status"] == "cancelled"

    # cancel again with rejection 400
    second_response = client.patch(
        f"/bookings/{booking_id}/cancel", headers=booking_data["headers"]
    )
    assert second_response.status_code == 400
    assert (
        second_response.json()["error"]
        == f"Booking is already cancelled for ID: {booking_id}"
    )


def test_cancel_then_rebook_same_slot(client, booking_data):
    body = {
        "room_id": booking_data["room_id"],
        "start_time": "2030-01-15T10:00:00+00:00",
        "end_time": "2030-01-15T11:00:00+00:00",
    }
    response = client.post("/bookings", json=body, headers=booking_data["headers"])
    booking_id = response.json()["id"]
    new_response = client.patch(
        f"/bookings/{booking_id}/cancel", headers=booking_data["headers"]
    )
    assert new_response.status_code == 200
    assert new_response.json()["status"] == "cancelled"

    # Rebook the cancelled slot
    second_response = client.post(
        "/bookings", json=body, headers=booking_data["headers"]
    )
    assert second_response.status_code == 201
    assert second_response.json()["status"] == "confirmed"


def test_student_cannot_cancel_other_users_booking(
    client, booking_data, other_user_header
):
    body = {
        "room_id": booking_data["room_id"],
        "start_time": "2030-01-15T10:00:00+00:00",
        "end_time": "2030-01-15T11:00:00+00:00",
    }
    response = client.post("/bookings", json=body, headers=booking_data["headers"])
    assert response.status_code == 201
    booking_id = response.json()["id"]

    # Different user will try to cancel the booking
    new_response = client.patch(
        f"/bookings/{booking_id}/cancel", headers=other_user_header
    )
    assert new_response.status_code == 403
    assert new_response.json()["error"] == "You do not have access for bookings"
