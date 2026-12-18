def test_create_room(client, admin_headers):
    response = client.post(
        "/rooms",
        json={"name": "Conference Room A", "location": "Library", "capacity": 10},
        headers=admin_headers,
    )
    assert response.status_code == 201
    assert response.json()["name"] == "Conference Room A"
    assert response.json()["location"] == "Library"
    assert response.json()["capacity"] == 10
    assert response.json()["is_active"] is True


def test_get_missing_room_returns_404(client):
    missing_room_id = 99999
    response = client.get(f"/rooms/{missing_room_id}")
    assert response.status_code == 404
    assert response.json()["error"] == f"Room {missing_room_id} NOT FOUND"


def test_create_duplicate_room_returns_409(client, admin_headers):
    first_response = client.post(
        "/rooms",
        json={"name": "Conference Room A", "location": "Library", "capacity": 10},
        headers=admin_headers,
    )
    assert first_response.status_code == 201

    duplicate_response = client.post(
        "/rooms",
        json={"name": "Conference Room A", "location": "Library", "capacity": 10},
        headers=admin_headers,
    )
    assert duplicate_response.status_code == 409
    assert duplicate_response.json()["error"] == (
        "Room name already exists. Please use unique room name"
    )


def test_student_cannot_create_room(client, booking_data):
    response = client.post(
        "/rooms",
        json={"name": "ENG bldg", "location": "Library", "capacity": 10},
        headers=booking_data["headers"],
    )
    assert response.status_code == 403
    assert response.json()["error"] == "Admin rights required"
