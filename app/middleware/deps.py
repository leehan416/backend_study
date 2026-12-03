from collections.abc import Iterator
from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from app.middleware.database import SessionLocal


def get_session() -> Iterator[Session]:
    """요청이 정상으로 끝나면 commit, 예외가 나면 rollback 한다."""
    with SessionLocal.begin() as session:
        yield session


# scope="function": 응답을 보내기 전에 commit 한다. 기본값이면 commit이 실패해도 200이 나간다
SessionDep = Annotated[Session, Depends(get_session, scope="function")]
