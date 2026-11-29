import logging
from types import SimpleNamespace

from nova.infrastructure.logging import logger as logging_module


def test_logging_writes_to_file_and_console(
    tmp_path,
    monkeypatch,
    capsys,
) -> None:
    monkeypatch.setattr(
        logging_module,
        "get_settings",
        lambda: SimpleNamespace(
            data_directory=tmp_path,
            log_level="DEBUG",
        ),
    )

    root_logger = logging.getLogger()
    original_handlers = root_logger.handlers.copy()
    original_level = root_logger.level

    try:
        logging_module.setup_logging()

        test_logger = logging_module.get_logger("NOVA.TEST")
        test_logger.info("Test log message")

        captured = capsys.readouterr()
        log_file = tmp_path / "logs" / "nova.log"

        assert "Test log message" in captured.err
        assert log_file.exists()
        assert "Test log message" in log_file.read_text(encoding="utf-8")

    finally:
        for handler in root_logger.handlers[:]:
            handler.close()

        root_logger.handlers.clear()
        root_logger.handlers.extend(original_handlers)
        root_logger.setLevel(original_level)
