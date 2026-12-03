from uuid import UUID

from sqlalchemy.orm import Session

from app.book.model import Book


def save(session: Session, book: Book) -> None:
    session.add(book)
    session.flush()


def find_by_id(session: Session, book_id: UUID) -> Book | None:
    return session.get(Book, book_id)


def delete(session: Session, book: Book) -> None:
    session.delete(book)
    session.flush()
