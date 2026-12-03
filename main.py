from fastapi import FastAPI

from app.middleware.setup import setup

app = FastAPI()
setup(app)
