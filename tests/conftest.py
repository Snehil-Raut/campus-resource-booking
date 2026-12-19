import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

from app.core.config import settings
from app.db.session import get_db
from app.main import app

TEST_DATABASE_URL = f"postgresql+psycopg://{settings.db_user}:{settings.db_password}@{settings.db_host}:{settings.db_port}/campus_booking_test"

test_engine = create_engine(TEST_DATABASE_URL)

TestSessionLocal = sessionmaker(autoflush=False, bind=test_engine)


def get_test_db():
    db = TestSessionLocal()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture
def client():
    app.dependency_overrides[get_db] = get_test_db

    with TestClient(app) as c:
        yield c

    with test_engine.begin() as conn:
        conn.execute(
            text(
                "TRUNCATE bookings, rooms, users, audit_logs, notifications "
                "RESTART IDENTITY"
            )
        )
    app.dependency_overrides.clear()


@pytest.fixture
def booking_data(client, admin_headers):
    # sign-in via API
    user_body = {
        "full_name": "Test student",
        "email": "test@email.com",
        "password": "password123",
    }

    client.post("/auth/register", json=user_body)

    # log in - get the tokken -- data as login in form
    login = client.post(
        "/auth/login",
        data={"username": user_body["email"], "password": user_body["password"]},
    )
    token = login.json()["access_token"]

    # token in headers
    headers = {"Authorization": f"Bearer {token}"}
    response = client.post(
        "/rooms",
        headers=admin_headers,
        json={"name": "Conference Room A", "location": "Library", "capacity": 10},
    )
    room = response.json()
    assert response.status_code == 201
    return {"room_id": room["id"], "headers": headers}


@pytest.fixture
def other_user_header(client):
    user_body = {
        "full_name": "Other student",
        "email": "other_test@email.com",
        "password": "password1234",
    }

    client.post("/auth/register", json=user_body)

    # log in - get the tokken -- data as login in form
    login = client.post(
        "/auth/login",
        data={"username": user_body["email"], "password": user_body["password"]},
    )
    token = login.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    return headers


# giving booking_data admin header - to make changes to bookings
@pytest.fixture
def admin_headers(client):
    user_body = {
        "full_name": "Admin User",
        "email": "admin@email.com",
        "password": "password1234",
    }

    client.post("/auth/register", json=user_body)

    # Every user starts with default student,
    # so with this promote to admin directly in the DB
    with test_engine.begin() as conn:
        conn.execute(
            text("UPDATE users SET role='admin' WHERE email = :email"),
            {"email": user_body["email"]},
        )

    # log in - get the tokken -- data as login in form
    login = client.post(
        "/auth/login",
        data={"username": user_body["email"], "password": user_body["password"]},
    )
    token = login.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    return headers
