import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

from app.core.config import settings
from app.db.session import get_db
from app.main import app
from app.models.user import User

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
        conn.execute(text("TRUNCATE bookings, rooms, users RESTART IDENTITY"))
    app.dependency_overrides.clear()


@pytest.fixture
def booking_data(client):
    db = TestSessionLocal()
    user = User(
        full_name="Snehil", email="test_email@gmail.com", hashed_password="password123"
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    user_id = user.id
    db.close()

    response = client.post(
        "/rooms",
        json={"name": "Conference Room A", "location": "Library", "capacity": 10},
    )
    room = response.json()
    assert response.status_code == 201
    return {"user_id": user_id, "room_id": room["id"]}
