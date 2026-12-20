
import logging
from datetime import datetime, timezone
from pathlib import Path


class UTCFormatter(logging.Formatter):

    def formatTime(self, record, datefmt=None):
        timestamp = datetime.fromtimestamp(
            record.created,
            tz=timezone.utc
        )

        if datefmt:
            return timestamp.strftime(datefmt)

        return timestamp.strftime("%Y-%m-%d %H:%M:%S UTC")


def setup_logger(log_file: str = "logs/availability_monitor.log"):
    logger = logging.getLogger("availability_monitor")

    # Prevent duplicate handlers if logger is initialized multiple times.
    if logger.handlers:
        return logger

    logger.setLevel(logging.INFO)

    formatter = UTCFormatter(
        "%(asctime)s | %(levelname)s | %(message)s"
    )

    # Create the log directory if it doesn't exist.
    log_path = Path(log_file)
    log_path.parent.mkdir(parents=True, exist_ok=True)

    # Console handler.
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)

    # File handler.
    file_handler = logging.FileHandler(
        log_file,
        encoding="utf-8"
    )
    file_handler.setFormatter(formatter)

    logger.addHandler(console_handler)
    logger.addHandler(file_handler)

    return logger
