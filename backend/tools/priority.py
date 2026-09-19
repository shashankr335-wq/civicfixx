from typing import Dict, Any, List, Optional
from strands import tool
from backend.models.case import PriorityEnum

@tool
def determine_priority(
    category: str,
    issue_summary: str,
    hazard_indicators: Optional[List[str]] = None,
    location: str = ""
) -> Dict[str, Any]:
    """
    Evaluates urgency and assigns LOW, MEDIUM, or HIGH priority based on public danger,
    structural instability, traffic risk, or environmental hazard.
    
    Args:
        category: Classified category (e.g. Electrical, Road Safety).
        issue_summary: Description/summary of the issue.
        hazard_indicators: List of identified hazards.
        location: Contextual location (e.g. near hospital, school, highway).
        
    Returns:
        A dictionary containing assigned priority, detailed reason, and SLA target.
    """
    try:
        hazards = hazard_indicators or []
        combined = f"{category} {issue_summary} {' '.join(hazards)} {location}".lower()

        # Check for HIGH priority conditions: imminent danger, high-risk location, open live hazards
        high_risk_triggers = [
            "exposed wire", "spark", "shock", "live wire", "open manhole", "deep crater",
            "major leak", "burst pipe", "highway", "school", "hospital", "flood",
            "collapsed", "sinkhole", "danger", "urgent", "dark night", "college gate"
        ]

        # Check for LOW priority conditions: cosmetic, minor aesthetic, isolated
        low_risk_triggers = [
            "cosmetic", "paint", "faded", "small litter", "clean bench", "graffiti",
            "minor grass", "dented trash bin"
        ]

        if any(trigger in combined for trigger in high_risk_triggers):
            priority = PriorityEnum.HIGH
            reason = (
                f"The issue presents an elevated risk to public safety or transit in {location or 'the area'}. "
                "Immediate municipal intervention required to prevent injury, traffic accidents, or infrastructure failure."
            )
            sla = "Within 12 to 24 hours"
        elif any(trigger in combined for trigger in low_risk_triggers):
            priority = PriorityEnum.LOW
            reason = (
                "The issue represents a non-hazardous maintenance need without immediate safety impact. "
                "Can be scheduled during routine municipal service rounds."
            )
            sla = "Within 5 to 7 business days"
        else:
            # Medium default for standard road, electrical, water, or waste issues
            priority = PriorityEnum.MEDIUM
            reason = (
                f"The issue causes noticeable disruption to civic amenities ({category}) and could degrade further if left unattended. "
                "Requires timely public works resolution."
            )
            sla = "Within 48 to 72 hours"

        return {
            "success": True,
            "priority": priority.value,
            "reason": reason,
            "action_timeframe": sla
        }
    except Exception as exc:
        return {
            "success": False,
            "priority": PriorityEnum.MEDIUM.value,
            "error": f"Failed to determine priority: {str(exc)}",
            "reason": "Defaulted to MEDIUM priority due to evaluation error.",
            "action_timeframe": "Within 48 hours"
        }
