from importlib import import_module

from alembic import context

from app.middleware.database import Base, engine
from app.middleware.settings import BASE_DIR

# 모든 도메인의 model.py를 불러와야 autogenerate가 테이블을 찾는다
for path in sorted((BASE_DIR / "app").glob("*/model.py")):
    import_module(f"app.{path.parent.name}.model")

with engine.connect() as connection:
    if engine.dialect.name == "sqlite":
        # batch 모드는 테이블을 지우고 다시 만든다. 켜 두면 CASCADE로 자식 행이 지워진다
        connection.exec_driver_sql("PRAGMA foreign_keys=OFF")
        connection.commit()

    context.configure(
        connection=connection,
        target_metadata=Base.metadata,
        render_as_batch=True,
    )
    with context.begin_transaction():
        context.run_migrations()
