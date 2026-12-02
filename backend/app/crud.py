from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models import Student
from app.schemas import StudentInput


class DuplicateEmailError(Exception):
    pass


def get_students(db: Session) -> list[Student]:
    return list(db.scalars(select(Student).order_by(Student.id)).all())


def get_student(db: Session, student_id: int) -> Student | None:
    return db.get(Student, student_id)


def _email_is_in_use(db: Session, email: str, exclude_id: int | None = None) -> bool:
    statement = select(Student.id).where(Student.email == email)
    if exclude_id is not None:
        statement = statement.where(Student.id != exclude_id)
    return db.scalar(statement) is not None


def create_student(db: Session, student_data: StudentInput) -> Student:
    if _email_is_in_use(db, str(student_data.email)):
        raise DuplicateEmailError

    student = Student(**student_data.model_dump())
    db.add(student)
    try:
        db.commit()
    except IntegrityError as error:
        db.rollback()
        if _email_is_in_use(db, str(student_data.email)):
            raise DuplicateEmailError from error
        raise

    db.refresh(student)
    return student


def update_student(db: Session, student: Student, student_data: StudentInput) -> Student:
    email = str(student_data.email)
    if _email_is_in_use(db, email, exclude_id=student.id):
        raise DuplicateEmailError

    for field, value in student_data.model_dump().items():
        setattr(student, field, value)

    try:
        db.commit()
    except IntegrityError as error:
        db.rollback()
        if _email_is_in_use(db, email, exclude_id=student.id):
            raise DuplicateEmailError from error
        raise

    db.refresh(student)
    return student


def delete_student(db: Session, student: Student) -> None:
    db.delete(student)
    db.commit()
