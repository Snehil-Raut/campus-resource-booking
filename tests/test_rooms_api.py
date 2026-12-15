def test_create_room(client):
    response = client.post(
        "/rooms",
        json={"name": "Conference Room A", "location": "Library", "capacity": 10},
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


def test_create_duplicate_room_returns_409(client):
    first_response = client.post(
        "/rooms",
        json={"name": "Conference Room A", "location": "Library", "capacity": 10},
    )
    assert first_response.status_code == 201

    duplicate_response = client.post(
        "/rooms",
        json={"name": "Conference Room A", "location": "Library", "capacity": 10},
    )
    assert duplicate_response.status_code == 409
    assert duplicate_response.json()["error"] == (
        "Room name already exists. Please use unique room name"
    )
