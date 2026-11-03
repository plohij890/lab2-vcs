"""Модуль настройки логирования для системы резервного копирования."""
import logging
import sys


def setup_logger() -> logging.Logger:
    """Настраивает и возвращает логгер с выводом в консоль и файл."""
    logger = logging.getLogger("backup")
    logger.setLevel(logging.DEBUG)

    # Проверка, чтобы не добавлять обработчики дважды при импорте
    if logger.hasHandlers():
        return logger

    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )

    # Вывод в консоль (уровень INFO)
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)

    # Вывод в файл (уровень DEBUG)
    file_handler = logging.FileHandler('backup_app.log', encoding='utf-8')
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(formatter)

    logger.addHandler(console_handler)
    logger.addHandler(file_handler)

    return logger
