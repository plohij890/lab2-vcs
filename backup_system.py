"""Модуль системы резервного копирования данных на различные носители."""
from abc import ABC, abstractmethod
import uuid
from logger import setup_logger

# Инициализация логгера из отдельного модуля (Часть 4)
logger = setup_logger()


class BackupError(Exception):
    """Исключение, возникающее при ошибках резервного копирования."""


class IBackupDestination(ABC):
    """Абстрактный интерфейс для назначений резервного копирования."""

    @abstractmethod
    def save(self, data: str) -> str:
        """Сохраняет данные и возвращает уникальный ID бэкапа."""

    @abstractmethod
    def restore(self, backup_id: str) -> str:
        """Восстанавливает данные по ID бэкапа."""


class BaseBackup(IBackupDestination):
    """Базовый класс с общей логикой сохранения и восстановления."""

    def __init__(self, target: str):
        """Инициализирует хранилище с указанием цели."""
        self._target = target
        self._storage: dict[str, str] = {}

    def save(self, data: str) -> str:
        """Сохраняет данные и логирует процесс."""
        backup_id = uuid.uuid4().hex
        self._storage[backup_id] = data
        logger.info(
            "[%s] Сохранено в %s, id=%s",
            self.__class__.__name__,
            self._target,
            backup_id
        )
        logger.debug("Данные для %s: %s", backup_id, data)
        return backup_id

    def restore(self, backup_id: str) -> str:
        """Восстанавливает данные, обрабатывая ошибку отсутствия ID."""
        try:
            data = self._storage[backup_id]
            logger.info(
                "[%s] Восстановлено из %s, id=%s",
                self.__class__.__name__,
                self._target,
                backup_id
            )
            return data
        except KeyError as exc:
            logger.error(
                "[%s] Бэкап с id=%s не найден.",
                self.__class__.__name__,
                backup_id
            )
            raise BackupError(
                f"Бэкап {backup_id} не найден в {self._target}"
            ) from exc


class LocalBackup(BaseBackup):
    """Локальное резервное копирование."""

    def __init__(self, root_path: str):
        """Инициализирует локальный бэкап."""
        super().__init__(f"Local: {root_path}")


class S3Backup(BaseBackup):
    """Резервное копирование в облако S3."""

    def __init__(self, bucket: str):
        """Инициализирует S3 бэкап."""
        super().__init__(f"S3: {bucket}")


class FtpBackup(BaseBackup):
    """Резервное копирование на FTP-сервер."""

    def __init__(self, server: str):
        """Инициализирует FTP бэкап."""
        super().__init__(f"FTP: {server}")


class NetworkFolderBackup(BaseBackup):
    """Резервное копирование в сетевую папку."""

    def __init__(self, folder_path: str):
        """Инициализирует бэкап в сетевую папку."""
        super().__init__(f"Network: {folder_path}")


class BackupManager:  # pylint: disable=too-few-public-methods
    """Менеджер для управления процессом резервного копирования."""

    def __init__(self, destinations: list[IBackupDestination]):
        """Инициализирует менеджер списком назначений."""
        self._destinations = destinations

    def create_backup(self, data: str) -> None:
        """Создает бэкап на всех доступных назначениях."""
        logger.info("=== Создание резервной копии: %s ===", data)
        for dest in self._destinations:
            try:
                backup_id = dest.save(data)
                logger.info("  -> Backup id: %s", backup_id)
            except Exception as exc:  # pylint: disable=broad-except
                logger.error(
                    "Ошибка при сохранении на %s: %s",
                    dest.__class__.__name__,
                    exc
                )


def main() -> None:
    """Точка входа в программу."""
    logger.info("Запуск системы резервного копирования")

    local = LocalBackup(r"C:\Backups")
    s3 = S3Backup("my-backup-bucket")
    ftp = FtpBackup("ftp.example.com")

    manager = BackupManager([local, s3, ftp])
    manager.create_backup("Важные данные проекта")

    logger.info("--- Тест восстановления ---")
    try:
        saved_id = local.save("Тестовые данные")
        local.restore(saved_id)
        local.restore("неверный_id")
    except BackupError as exc:
        logger.warning("Перехвачена ожидаемая ошибка: %s", exc)

    logger.info("--- Добавление нового канала ---")
    network = NetworkFolderBackup(r"\\server\backups")
    extended_manager = BackupManager([local, s3, ftp, network])
    extended_manager.create_backup("Данные после расширения")


if __name__ == "__main__":
    main()