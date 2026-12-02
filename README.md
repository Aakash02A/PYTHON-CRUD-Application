# Student Management System

A beginner-friendly full-stack CRUD application. The browser sends JSON requests to a Python FastAPI backend; Pydantic validates request data, and SQLAlchemy saves student records in a persistent SQLite database.

## Project objectives

- Understand how HTML, CSS, and vanilla JavaScript form a user interface.
- Learn how the Fetch API sends HTTP requests and receives JSON responses.
- Follow a request through FastAPI, Pydantic, CRUD functions, SQLAlchemy, and SQLite.
- Practice the four database operations: create, read, update, and delete.
- Run backend tests with pytest and FastAPI's TestClient.

## Technology stack

| Area | Technology | Purpose |
| --- | --- | --- |
| Frontend | HTML5, CSS3, vanilla JavaScript | Page structure, styling, and browser behavior |
| Browser/API communication | Fetch API | Sends HTTP requests and reads JSON responses |
| Backend | FastAPI, Uvicorn | Defines the REST API and serves it locally |
| Validation | Pydantic, email-validator | Checks request fields and email addresses |
| Database access | SQLAlchemy ORM | Maps Python objects to database records |
| Database | SQLite | Stores records in `student_management.db` |
| Tests | pytest, FastAPI TestClient, HTTPX | Exercises the API without starting a separate server |

## Features

- Create, list, view, edit, and delete student records.
- Displays the current total and a helpful empty state.
- Validates required fields, email addresses, and ages from 1 through 120.
- Rejects duplicate email addresses.
- Shows loading, success, and error messages.
- Uses a delete confirmation and adapts to narrow screens.
- Saves records locally so they remain after an application restart.

## Architecture

```text
Browser (HTML + CSS + JavaScript)
       | Fetch API / HTTP + JSON
       v
FastAPI routes ---- Pydantic request validation
       |
       v
CRUD functions ---- SQLAlchemy ORM
       |
       v
SQLite (student_management.db)
```

The response follows the same path in reverse: SQLite → SQLAlchemy → FastAPI JSON → Fetch API → updated page.

## Project structure

```text
PYTHON-CRUD-Application/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py        # API routes, CORS, and app startup
│   │   ├── database.py    # SQLite engine, sessions, and ORM base
│   │   ├── models.py      # SQLAlchemy Student table
│   │   ├── schemas.py     # Pydantic request/response validation
│   │   └── crud.py        # Database create/read/update/delete operations
│   ├── tests/
│   │   └── test_students.py
│   ├── requirements.txt
│   └── requirements-dev.txt
├── frontend/
│   ├── index.html         # Dashboard and student form
│   ├── style.css          # Responsive presentation
│   └── script.js          # Fetch calls and DOM updates
├── run.bat                # One-click Windows startup
├── .gitignore
├── pytest.ini             # Lets pytest import the backend from the repo root
└── README.md
```

## Prerequisites

- Windows 11 (commands below use PowerShell).
- Python 3.10 or newer.
- A modern browser.
- Optional: VS Code with its Live Server extension and Postman.

Check Python and Git:

```powershell
python --version
git --version
```

## Installation

Open PowerShell in the repository folder:

```powershell
cd A:\GITHUB\PYTHON-CRUD-Application
```

Create and activate a virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation for this terminal, run:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

Install the application and test dependencies:

```powershell
python -m pip install -r backend\requirements-dev.txt
```

The runtime packages are FastAPI (API framework), Uvicorn (local ASGI server), SQLAlchemy (ORM), and email-validator (Pydantic email validation). The development file additionally installs pytest and HTTPX for automated API tests.

## Run the application

### One-click startup (Windows)

Double-click `run.bat` in File Explorer. On its first run it creates a `.venv` virtual environment and installs the backend dependencies. It then opens the API and frontend in separate command windows and launches the dashboard at `http://127.0.0.1:5501`. Keep both command windows open while using the app; close them (or press `Ctrl+C` in each) to stop the servers. An internet connection is needed for the initial dependency installation.

If startup reports that Python is missing, install Python 3.10 or newer and select **Add Python to PATH**, then double-click `run.bat` again.

### Start the backend

From the repository root, activate the virtual environment if needed, then run:

```powershell
python -m uvicorn app.main:app --app-dir backend --reload
```

The API is at `http://127.0.0.1:8000`. Interactive API documentation is at `http://127.0.0.1:8000/docs`; an alternative schema view is at `http://127.0.0.1:8000/redoc`.

The SQLite database file is created as `student_management.db` in the repository root when the backend starts. It is intentionally excluded from Git.

### Start the frontend

Keep the backend running. Open a second PowerShell window in the repository root and start a static server:

```powershell
python -m http.server 5501 --directory frontend
```

Visit `http://127.0.0.1:5501`. The frontend makes requests to `http://127.0.0.1:8000`; CORS is configured for this local frontend origin. Port 5501 avoids a possible conflict with VS Code or other tools using port 5500.

## REST API

All request and response bodies use JSON. The `created_at` field is generated by the backend and is returned in ISO 8601 format.

| Method | Path | Purpose | Success status |
| --- | --- | --- | --- |
| `POST` | `/students` | Create a student | `201 Created` |
| `GET` | `/students` | List all students | `200 OK` |
| `GET` | `/students/{id}` | Read one student | `200 OK` |
| `PUT` | `/students/{id}` | Replace a student's editable fields | `200 OK` |
| `DELETE` | `/students/{id}` | Delete a student | `204 No Content` |

Example create or update request:

```json
{
  "name": "Alex Student",
  "email": "alex@example.com",
  "age": 20,
  "course": "Computer Science"
}
```

Example student response:

```json
{
  "id": 1,
  "name": "Alex Student",
  "email": "alex@example.com",
  "age": 20,
  "course": "Computer Science",
  "created_at": "2026-01-15T12:30:00"
}
```

Important error statuses:

- `404 Not Found` — the requested student ID does not exist.
- `409 Conflict` — the email address is already registered.
- `422 Unprocessable Entity` — a required field, email, or age is invalid.

## Database

`backend/app/database.py` creates the SQLite engine and the SQLAlchemy base. `backend/app/models.py` maps the `Student` model to the `students` table. FastAPI creates the table at startup. The database is a local file at the repository root; no database server or raw SQL CRUD statements are needed.

The table stores `id` (auto-generated primary key), `name`, `email` (unique), `age`, `course`, and `created_at`. Data remains in the SQLite file when the server stops.

## Test with Swagger UI or Postman

Swagger UI at `http://127.0.0.1:8000/docs` lets you try each endpoint in the browser. In Postman, use the same paths and set `Content-Type: application/json` for `POST` and `PUT`. Example:

```text
POST http://127.0.0.1:8000/students
```

Paste the example JSON request above as the raw body. Use the ID returned by the response for `GET`, `PUT`, and `DELETE`. Try an existing email to see `409`, an invalid email or age of zero to see `422`, and an unknown ID to see `404`.

## Automated tests

From the repository root, with the virtual environment active:

```powershell
python -m pytest backend\tests -v
```

The tests cover all CRUD endpoints, validation, duplicate emails on create and update, missing IDs, and data surviving an application restart. They use a temporary SQLite database, leaving your application database untouched.

## Screenshots

Add screenshots here after running the application, for example:

- Dashboard with student records.
- Add/edit student form.
- Swagger UI showing the API endpoints.
