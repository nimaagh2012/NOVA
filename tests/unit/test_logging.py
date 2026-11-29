import logging
from collections.abc import Generator
from types import SimpleNamespace

import pytest

from nova.infrastructure.logging import logger as logging_module


@pytest.fixture
def clean_nova_logger() -> Generator[logging.Logger, None, None]:
    nova_logger = logging.getLogger("nova")

    original_handlers = nova_logger.handlers.copy()
    original_level = nova_logger.level
    original_propagate = nova_logger.propagate

    for handler in original_handlers:
        nova_logger.removeHandler(handler)

    yield nova_logger

    for handler in nova_logger.handlers[:]:
        nova_logger.removeHandler(handler)

        if handler not in original_handlers:
            handler.close()

    for handler in original_handlers:
        nova_logger.addHandler(handler)

    nova_logger.setLevel(original_level)
    nova_logger.propagate = original_propagate


def test_logging_writes_to_file_and_console(
    tmp_path,
    monkeypatch,
    capsys,
    clean_nova_logger,
) -> None:
    monkeypatch.setattr(
        logging_module,
        "get_settings",
        lambda: SimpleNamespace(
            data_directory=tmp_path,
            log_level="DEBUG",
        ),
    )

    logging_module.setup_logging()

    test_logger = logging_module.get_logger("TEST")
    test_logger.info("Test log message")

    captured = capsys.readouterr()
    log_file = tmp_path / "logs" / "nova.log"

    assert "Test log message" in captured.err
    assert log_file.exists()
    assert "Test log message" in log_file.read_text(encoding="utf-8")


def test_repeated_setup_does_not_duplicate_handlers(
    tmp_path,
    monkeypatch,
    clean_nova_logger,
) -> None:
    monkeypatch.setattr(
        logging_module,
        "get_settings",
        lambda: SimpleNamespace(
            data_directory=tmp_path,
            log_level="INFO",
        ),
    )

    root_logger = logging.getLogger()
    original_root_handlers = root_logger.handlers.copy()
    original_root_level = root_logger.level

    nova_logger = clean_nova_logger

    logging_module.setup_logging()

    first_handlers = nova_logger.handlers.copy()

    assert len(first_handlers) == 2

    logging_module.setup_logging()

    second_handlers = nova_logger.handlers.copy()

    assert len(second_handlers) == 2
    assert all(handler not in second_handlers for handler in first_handlers)

    file_handlers = [
        handler
        for handler in first_handlers
        if isinstance(handler, logging.FileHandler)
    ]

    assert len(file_handlers) == 1
    assert file_handlers[0].stream is None

    assert root_logger.handlers == original_root_handlers
    assert root_logger.level == original_root_level
    assert nova_logger.propagate is False
