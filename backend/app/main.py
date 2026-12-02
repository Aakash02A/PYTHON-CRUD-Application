from collections.abc import Iterator
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, HTTPException, Response, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session

from app import crud
from app.database import Base, SessionLocal, engine
from app.schemas import StudentInput, StudentRead
from app import models  # noqa: F401


def create_app(database_engine: Engine | None = None) -> FastAPI:
    app_engine = database_engine or engine

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> Iterator[None]:
        Base.metadata.create_all(bind=app_engine)
        yield

    app = FastAPI(
        title="Student Management API",
        description="A beginner-friendly CRUD API backed by SQLite.",
        version="1.0.0",
        lifespan=lifespan,
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[
            "http://localhost:5501",
            "http://127.0.0.1:5501",
        ],
        allow_methods=["*"],
        allow_headers=["*"],
    )

    def get_db() -> Iterator[Session]:
        with SessionLocal(bind=app_engine) as db:
            yield db

    @app.post(
        "/students",
        response_model=StudentRead,
        status_code=status.HTTP_201_CREATED,
    )
    def create_student(
        student_data: StudentInput,
        db: Session = Depends(get_db),
    ) -> StudentRead:
        try:
            return crud.create_student(db, student_data)
        except crud.DuplicateEmailError as error:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="A student with this email already exists.",
            ) from error

    @app.get("/students", response_model=list[StudentRead])
    def read_students(db: Session = Depends(get_db)) -> list[StudentRead]:
        return crud.get_students(db)

    @app.get("/students/{student_id}", response_model=StudentRead)
    def read_student(student_id: int, db: Session = Depends(get_db)) -> StudentRead:
        student = crud.get_student(db, student_id)
        if student is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Student not found.",
            )
        return student

    @app.put("/students/{student_id}", response_model=StudentRead)
    def update_student(
        student_id: int,
        student_data: StudentInput,
        db: Session = Depends(get_db),
    ) -> StudentRead:
        student = crud.get_student(db, student_id)
        if student is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Student not found.",
            )
        try:
            return crud.update_student(db, student, student_data)
        except crud.DuplicateEmailError as error:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="A student with this email already exists.",
            ) from error

    @app.delete("/students/{student_id}", status_code=status.HTTP_204_NO_CONTENT)
    def delete_student(student_id: int, db: Session = Depends(get_db)) -> Response:
        student = crud.get_student(db, student_id)
        if student is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Student not found.",
            )
        crud.delete_student(db, student)
        return Response(status_code=status.HTTP_204_NO_CONTENT)

    return app


app = create_app()
