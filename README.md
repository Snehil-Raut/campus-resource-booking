# Campus Resource Booking System

[![CI](https://github.com/Snehil-Raut/campus-resource-booking/actions/workflows/ci.yml/badge.svg)](https://github.com/Snehil-Raut/campus-resource-booking/actions/workflows/ci.yml)

A backend API for booking campus study rooms. Students can reserve rooms and
cancel their bookings. The database guarantees that two confirmed bookings for
the same room can never overlap, even when requests arrive at the same moment.

> **Status:** In progress. Rooms and bookings are stored in PostgreSQL, and the
> schema is managed with Alembic migrations. Tests, login and roles come next.

## Highlights

- **Overlap prevention in the database.** A PostgreSQL exclusion constraint
  (`EXCLUDE USING gist` on `room_id` and a `tstzrange` of the booking time)
  rejects overlapping confirmed bookings. The API returns `409 Conflict`.
- **Safe under concurrency.** The rule is checked by the database inside each
  transaction, not by a "check, then insert" in Python, so two simultaneous
  requests for the same slot cannot both succeed.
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
- Booking rules: the room exists and is active, the user exists and is active,
  the start time is in the future, and the end time is after the start time
- PostgreSQL with SQLAlchemy 2.0 models, foreign keys, indexes and check constraints
- Alembic migrations for every schema change
- Readiness check that confirms the database connection
- Request and response validation with Pydantic schemas
- One JSON error format for every error, including validation errors
- Layered structure: routers handle HTTP, services hold the business rules,
  models describe the tables
- Configuration through environment variables, logging, and linting and
  formatting with Ruff

## Planned

- Automated tests and GitHub Actions
- Login with student and admin roles, ownership checks and audit logs
- Background notifications
- React frontend
- Docker and cloud deployment

## API endpoints

| Method | Path | Description |
|---|---|---|
| GET | `/health` | Check that the API is running |
| GET | `/ready` | Check that the database is reachable (`503` if not) |
| GET | `/rooms` | List rooms. Optional query parameters: `location`, `min_capacity`, `limit` (1–100, default 10) |
| GET | `/rooms/{room_id}` | Get one room |
| POST | `/rooms` | Create a room (returns `201`, or `409` if the name already exists) |
| PATCH | `/rooms/{room_id}` | Update only the fields sent, for example `{"is_active": false}` to disable a room |
| GET | `/bookings` | List bookings. Optional query parameter: `limit` (1–100, default 10) |
| GET | `/bookings/{booking_id}` | Get one booking |
| POST | `/bookings` | Create a booking (returns `201`, or `409` if it overlaps a confirmed booking) |
| PATCH | `/bookings/{booking_id}/cancel` | Cancel a booking (the status becomes `cancelled`) |

Example booking request:

```json
{
  "user_id": 1,
  "room_id": 1,
  "start_time": "2026-12-20T10:00:00-08:00",
  "end_time": "2026-12-20T11:00:00-08:00"
}
```

`user_id` is sent in the request for now. It will come from the logged-in user
once authentication is added.

Interactive documentation is available at http://127.0.0.1:8000/docs while the
server is running.

## Error format

Every error uses the same JSON shape:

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

## Tech stack

Python, FastAPI, Pydantic, SQLAlchemy 2.0, Alembic, PostgreSQL, psycopg 3,
Uvicorn, Ruff

## Project structure

```text
app/
├── core/
│   ├── config.py           # Settings loaded from .env
│   ├── exceptions.py       # Custom application errors
│   └── logging_config.py   # Logging setup
├── db/
│   ├── base.py             # SQLAlchemy declarative base
│   └── session.py          # Engine, session and get_db() dependency
├── models/
│   ├── room.py             # rooms table
│   ├── user.py             # users table
│   └── booking.py          # bookings table
├── routers/
│   ├── health.py           # Health and readiness endpoints
│   ├── rooms.py            # Room endpoints (HTTP layer)
│   └── bookings.py         # Booking endpoints (HTTP layer)
├── schemas/
│   ├── room.py             # Room request and response schemas
│   └── booking.py          # Booking request and response schemas
├── services/
│   ├── room_service.py     # Room business rules and queries
│   └── booking_service.py  # Booking business rules and queries
└── main.py                 # FastAPI app, routers and error handlers
alembic/
└── versions/               # Database migrations
```

## Run locally (Windows PowerShell)

Requires Python and a running PostgreSQL server.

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
3. Create the tables and start the server:

```powershell
alembic upgrade head
uvicorn app.main:app --reload
```

## Code quality

```powershell
ruff check .
ruff format .
```
