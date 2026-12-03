# Campus Resource Booking System

A backend API for booking campus study rooms. The finished system will let
students find and reserve rooms, prevent overlapping bookings, and give admins
control over rooms and bookings.

> **Status:** In progress. The room API works, with rooms stored in memory, so
> they reset when the server restarts. PostgreSQL storage and bookings come next.

## Implemented so far

- Room API: create, list, get one, and partial update (including disabling a room)
- Filtering rooms by location and minimum capacity, with a result limit
- Request and response validation with Pydantic schemas
- One JSON error format for every error, including validation errors
- Layered structure: routers handle HTTP, services hold the logic
- Configuration through environment variables
- Logging
- Linting and formatting with Ruff

## Planned

- PostgreSQL database with overlap prevention for bookings
- Booking endpoints
- Automated tests and GitHub Actions
- Login with student and admin roles
- Background notifications
- React frontend
- Docker and cloud deployment

## API endpoints

| Method | Path | Description |
|---|---|---|
| GET | `/health` | Check that the API is running |
| GET | `/rooms` | List rooms. Optional query parameters: `location`, `min_capacity`, `limit` (1–100, default 10) |
| GET | `/rooms/{room_id}` | Get one room |
| POST | `/rooms` | Create a room (returns `201`) |
| PATCH | `/rooms/{room_id}` | Update only the fields sent, for example `{"is_active": false}` to disable a room |

Interactive documentation is available at http://127.0.0.1:8000/docs while the
server is running.

## Error format

Every error uses the same JSON shape:

```json
{"error": "ROOM 99 NOT FOUND", "status_code": 404}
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

Python, FastAPI, Pydantic, Pydantic Settings, Uvicorn, Ruff

## Project structure

```text
app/
├── core/
│   ├── config.py          # Settings loaded from .env
│   ├── exceptions.py      # Custom application errors
│   └── logging_config.py  # Logging setup
├── routers/
│   ├── health.py          # Health check endpoint
│   └── rooms.py           # Room endpoints (HTTP layer)
├── schemas/
│   └── room.py            # Room request and response schemas
├── services/
│   └── room_service.py    # Room logic and in-memory data
└── main.py                # FastAPI app, routers and error handlers
```

## Run locally (Windows PowerShell)

```powershell
git clone https://github.com/Snehil-Raut/campus-resource-booking.git
cd campus-resource-booking

python -m venv .venv
.venv\Scripts\Activate.ps1

pip install -r requirements.txt
Copy-Item .env.example .env

uvicorn app.main:app --reload
```

## Code quality

```powershell
ruff check .
ruff format .
```
