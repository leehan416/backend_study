from uuid import UUID

from fastapi import APIRouter, HTTPException

from app.book import service
from app.book.model import BookNotFoundError, InvalidBookError
from app.book.schemas import BookRequest, BookResponse, BookUpdateRequest
from app.middleware.deps import SessionDep

router = APIRouter(prefix="/books", tags=["books"])

NOT_FOUND_MESSAGE = "책을 찾을 수 없습니다"


# create
@router.post("", status_code=201, response_model=BookResponse)
def create_book_api(request: BookRequest, session: SessionDep):
    try:
        return service.create_book(
            session, request.title, request.author, request.price
        )
    except InvalidBookError as error:
        raise HTTPException(422, str(error)) from error


# read
@router.get("/{book_id}", response_model=BookResponse)
def get_book_api(book_id: UUID, session: SessionDep):
    try:
        return service.get_book(session, book_id)
    except BookNotFoundError as error:
        raise HTTPException(404, NOT_FOUND_MESSAGE) from error


# update
@router.put("", response_model=BookResponse)
def update_book_api(request: BookUpdateRequest, session: SessionDep):
    try:
        return service.update_book(
            session, request.id, request.title, request.author, request.price
        )
    except BookNotFoundError as error:
        raise HTTPException(404, NOT_FOUND_MESSAGE) from error
    except InvalidBookError as error:
        raise HTTPException(422, str(error)) from error


# delete
@router.delete("/{book_id}", status_code=204)
def delete_book_api(book_id: UUID, session: SessionDep):
    try:
        service.delete_book(session, book_id)
    except BookNotFoundError as error:
        raise HTTPException(404, NOT_FOUND_MESSAGE) from error
