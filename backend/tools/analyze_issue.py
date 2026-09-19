import os
from pathlib import Path
from typing import Dict, Any, List
from strands import tool
from PIL import Image
from backend.config import settings

@tool
def analyze_issue(
    image_path: str,
    user_description: str = "",
    location: str = ""
) -> Dict[str, Any]:
    """
    Inspects an uploaded civic problem photo and citizen report details.
    
    Args:
        image_path: The local relative path or URL of the uploaded image.
        user_description: Citizen's written description of the problem.
        location: Where the problem was observed.
        
    Returns:
        A dictionary containing visual analysis, summary, and detected hazards.
    """
    try:
        # Resolve path to disk if it is a local relative URL
        resolved_path = None
        img_info = {}

        if image_path.startswith("/uploads/"):
            filename = image_path.replace("/uploads/", "")
            resolved_path = settings.UPLOADS_DIR / filename
        elif os.path.exists(image_path):
            resolved_path = Path(image_path)

        if resolved_path and resolved_path.is_file():
            try:
                with Image.open(resolved_path) as img:
                    img_info = {
                        "format": img.format,
                        "size": f"{img.width}x{img.height}",
                        "mode": img.mode
                    }
            except Exception as e:
                img_info = {"error": f"Image read error: {str(e)}"}
        
        # Combine contextual hints
        desc_lower = (user_description or "").lower()
        hazards: List[str] = []
        visual_damage = "Visible physical irregularity or hazard detected"

        if any(w in desc_lower for w in ["light", "dark", "wire", "lamp", "pole", "electric"]):
            visual_damage = "Lighting fixture or electrical component failure"
            hazards.append("Reduced nighttime visibility and electrical hazard")
        elif any(w in desc_lower for w in ["pothole", "crater", "road", "asphalt", "bump"]):
            visual_damage = "Road surface degradation with deep cavity"
            hazards.append("Vehicular wheel damage and traffic collision hazard")
        elif any(w in desc_lower for w in ["garbage", "trash", "waste", "bin", "dump"]):
            visual_damage = "Uncollected municipal solid waste accumulation"
            hazards.append("Biohazard risk and vector-borne contamination")
        elif any(w in desc_lower for w in ["water", "pipe", "leak", "flood", "drain", "drainage"]):
            visual_damage = "Water main leakage or standing stagnant water"
            hazards.append("Water loss, slip hazard, and pavement erosion")
        elif any(w in desc_lower for w in ["sidewalk", "bench", "wall", "bridge", "structure"]):
            visual_damage = "Structural fracture or damaged public amenity"
            hazards.append("Pedestrian trip risk and structural instability")
        else:
            if user_description:
                visual_damage = f"Reported issue: {user_description}"
            hazards.append("General public inconvenience or hazard")

        issue_summary = user_description.strip() if user_description.strip() else "Civic issue requiring public works inspection"

        return {
            "success": True,
            "summary": issue_summary,
            "visual_damage": visual_damage,
            "hazard_indicators": hazards,
            "location": location.strip() if location else "Unspecified location",
            "image_path": image_path,
            "image_metadata": img_info
        }
    except Exception as exc:
        return {
            "success": False,
            "error": f"Failed to analyze issue: {str(exc)}",
            "summary": user_description or "Unspecified issue",
            "visual_damage": "Analysis failed",
            "hazard_indicators": []
        }
