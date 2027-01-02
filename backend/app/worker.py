import os
from datetime import UTC, datetime

from celery import Celery
from celery.utils.log import get_task_logger

from app.db import SessionLocal
from app.models import Scan, ScanStatus

celery_app = Celery("repoguard", broker=os.environ["REDIS_URL"])
logger = get_task_logger(__name__)


@celery_app.task
def ping() -> str:
    return "pong"


@celery_app.task
def scan_repository(scan_id: int) -> None:
    with SessionLocal() as session:
        scan = session.get(Scan, scan_id)
        if scan is None:
            logger.warning("Scan %s not found", scan_id)
            return

        scan.status = ScanStatus.RUNNING
        scan.started_at = datetime.now(UTC)
        session.commit()

        try:
            logger.info("Scanning for scan %s (nothing to do yet)", scan_id)
        except Exception as error:
            session.rollback()
            logger.exception("Scan %s failed", scan_id)
            scan.status = ScanStatus.FAILED
            scan.error = type(error).__name__
        else:
            scan.status = ScanStatus.SUCCEEDED
        finally:
            scan.finished_at = datetime.now(UTC)
            session.commit()
