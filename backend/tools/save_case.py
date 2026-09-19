from typing import Dict, Any
from strands import tool
from backend.models.case import CaseModel
from backend.storage import get_storage

@tool
def save_case(case_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Persists a structured civic case into active CivicFix storage
    (DynamoDB in AWS Cloud Mode, or SQLite in Local Development Mode).
    
    Args:
        case_data: The dictionary representation of the case object.
        
    Returns:
        A dictionary confirming successful persistence, case ID, and storage mode.
    """
    try:
        case_obj = CaseModel(**case_data)
        storage = get_storage()
        success = storage.save_case(case_obj)

        return {
            "success": success,
            "case_id": case_obj.case_id,
            "storage_mode": storage.get_mode_name(),
            "status": case_obj.status.value,
            "timestamp": case_obj.updated_at
        }
    except Exception as exc:
        return {
            "success": False,
            "error": f"Failed to save case: {str(exc)}"
        }
