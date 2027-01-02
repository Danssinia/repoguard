import os

from celery import Celery
from celery.utils.log import get_task_logger

celery_app = Celery("repoguard", broker=os.environ["REDIS_URL"])


@celery_app.task
def ping() -> str:
    return "pong"


logger = get_task_logger(__name__)


@celery_app.task
def scan_repository(scan_id: int) -> None:
    logger.info("Received scan %s", scan_id)
