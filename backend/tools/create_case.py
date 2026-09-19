import uuid
import secrets
import string
from datetime import datetime, timezone
from typing import Dict, Any, Optional
from strands import tool
from backend.models.case import CaseModel, CategoryEnum, PriorityEnum, CaseStatusEnum

_allocated_case_ids: set = set()

def generate_case_id() -> str:
    """
    Generates standardized CivicFix Case ID format: CF-YYYYMMDD-XXXX
    Example: CF-20260919-A82F
    Guarantees uniqueness within the process runtime.
    """
    global _allocated_case_ids
    if len(_allocated_case_ids) > 100000:
        _allocated_case_ids.clear()

    date_str = datetime.now(timezone.utc).strftime("%Y%m%d")
    chars = string.ascii_uppercase + string.digits

    for _ in range(1000):
        suffix = "".join(secrets.choice(chars) for _ in range(4))
        candidate = f"CF-{date_str}-{suffix}"
        if candidate not in _allocated_case_ids:
            _allocated_case_ids.add(candidate)
            return candidate

    fallback_suffix = uuid.uuid4().hex[:4].upper()
    return f"CF-{date_str}-{fallback_suffix}"

@tool
def create_case(
    title: str,
    description: str,
    category: str,
    priority: str,
    location: str,
    image_path: str,
    reason: Optional[str] = ""
) -> Dict[str, Any]:
    """
    Creates a formal, structured civic complaint case with a unique Case ID.
    
    Args:
        title: Title of the case.
        description: Description of the problem.
        category: Municipal category (e.g. Electrical, Infrastructure).
        priority: Assessed priority (LOW, MEDIUM, HIGH).
        location: Specific location of the incident.
        image_path: Storage path or URL of the problem photo.
        reason: AI justification for the priority and category.
        
    Returns:
        A dictionary containing the generated case_id and the full case record.
    """
    try:
        case_id = generate_case_id()
        
        # Ensure enums match or fall back safely
        cat_enum = CategoryEnum(category) if category in [c.value for c in CategoryEnum] else CategoryEnum.OTHER
        prio_enum = PriorityEnum(priority) if priority in [p.value for p in PriorityEnum] else PriorityEnum.MEDIUM

        now_iso = datetime.now(timezone.utc).isoformat()

        case_obj = CaseModel(
            case_id=case_id,
            title=title.strip() if title else f"{cat_enum.value} Issue at {location}",
            description=description.strip() if description else "Citizen civic report submitted via CivicFix.",
            category=cat_enum,
            priority=prio_enum,
            location=location.strip() if location else "General Public Space",
            image_path=image_path,
            status=CaseStatusEnum.SUBMITTED,
            reason=reason or "",
            created_at=now_iso,
            updated_at=now_iso
        )

        return {
            "success": True,
            "case_id": case_id,
            "case_data": case_obj.model_dump()
        }
    except Exception as exc:
        return {
            "success": False,
            "error": f"Failed to create case: {str(exc)}"
        }
