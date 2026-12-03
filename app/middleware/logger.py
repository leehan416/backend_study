import logging
import sys
from datetime import datetime
from logging.handlers import RotatingFileHandler

from app.middleware import settings

# Spring Boot 기본 형식: 시간 레벨 PID --- [스레드] 도메인 : 내용
PLAIN_FORMAT = (
    "%(asctime)s %(levelname)5s %(process)d --- "
    "[%(threadName)15.15s] %(name)-20s : %(message)s"
)
COLOR_FORMAT = (
    "\033[2m%(asctime)s\033[0m %(level_color)s%(levelname)5s\033[0m "
    "\033[35m%(process)d\033[0m \033[2m--- [%(threadName)15.15s]\033[0m "
    "\033[36m%(name)-20s\033[0m \033[2m:\033[0m %(message)s"
)
GREEN, YELLOW, RED = "\033[32m", "\033[33m", "\033[31m"
LEVEL_COLORS = {logging.WARNING: YELLOW, logging.ERROR: RED, logging.CRITICAL: RED}


class SpringFormatter(logging.Formatter):
    def formatTime(self, record, datefmt=None) -> str:
        time = datetime.fromtimestamp(record.created).astimezone()
        return time.isoformat(timespec="milliseconds")

    def formatMessage(self, record) -> str:
        record.level_color = LEVEL_COLORS.get(record.levelno, GREEN)
        return super().formatMessage(record)


def hide_successful_get(record: logging.LogRecord) -> bool:
    _client, method, _path, _http_version, status = record.args
    return method != "GET" or status >= 400


def setup_logger() -> None:
    """도메인에서는 logging.getLogger("book") 처럼 도메인 이름으로 꺼내 쓴다."""
    settings.LOG_FILE.parent.mkdir(exist_ok=True)
    logging.addLevelName(logging.WARNING, "WARN")
    logging.addLevelName(logging.CRITICAL, "FATAL")

    # IDE 콘솔은 stderr를 전부 빨갛게 칠하므로 stdout으로 보낸다
    console = logging.StreamHandler(sys.stdout)
    console.setFormatter(SpringFormatter(COLOR_FORMAT))
    if settings.NO_COLOR:
        console.setFormatter(SpringFormatter(PLAIN_FORMAT))

    # ponytail: 단일 프로세스 전용, uvicorn --workers 2 이상이면 stdout 수집으로 교체
    file = RotatingFileHandler(
        settings.LOG_FILE,
        maxBytes=settings.LOG_MAX_BYTES,
        backupCount=settings.LOG_BACKUP_COUNT,
        encoding="utf-8",
    )
    file.setFormatter(SpringFormatter(PLAIN_FORMAT))

    logging.basicConfig(level=settings.LOG_LEVEL, handlers=[console, file], force=True)

    # uvicorn 자체 핸들러를 떼서 요청/에러 로그도 같은 포맷과 파일로 보낸다
    for name in ("uvicorn", "uvicorn.access"):
        uvicorn_logger = logging.getLogger(name)
        uvicorn_logger.handlers.clear()
        uvicorn_logger.propagate = True
    logging.getLogger("uvicorn.access").addFilter(hide_successful_get)
