# Campus Resource Booking System

A backend API for booking campus study rooms. The finished system will let
students find and reserve rooms, prevent overlapping bookings, and give admins
control over rooms and bookings.

> **Status:** In progress. The project foundation is complete. Booking features
> are not built yet.

## Implemented so far

- FastAPI application
- Configuration through environment variables
- Logging
- Custom exceptions with a central error handler
- Linting and formatting with Ruff

## Planned

- REST API for rooms and bookings
- PostgreSQL database with overlap prevention
- Automated tests and GitHub Actions
- Login with student and admin roles
- Background notifications
- React frontend
- Docker and cloud deployment

## Tech stack

Python, FastAPI, Pydantic Settings, Uvicorn, Ruff

## Project structure

```text
app/
├── core/
│   ├── config.py          # Settings loaded from .env
│   ├── exceptions.py      # Custom application errors
│   └── logging_config.py  # Logging setup
└── main.py                # FastAPI app and error handler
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

Open http://127.0.0.1:8000/docs to see the API documentation.

## Code quality

```powershell
ruff check .
ruff format .
```