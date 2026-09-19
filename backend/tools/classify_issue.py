from typing import Dict, Any
from strands import tool
from backend.models.case import CategoryEnum

@tool
def classify_issue(issue_summary: str, visual_damage: str = "") -> Dict[str, Any]:
    """
    Categorizes the civic issue into one of the official municipal sectors:
    - Infrastructure
    - Electrical
    - Waste Management
    - Water
    - Road Safety
    - Public Safety
    - Other
    
    Args:
        issue_summary: Summary of the issue.
        visual_damage: Description of physical damage identified.
        
    Returns:
        A dictionary containing the assigned category, confidence score, and rationale.
    """
    try:
        combined = f"{issue_summary} {visual_damage}".lower()

        if any(k in combined for k in ["electric", "wire", "streetlight", "light", "lamp", "power", "transformer"]):
            category = CategoryEnum.ELECTRICAL
            reason = "Involves municipal electrical fixtures, street lighting, or exposed wiring."
            confidence = 0.95
        elif any(k in combined for k in ["pothole", "asphalt", "crater", "speed bump", "lane", "road safety", "traffic light"]):
            category = CategoryEnum.ROAD_SAFETY
            reason = "Directly impacts roadway surface integrity, vehicular transit, or traffic control."
            confidence = 0.94
        elif any(k in combined for k in ["garbage", "trash", "waste", "litter", "debris", "bin", "dump", "refuse"]):
            category = CategoryEnum.WASTE_MANAGEMENT
            reason = "Involves solid waste accumulation, missed garbage collection, or overflowing bins."
            confidence = 0.96
        elif any(k in combined for k in ["water", "leak", "pipe", "drain", "drainage", "sewage", "flood", "hydrant"]):
            category = CategoryEnum.WATER
            reason = "Involves public water supply pipes, drainage blockages, or sewage systems."
            confidence = 0.95
        elif any(k in combined for k in ["bridge", "sidewalk", "pavement", "curb", "railing", "footpath", "bench", "wall", "building"]):
            category = CategoryEnum.INFRASTRUCTURE
            reason = "Pertains to physical municipal infrastructure, pedestrian walkways, and public structures."
            confidence = 0.92
        elif any(k in combined for k in ["crime", "unsafe", "dark alley", "harassment", "open hole", "fire", "danger", "fence"]):
            category = CategoryEnum.PUBLIC_SAFETY
            reason = "Presents an imminent general public security or physical hazard."
            confidence = 0.90
        else:
            category = CategoryEnum.OTHER
            reason = "Civic condition requiring general municipal inspection."
            confidence = 0.75

        return {
            "success": True,
            "category": category.value,
            "confidence": confidence,
            "reason": reason
        }
    except Exception as exc:
        return {
            "success": False,
            "category": CategoryEnum.OTHER.value,
            "confidence": 0.5,
            "error": f"Failed to classify issue: {str(exc)}",
            "reason": "Classification failed; defaulted to Other"
        }
