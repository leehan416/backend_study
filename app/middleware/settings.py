import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]

# 로컬 DB와 로그. SQLite는 폴더를 만들어 주지 않으므로 여기서 만든다
DATA_DIR = BASE_DIR / ".data"
DATA_DIR.mkdir(exist_ok=True)

ALLOWED_ORIGINS = os.getenv(
    "ALLOWED_ORIGINS", "http://localhost:3000,http://localhost:5173"
).split(",")

DATABASE_URL = os.getenv("DATABASE_URL", f"sqlite:///{DATA_DIR / 'app.db'}")

LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO").upper()
NO_COLOR = bool(os.getenv("NO_COLOR"))
LOG_FILE = DATA_DIR / "logs" / "app.log"
LOG_MAX_BYTES = 10 * 1024 * 1024
LOG_BACKUP_COUNT = 5
