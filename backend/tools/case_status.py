from typing import Dict, Any, List
from strands import tool
from backend.storage import get_storage
from backend.models.case import CaseStatusEnum

def build_case_timeline(status: CaseStatusEnum, created_at: str, updated_at: str) -> List[Dict[str, Any]]:
    """
    Constructs an audit timeline progression for the civic case.
    """
    statuses = [
        ("SUBMITTED", "Citizen report received and logged into CivicFix system.", created_at),
        ("UNDER_REVIEW", "Dispatched to municipal public works department for triage.", updated_at if status != CaseStatusEnum.SUBMITTED else None),
        ("IN_PROGRESS", "Public works crew assigned and repair operations underway.", updated_at if status in [CaseStatusEnum.IN_PROGRESS, CaseStatusEnum.RESOLVED] else None),
        ("RESOLVED", "Problem inspected, rectified, and closed by civic authorities.", updated_at if status == CaseStatusEnum.RESOLVED else None),
    ]

    timeline = []
    status_order = [s.value for s in CaseStatusEnum]
    current_index = status_order.index(status.value)

    for idx, (code, desc, ts) in enumerate(statuses):
        if idx < current_index:
            state = "completed"
        elif idx == current_index:
            state = "active"
        else:
            state = "pending"

        timeline.append({
            "stage": code,
            "title": code.replace("_", " ").title(),
            "description": desc,
            "state": state,
            "timestamp": ts or ""
        })

    return timeline

@tool
def get_case_status(case_id: str) -> Dict[str, Any]:
    """
    Retrieves the current status, location, category, priority, and progress timeline of a civic case.
    
    Args:
        case_id: The unique Case ID (e.g. CF-20260919-A82F).
        
    Returns:
        A dictionary containing the case details and timeline, or not found indicator.
    """
    try:
        storage = get_storage()
        case = storage.get_case(case_id.strip())
        if not case:
            return {
                "success": False,
                "found": False,
                "case_id": case_id,
                "error": f"No case found with ID: {case_id}"
            }

        timeline = build_case_timeline(case.status, case.created_at, case.updated_at)

        return {
            "success": True,
            "found": True,
            "case_id": case.case_id,
            "case": case.model_dump(),
            "timeline": timeline,
            "storage_mode": storage.get_mode_name()
        }
    except Exception as exc:
        return {
            "success": False,
            "found": False,
            "case_id": case_id,
            "error": f"Failed to retrieve case status: {str(exc)}"
        }
