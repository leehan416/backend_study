import json
import socket
import unittest
from contextlib import closing
from http.client import HTTPConnection
from threading import Thread
from unittest.mock import patch
from uuid import uuid7

import uvicorn
from fastapi import FastAPI
from sqlalchemy import StaticPool, create_engine
from sqlalchemy.orm import sessionmaker

from app.book import repository
from app.book.model import Book, InvalidBookError
from app.middleware import deps
from app.middleware.database import Base
from app.middleware.router import add_routers

URL = "/api/v1/books"
BOOK = {"title": "클린 코드", "author": "마틴", "price": 33000}


class BookApiTest(unittest.TestCase):
    """실제 HTTP 요청과 get_session을 거치고, DB만 메모리 DB로 바꾼다."""

    @classmethod
    def setUpClass(cls):
        app = FastAPI()
        add_routers(app)
        listener = socket.create_server(("127.0.0.1", 0))
        cls.port = listener.getsockname()[1]
        server = uvicorn.Server(uvicorn.Config(app, log_config=None))
        thread = Thread(target=server.run, args=([listener],), daemon=True)
        thread.start()
        cls.addClassCleanup(thread.join, 5)
        cls.addClassCleanup(setattr, server, "should_exit", True)

    def setUp(self):
        # StaticPool: 연결이 하나여야 모든 요청이 같은 메모리 DB를 본다
        engine = create_engine(
            "sqlite://",
            poolclass=StaticPool,
            connect_args={"check_same_thread": False},
        )
        self.addCleanup(engine.dispose)
        Base.metadata.create_all(engine)
        patcher = patch.object(deps, "SessionLocal", sessionmaker(engine))
        patcher.start()
        self.addCleanup(patcher.stop)

    def request(self, method: str, path: str = "", body: dict | None = None):
        """(상태 코드, JSON 본문)을 돌려준다. 본문이 없으면 None."""
        with closing(HTTPConnection("127.0.0.1", self.port, timeout=5)) as connection:
            headers = {"Content-Type": "application/json"}
            connection.request(method, URL + path, json.dumps(body), headers)
            response = connection.getresponse()
            return response.status, json.loads(response.read() or "null")

    def create(self, **changes) -> dict:
        status, book = self.request("POST", body=BOOK | changes)
        self.assertEqual(status, 201)
        return book

    def test_create_is_saved(self):
        book = self.create()

        self.assertEqual(self.request("GET", f"/{book['id']}"), (200, book))
        self.assertEqual(book | BOOK, book)

    def test_list_is_newest_first_and_paged(self):
        self.assertEqual(self.request("GET"), (200, []))
        first, second, third = (self.create(title=title) for title in "123")

        self.assertEqual(self.request("GET", "?limit=2"), (200, [third, second]))
        self.assertEqual(self.request("GET", "?limit=2&offset=2"), (200, [first]))

    def test_update_is_saved(self):
        book_id = self.create()["id"]
        changes = {"id": book_id, "title": "새 제목", "author": "저자", "price": 0}

        self.assertEqual(self.request("PUT", body=changes)[0], 200)

        _status, found = self.request("GET", f"/{book_id}")
        self.assertEqual(found | changes, found)

    def test_delete_is_saved(self):
        path = f"/{self.create()['id']}"

        self.assertEqual(self.request("DELETE", path), (204, None))

        self.assertEqual(self.request("GET", path)[0], 404)

    def test_missing_book_is_404(self):
        book_id = str(uuid7())

        for method, path, body in (
            ("GET", f"/{book_id}", None),
            ("PUT", "", BOOK | {"id": book_id}),
            ("DELETE", f"/{book_id}", None),
        ):
            with self.subTest(method):
                self.assertEqual(self.request(method, path, body)[0], 404)

    def test_book_deleted_during_update_is_404(self):
        changes = BOOK | {"id": self.create()["id"], "price": 1}
        find_by_id = repository.find_by_id

        def find_then_lose(session, book_id):
            book = find_by_id(session, book_id)
            # 세션이 모르게 행만 지워서, 다른 요청이 먼저 삭제한 상황을 만든다
            session.connection().execute(Book.__table__.delete())
            return book

        with patch.object(repository, "find_by_id", find_then_lose):
            status, _body = self.request("PUT", body=changes)

        self.assertEqual(status, 404)

    def test_invalid_input_is_422(self):
        # "\x1c"는 스키마를 통과하고 모델이 막는다
        for changes in ({"title": " "}, {"title": "\x1c"}, {"price": -1}):
            with self.subTest(changes):
                self.assertEqual(self.request("POST", body=BOOK | changes)[0], 422)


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
