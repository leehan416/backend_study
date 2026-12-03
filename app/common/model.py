from datetime import datetime
from uuid import UUID, uuid7

from sqlalchemy.orm import Mapped, mapped_column

from app.middleware.database import Base


class BaseEntity(Base):
    __abstract__ = True
    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid7, sort_order=-1)
    created_at: Mapped[datetime] = mapped_column(default=datetime.now, sort_order=100)
    updated_at: Mapped[datetime] = mapped_column(default=datetime.now, onupdate=datetime.now, sort_order=101)
