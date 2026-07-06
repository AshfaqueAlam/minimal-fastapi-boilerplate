import logging
import os
from logging.handlers import RotatingFileHandler

from app.config import settings
from app.constants import LOG_FILE_BACKUP_COUNT, LOG_FILE_MAX_BYTES
from app.core.request_context import get_request_id


class RequestIdFilter(logging.Filter):
    """Injects the Correlation ID into every log record."""

    def filter(self, record):
        record.request_id = get_request_id()
        return True


def setup_logger():
    logger = logging.getLogger(settings.PROJECT_NAME.replace(" ", "_").lower())
    logger.setLevel(logging.DEBUG if settings.DEBUG else logging.INFO)
    # File Handler for writing logs to disk robustly
    log_file = os.path.join(settings.LOG_DIR, "app.log")
    file_handler = RotatingFileHandler(log_file, maxBytes=LOG_FILE_MAX_BYTES, backupCount=LOG_FILE_BACKUP_COUNT)
    console_handler = logging.StreamHandler()

    # Format includes the Request ID
    formatter = logging.Formatter("[%(asctime)s] [%(levelname)s] [ReqID:%(request_id)s] %(name)s - %(message)s")

    req_id_filter = RequestIdFilter()
    file_handler.addFilter(req_id_filter)
    console_handler.addFilter(req_id_filter)

    file_handler.setFormatter(formatter)
    console_handler.setFormatter(formatter)
    if not logger.handlers:
        logger.addHandler(file_handler)
        logger.addHandler(console_handler)
    return logger


logger = setup_logger()
