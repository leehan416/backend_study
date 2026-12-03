from fastapi import APIRouter, FastAPI

from app.book.router import router as book_router

# 새 도메인 라우터는 여기에 include 한다
v1_router = APIRouter(prefix="/api/v1")
v1_router.include_router(book_router)


def add_routers(app: FastAPI) -> None:
    app.include_router(v1_router)
