from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

MAX_INT32 = 2_147_483_647


class BookRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    title: str = Field(min_length=1, max_length=200)
    author: str = Field(min_length=1, max_length=100)
    price: int = Field(ge=0, le=MAX_INT32)


class BookUpdateRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    id: UUID
    title: str = Field(min_length=1, max_length=200)
    author: str = Field(min_length=1, max_length=100)
    price: int = Field(ge=0, le=MAX_INT32)



class BookResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    title: str
    author: str
    price: int
    created_at: datetime
    updated_at: datetime
