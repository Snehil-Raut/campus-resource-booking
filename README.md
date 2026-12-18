# Campus Resource Booking System

[![CI](https://github.com/Snehil-Raut/campus-resource-booking/actions/workflows/ci.yml/badge.svg)](https://github.com/Snehil-Raut/campus-resource-booking/actions/workflows/ci.yml)

A backend API for booking campus study rooms. Students log in, reserve rooms and
cancel their own bookings. Admins manage the rooms. The database guarantees that
two confirmed bookings for the same room can never overlap, even when requests
arrive at the same moment.

> **Status:** In progress. The booking API, login, roles, audit logs, tests and
> CI are done. Background notifications come next.

## Highlights

- **Overlap prevention in the database.** A PostgreSQL exclusion constraint
  (`EXCLUDE USING gist` on `room_id` and a `tstzrange` of the booking time)
  rejects overlapping confirmed bookings. The API returns `409 Conflict`.
- **Safe under concurrency.** The rule is checked by the database inside each
  transaction, not by a "check, then insert" in Python, so two simultaneous
  requests for the same slot cannot both succeed.
- **Authorization in the backend.** The user's identity comes from a signed JWT,
  never from the request body. Students can only see and cancel their own
  bookings, and only admins can manage rooms.
- **Audit log in the same transaction.** Each logged action is committed together
  with its log entry, so one is never saved without the other.
- **Cancel, don't delete.** Cancelling sets the status to `cancelled` and keeps
  the history. The constraint only applies to confirmed bookings, so a
  cancelled slot becomes free again.
- **Back-to-back bookings allowed.** Time ranges are half-open (`[start, end)`),
  so 10:00–11:00 and 11:00–12:00 do not conflict.
- **Timezone-aware times.** Booking times must include a UTC offset and are
  stored as `TIMESTAMPTZ`.

## Implemented so far

- Room API: create, list, get one, and partial update (including disabling a room)
- Filtering rooms by location and minimum capacity, with a result limit
- Booking API: create, list, get one, and cancel
- Booking rules: the room exists and is active, the start time is in the future,
  and the end time is after the start time
- Registration and login, with Argon2 password hashing and expiring JWT access
  tokens
- Student and admin roles, plus ownership checks on bookings
- Audit logs for creating and cancelling bookings, and creating and updating rooms
- PostgreSQL with SQLAlchemy 2.0 models, foreign keys, indexes and check constraints
- Alembic migrations for every schema change
- Unit and API tests with Pytest, run against a separate PostgreSQL database
- GitHub Actions workflow that runs Ruff, the migrations and the tests
- Readiness check that confirms the database connection
- Request and response validation with Pydantic schemas
- Layered structure: routers handle HTTP, services hold the business rules,
  models describe the tables
- Configuration through environment variables, and logging

## Planned

- Background notifications
- React frontend
- Docker and cloud deployment

## API endpoints

| Method | Path | Access | Description |
|---|---|---|---|
| GET | `/health` | Public | Check that the API is running |
| GET | `/ready` | Public | Check that the database is reachable (`503` if not) |
| POST | `/auth/register` | Public | Create a student account (returns `201`, or `409` if the email is already registered) |
| POST | `/auth/login` | Public | Log in and get an access token |
| GET | `/rooms` | Public | List rooms. Optional query parameters: `location`, `min_capacity`, `limit` (1–100, default 10) |
| GET | `/rooms/{room_id}` | Public | Get one room |
| POST | `/rooms` | Admin | Create a room (returns `201`, or `409` if the name already exists) |
| PATCH | `/rooms/{room_id}` | Admin | Update only the fields sent, for example `{"is_active": false}` to disable a room |
| GET | `/bookings` | Logged in | List your own bookings, or all bookings for an admin. Optional query parameter: `limit` (1–100, default 10) |
| GET | `/bookings/{booking_id}` | Owner or admin | Get one booking |
| POST | `/bookings` | Logged in | Create a booking (returns `201`, or `409` if it overlaps a confirmed booking) |
| PATCH | `/bookings/{booking_id}/cancel` | Owner or admin | Cancel a booking (the status becomes `cancelled`) |
| GET | `/audit-logs` | Admin | List audit log entries, newest first. Optional query parameter: `limit` (1–100, default 10) |

Interactive documentation is available at http://127.0.0.1:8000/docs while the
server is running.

## Authentication

1. Register with `POST /auth/register`:

   ```json
   {
     "full_name": "Test Student",
     "email": "student@example.com",
     "password": "a-long-password"
   }
   ```

2. Log in with `POST /auth/login`. This endpoint takes form data, not JSON. Put
   the email in the `username` field.
3. Send the returned token with each protected request:

   ```text
   Authorization: Bearer <access_token>
   ```

In `/docs`, the **Authorize** button does steps 2 and 3 for you.

A missing or invalid token returns `401`. A valid token without permission for
the action returns `403`.

This diagram shows how the files work together, from login to a protected request:

![Flowchart of login and protected requests: the auth router and service issue a JWT, then get_current_user, require_admin and the ownership check control access to bookings, rooms and audit logs](docs/auth-flow.png)

Example booking request. The booking belongs to the logged-in user, so the body
has no user ID:

```json
{
  "room_id": 1,
  "start_time": "2030-01-15T10:00:00-08:00",
  "end_time": "2030-01-15T11:00:00-08:00"
}
```

### Creating an admin

New accounts are always students, and a `role` sent during registration is
ignored. To create an admin, register an account and then promote it in the
database:

```sql
UPDATE users SET role = 'admin' WHERE email = 'admin@example.com';
```

## Error format

Application errors use one JSON shape:

```json
{"error": "Room already booked for this time", "status_code": 409}
```

Validation errors (`422`) also list each invalid field:

```json
{
  "error": "Invalid request data",
  "status_code": 422,
  "details": [{"field": "capacity", "message": "Input should be greater than 0"}]
}
```

Errors raised by FastAPI itself, such as a request with no token, use its default
shape: `{"detail": "Not authenticated"}`.

## Tech stack

Python, FastAPI, Pydantic, SQLAlchemy 2.0, Alembic, PostgreSQL, psycopg 3,
PyJWT, pwdlib (Argon2), Pytest, Ruff, GitHub Actions, Uvicorn

## Project structure

```text
app/
├── core/
│   ├── config.py           # Settings loaded from .env
│   ├── dependencies.py     # Current user and admin checks
│   ├── exceptions.py       # Custom application errors
│   ├── logging_config.py   # Logging setup
│   └── security.py         # Password hashing and JWT functions
├── db/
│   ├── base.py             # SQLAlchemy declarative base
│   └── session.py          # Engine, session and get_db() dependency
├── models/                 # Tables: rooms, users, bookings, audit_logs
├── routers/                # HTTP layer: health, auth, rooms, bookings, audit_logs
├── schemas/                # Request and response schemas
├── services/               # Business rules and queries
└── main.py                 # FastAPI app, routers and error handlers
alembic/
└── versions/               # Database migrations
tests/
├── conftest.py             # Test database, client and login fixtures
└── test_*.py               # Unit and API tests
.github/workflows/ci.yml    # Linting, migrations and tests on every push
```

## Run locally (Windows PowerShell)

Requires Python 3.11 or newer and a running PostgreSQL server.

```powershell
git clone https://github.com/Snehil-Raut/campus-resource-booking.git
cd campus-resource-booking

python -m venv .venv
.venv\Scripts\Activate.ps1

pip install -r requirements.txt
Copy-Item .env.example .env
```

1. Create an empty database in PostgreSQL (for example `campus_booking`).
2. Fill in the database settings in `.env`.
3. Generate a secret key and set it as `SECRET_KEY` in `.env`:

   ```powershell
   python -c "import secrets; print(secrets.token_hex(32))"
   ```

4. Create the tables and start the server:

   ```powershell
   alembic upgrade head
   uvicorn app.main:app --reload
   ```

## Running tests

The tests use a separate database named `campus_booking_test`, so they never
touch your development data. Create that empty database in PostgreSQL, then build
its tables:

```powershell
$env:DB_NAME = "campus_booking_test"
alembic upgrade head
Remove-Item Env:DB_NAME
```

Run the tests:

```powershell
pytest -v
```

Repeat the migration step whenever a new migration is added.

## Code quality

```powershell
ruff check .
ruff format .
```
