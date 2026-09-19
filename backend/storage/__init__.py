import logging
from typing import Optional
from backend.storage.interface import StorageInterface
from backend.storage.local_storage import LocalStorage
from backend.config import settings

logger = logging.getLogger(__name__)

_storage_instance: Optional[StorageInterface] = None

def get_storage(force_refresh: bool = False) -> StorageInterface:
    """
    Factory function returning the active storage implementation.
    - Returns AWSStorage if AWS credentials and resources are available and reachable.
    - Automatically falls back to LocalStorage (SQLite + uploads/) otherwise.
    """
    global _storage_instance

    if _storage_instance is not None and not force_refresh:
        return _storage_instance

    if settings.has_aws_credentials:
        try:
            from backend.storage.aws_storage import AWSStorage
            aws_storage = AWSStorage()
            # Verify connectivity before locking in AWS mode
            if aws_storage.test_connection():
                logger.info(f"Using AWS Storage: S3 ({settings.S3_BUCKET_NAME}) & DynamoDB ({settings.DYNAMODB_TABLE_NAME})")
                _storage_instance = aws_storage
                return _storage_instance
            else:
                logger.warning("AWS credentials provided but connectivity test failed. Falling back to Local Storage.")
        except Exception as e:
            logger.warning(f"Failed to initialize AWS Storage ({e}). Falling back to Local Storage.")

    logger.info("Using Local Storage: SQLite database and local uploads/ folder.")
    _storage_instance = LocalStorage()
    return _storage_instance
