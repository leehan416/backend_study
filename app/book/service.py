import logging
from uuid import UUID

from sqlalchemy.orm import Session
from sqlalchemy.orm.exc import StaleDataError

from app.book import repository
from app.book.model import Book, BookNotFoundError

logger = logging.getLogger("book")


def create_book(session: Session, title: str, author: str, price: int) -> Book:
    book = Book(title=title, author=author, price=price)
    repository.save(session, book)
    logger.info("책 등록 id=%s", book.id)
    return book


def get_book(session: Session, book_id: UUID) -> Book:
    book = repository.find_by_id(session, book_id)
    if book is None:
        raise BookNotFoundError(f"book not found: {book_id}")
    return book


def list_books(session: Session, limit: int, offset: int) -> list[Book]:
    return repository.find_all(session, limit, offset)


def update_book(
    session: Session, book_id: UUID, title: str, author: str, price: int
) -> Book:
    book = get_book(session, book_id)
    book.update(title=title, author=author, price=price)
    try:
        repository.save(session, book)
    except StaleDataError as error:
        # 조회한 뒤 다른 요청이 먼저 삭제했다
        raise BookNotFoundError(f"book not found: {book_id}") from error
    logger.info("책 수정 id=%s", book.id)
    return book


def delete_book(session: Session, book_id: UUID) -> None:
    book = get_book(session, book_id)
    repository.delete(session, book)
    logger.info("책 삭제 id=%s", book_id)
