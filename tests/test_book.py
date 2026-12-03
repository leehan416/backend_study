import unittest
from uuid import uuid7

from fastapi import HTTPException
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.book import router
from app.book.model import Book, InvalidBookError
from app.book.schemas import BookRequest, BookUpdateRequest
from app.middleware.database import Base


class BookApiTest(unittest.TestCase):
    """라우터 함수를 직접 불러 router → service → repository를 메모리 DB로 확인한다."""

    def setUp(self):
        engine = create_engine("sqlite://")
        self.addCleanup(engine.dispose)
        Base.metadata.create_all(engine)
        self.session = Session(engine)
        self.addCleanup(self.session.close)

    def create(self) -> Book:
        request = BookRequest(title="클린 코드", author="마틴", price=33000)
        return router.create_book_api(request, self.session)

    def assert_status(self, status: int, call, *args):
        with self.assertRaises(HTTPException) as caught:
            call(*args, self.session)
        self.assertEqual(caught.exception.status_code, status)

    def test_create_and_get(self):
        book = self.create()
        self.session.expire_all()

        found = router.get_book_api(book.id, self.session)

        self.assertEqual(
            (found.title, found.author, found.price), ("클린 코드", "마틴", 33000)
        )

    def test_list_is_newest_first_and_paged(self):
        self.assertEqual(router.list_books_api(self.session), [])
        first, second, third = self.create(), self.create(), self.create()

        page = router.list_books_api(self.session, limit=2, offset=0)
        rest = router.list_books_api(self.session, limit=2, offset=2)

        self.assertEqual(page, [third, second])
        self.assertEqual(rest, [first])

    def test_update(self):
        book = self.create()
        request = BookUpdateRequest(id=book.id, title="새 제목", author="저자", price=0)

        router.update_book_api(request, self.session)
        self.session.expire_all()

        found = router.get_book_api(book.id, self.session)
        self.assertEqual((found.title, found.author, found.price), ("새 제목", "저자", 0))

    def test_delete(self):
        book_id = self.create().id

        router.delete_book_api(book_id, self.session)

        self.assert_status(404, router.get_book_api, book_id)

    def test_missing_book_is_404(self):
        book_id = uuid7()
        request = BookUpdateRequest(id=book_id, title="t", author="a", price=1)

        self.assert_status(404, router.get_book_api, book_id)
        self.assert_status(404, router.update_book_api, request)
        self.assert_status(404, router.delete_book_api, book_id)

    def test_title_rejected_only_by_model_is_422(self):
        request = BookRequest(title="\x1c", author="a", price=1)

        self.assert_status(422, router.create_book_api, request)


class BookModelTest(unittest.TestCase):
    def test_rejects_invalid_values(self):
        for title, author, price in [(" ", "a", 1), ("t", "", 1), ("t", "a", -1)]:
            with (
                self.subTest(title=title, author=author, price=price),
                self.assertRaises(InvalidBookError),
            ):
                Book(title=title, author=author, price=price)


if __name__ == "__main__":
    unittest.main()
