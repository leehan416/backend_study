from sqlalchemy import MetaData, create_engine, event
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from app.middleware.settings import DATABASE_URL


class Base(DeclarativeBase):
    # SQLite는 제약조건 이름이 없으면 마이그레이션에서 수정/삭제할 수 없다
    metadata = MetaData(
        naming_convention={
            "ix": "ix_%(column_0_label)s",
            "uq": "uq_%(table_name)s_%(column_0_name)s",
            "ck": "ck_%(table_name)s_%(constraint_name)s",
            "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
            "pk": "pk_%(table_name)s",
        }
    )


engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(engine)

if engine.dialect.name == "sqlite":

    @event.listens_for(engine, "connect")
    def enable_foreign_keys(connection, _record) -> None:
        # SQLite는 연결마다 켜야 외래 키를 검사한다
        connection.execute("PRAGMA foreign_keys=ON")
