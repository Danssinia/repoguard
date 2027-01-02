import os

from celery import Celery

celery_app = Celery("repoguard", broker=os.environ["REDIS_URL"])


@celery_app.task
def ping() -> str:
    return "pong"
