from collections.abc import Iterator
from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from app.middleware.database import SessionLocal


def get_session() -> Iterator[Session]:
    """commit은 service가 한다. commit 없이 끝나면 롤백된다."""
    with SessionLocal() as session:
        yield session


SessionDep = Annotated[Session, Depends(get_session)]
