from src.monitor.logger import setup_logger


if __name__ == "__main__":
    logger = setup_logger()

    logger.info("Availability Monitor started")
    logger.warning("Service B is unhealthy")
    logger.error("Connection refused")
    logger.critical("Service B is unavailable")
