def test_register_user(client):
    body = {
        "full_name": "TestName",
        "email": "test@email.com",
        "password": "password123",
    }
    response = client.post("/auth/register", json=body)
    assert response.status_code == 201


def test_register_duplicate_email_returns_409(client):
    body = {
        "full_name": "TestName",
        "email": "test@email.com",
        "password": "password123",
    }
    first_response = client.post("/auth/register", json=body)
    assert first_response.status_code == 201

    # Register with same emial -- reject
    second_response = client.post("/auth/register", json=body)
    assert second_response.status_code == 409
    assert second_response.json()["error"] == "Email used is already registered"


def test_login_wrong_password_returns_401(client):
    body = {
        "full_name": "TestName",
        "email": "test@email.com",
        "password": "password123",
    }
    first_response = client.post("/auth/register", json=body)
    assert first_response.status_code == 201

    # login with wrong password
    body2 = {
        "username": "test@email.com",
        "password": "Wrongpassword",
    }
    second_response = client.post("/auth/login", data=body2)
    assert second_response.status_code == 401
    assert second_response.json()["error"] == "Invalid Creds"
