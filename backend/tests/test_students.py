from collections.abc import Iterator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.engine import Engine

from app.database import Base
from app.main import create_app


@pytest.fixture
def test_engine(tmp_path: Path) -> Iterator[Engine]:
    engine = create_engine(
        f"sqlite:///{tmp_path / 'test_students.db'}",
        connect_args={"check_same_thread": False},
    )
    try:
        yield engine
    finally:
        engine.dispose()


@pytest.fixture
def client(test_engine: Engine) -> Iterator[TestClient]:
    app = create_app(test_engine)
    with TestClient(app) as test_client:
        yield test_client


def student_payload(**overrides: object) -> dict[str, object]:
    payload: dict[str, object] = {
        "name": "Alex Student",
        "email": "alex@example.com",
        "age": 20,
        "course": "Computer Science",
    }
    payload.update(overrides)
    return payload


def test_student_crud_and_validation(client: TestClient) -> None:
    created = client.post("/students", json=student_payload())
    assert created.status_code == 201
    student = created.json()
    student_id = student["id"]
    assert student["name"] == "Alex Student"
    assert student["created_at"]

    all_students = client.get("/students")
    assert all_students.status_code == 200
    assert [item["id"] for item in all_students.json()] == [student_id]

    one_student = client.get(f"/students/{student_id}")
    assert one_student.status_code == 200
    assert one_student.json()["email"] == "alex@example.com"

    updated = client.put(
        f"/students/{student_id}",
        json=student_payload(name="Alex Updated", email="alex.updated@example.com"),
    )
    assert updated.status_code == 200
    assert updated.json()["name"] == "Alex Updated"
    assert client.get(f"/students/{student_id}").json()["email"] == "alex.updated@example.com"

    duplicate = client.post(
        "/students",
        json=student_payload(email="alex.updated@example.com"),
    )
    assert duplicate.status_code == 409

    invalid = client.post(
        "/students",
        json=student_payload(email="not-an-email", age=0),
    )
    assert invalid.status_code == 422

    deleted = client.delete(f"/students/{student_id}")
    assert deleted.status_code == 204
    assert deleted.content == b""
    assert client.get(f"/students/{student_id}").status_code == 404


def test_put_rejects_duplicate_email(client: TestClient) -> None:
    first = client.post("/students", json=student_payload()).json()
    second = client.post(
        "/students",
        json=student_payload(email="second@example.com"),
    ).json()

    response = client.put(
        f"/students/{second['id']}",
        json=student_payload(email=first["email"]),
    )

    assert response.status_code == 409
    assert client.get(f"/students/{second['id']}").json()["email"] == "second@example.com"


def test_missing_student_returns_not_found(client: TestClient) -> None:
    assert client.get("/students/999").status_code == 404
    assert client.put("/students/999", json=student_payload()).status_code == 404
    assert client.delete("/students/999").status_code == 404


def test_frontend_port_is_allowed_by_cors(client: TestClient) -> None:
    response = client.options(
        "/students",
        headers={
            "Origin": "http://127.0.0.1:5501",
            "Access-Control-Request-Method": "GET",
        },
    )

    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == "http://127.0.0.1:5501"


def test_records_persist_when_app_restarts(test_engine: Engine) -> None:
    app = create_app(test_engine)
    with TestClient(app) as first_client:
        created = first_client.post("/students", json=student_payload())
        assert created.status_code == 201
        student_id = created.json()["id"]

    restarted_app = create_app(test_engine)
    with TestClient(restarted_app) as restarted_client:
        response = restarted_client.get(f"/students/{student_id}")

    assert response.status_code == 200
    assert response.json()["name"] == "Alex Student"
