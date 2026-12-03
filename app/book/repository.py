from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.book.model import Book


def save(session: Session, book: Book) -> None:
    session.add(book)
    session.flush()


def find_by_id(session: Session, book_id: UUID) -> Book | None:
    return session.get(Book, book_id)


def find_all(session: Session, limit: int, offset: int) -> list[Book]:
    # id가 UUIDv7이라 id 역순이 최신순이다
    query = select(Book).order_by(Book.id.desc()).limit(limit).offset(offset)
    return list(session.scalars(query))


def delete(session: Session, book: Book) -> None:
    session.delete(book)
    session.flush()
