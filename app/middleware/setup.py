from fastapi import FastAPI

from app.middleware.cors import add_cors
from app.middleware.logger import setup_logger
from app.middleware.router import add_routers


def setup(app: FastAPI) -> None:
    setup_logger()
    add_cors(app)
    add_routers(app)
