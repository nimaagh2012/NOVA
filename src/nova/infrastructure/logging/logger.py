import logging
from logging.handlers import RotatingFileHandler

from nova.infrastructure.configuration.settings import get_settings

NOVA_LOGGER_NAME = "nova"


def setup_logging() -> None:
    settings = get_settings()

    log_directory = settings.data_directory / "logs"
    log_directory.mkdir(parents=True, exist_ok=True)

    log_file = log_directory / "nova.log"

    log_level = getattr(logging, settings.log_level.upper(), None)

    if not isinstance(log_level, int):
        raise ValueError(f"Invalid logging level: {settings.log_level}")

    formatter = logging.Formatter(
        fmt="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    nova_logger = logging.getLogger(NOVA_LOGGER_NAME)
    nova_logger.setLevel(log_level)
    nova_logger.propagate = False

    for handler in nova_logger.handlers[:]:
        nova_logger.removeHandler(handler)
        handler.close()

    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)

    file_handler = RotatingFileHandler(
        filename=log_file,
        maxBytes=10 * 1024 * 1024,
        backupCount=5,
        encoding="utf-8",
    )
    file_handler.setFormatter(formatter)

    nova_logger.addHandler(console_handler)
    nova_logger.addHandler(file_handler)


def get_logger(name: str = "") -> logging.Logger:
    if not name:
        logger_name = NOVA_LOGGER_NAME
    elif name == NOVA_LOGGER_NAME or name.startswith(f"{NOVA_LOGGER_NAME}."):
        logger_name = name
    else:
        logger_name = f"{NOVA_LOGGER_NAME}.{name}"

    return logging.getLogger(logger_name)
