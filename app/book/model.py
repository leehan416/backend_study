from sqlalchemy import CheckConstraint, String
from sqlalchemy.orm import Mapped, mapped_column, validates

from app.common.model import BaseEntity


class InvalidBookError(ValueError):
    pass


class BookNotFoundError(LookupError):
    pass


class Book(BaseEntity):
    __tablename__ = "book"
    __table_args__ = (CheckConstraint("price >= 0", name="price_not_negative"),)

    title: Mapped[str] = mapped_column(String(200))
    author: Mapped[str] = mapped_column(String(100))
    price: Mapped[int]

    def update(self, title: str, author: str, price: int) -> None:
        self.title = title
        self.author = author
        self.price = price

    # 생성할 때와 값을 바꿀 때 모두 실행된다
    @validates("title", "author")
    def _require_text(self, field: str, value: str) -> str:
        text = value.strip()
        if not text:
            raise InvalidBookError(f"{field} must not be blank")
        return text

    @validates("price")
    def _require_not_negative(self, _field: str, value: int) -> int:
        if value < 0:
            raise InvalidBookError("price must not be negative")
        return value
