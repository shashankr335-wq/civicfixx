from abc import ABC, abstractmethod
from typing import Optional, List
from backend.models.case import CaseModel, CaseStatusEnum

class StorageInterface(ABC):
    """
    Abstract base class for CivicFix storage engines.
    Provides identical interface for Local Storage (SQLite + filesystem)
    and AWS Cloud Storage (Amazon S3 + Amazon DynamoDB).
    """

    @abstractmethod
    def save_image(self, file_bytes: bytes, filename: str, content_type: str = "image/jpeg") -> str:
        """
        Stores image file bytes and returns the accessible URL or local path.
        """
        pass

    @abstractmethod
    def save_case(self, case: CaseModel) -> bool:
        """
        Persists a case record. Returns True on success.
        """
        pass

    @abstractmethod
    def get_case(self, case_id: str) -> Optional[CaseModel]:
        """
        Retrieves a case record by case_id. Returns None if not found.
        """
        pass

    @abstractmethod
    def list_cases(self, limit: int = 20) -> List[CaseModel]:
        """
        Lists recent cases up to the specified limit.
        """
        pass

    @abstractmethod
    def update_case_status(self, case_id: str, new_status: CaseStatusEnum) -> bool:
        """
        Updates the status of an existing case.
        """
        pass

    @abstractmethod
    def get_mode_name(self) -> str:
        """
        Returns the human-readable storage mode name.
        """
        pass
