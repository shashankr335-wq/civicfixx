from enum import Enum
from typing import Optional, List
from datetime import datetime, timezone
import re
from pydantic import BaseModel, Field, field_validator

class CategoryEnum(str, Enum):
    INFRASTRUCTURE = "Infrastructure"
    ELECTRICAL = "Electrical"
    WASTE_MANAGEMENT = "Waste Management"
    WATER = "Water"
    ROAD_SAFETY = "Road Safety"
    PUBLIC_SAFETY = "Public Safety"
    OTHER = "Other"

class PriorityEnum(str, Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"

class CaseStatusEnum(str, Enum):
    SUBMITTED = "SUBMITTED"
    UNDER_REVIEW = "UNDER_REVIEW"
    IN_PROGRESS = "IN_PROGRESS"
    RESOLVED = "RESOLVED"

class AgentStep(BaseModel):
    step: str
    tool: str
    status: str = "completed"
    detail: str
    timestamp: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

class CaseModel(BaseModel):
    case_id: str
    title: str
    description: str
    category: CategoryEnum
    priority: PriorityEnum
    location: str
    image_path: str
    status: CaseStatusEnum = CaseStatusEnum.SUBMITTED
    reason: Optional[str] = ""
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    updated_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    @field_validator("case_id")
    @classmethod
    def validate_case_id(cls, v: str) -> str:
        # Expected format: CF-YYYYMMDD-XXXX (e.g. CF-20260919-A82F)
        pattern = r"^CF-\d{8}-[A-Z0-9]{4}$"
        if not re.match(pattern, v):
            raise ValueError(f"Invalid case_id format: {v}. Expected CF-YYYYMMDD-XXXX")
        return v

class AnalysisResult(BaseModel):
    title: str
    category: CategoryEnum
    priority: PriorityEnum
    reason: str
    identified_hazards: List[str] = []
    recommended_action: str
    agent_steps: List[AgentStep] = []

class CreateCaseRequest(BaseModel):
    title: str
    description: str
    category: CategoryEnum
    priority: PriorityEnum
    location: str
    image_path: str
    reason: Optional[str] = ""

class CaseTrackResponse(BaseModel):
    case_id: str
    title: str
    description: str
    category: str
    priority: str
    location: str
    image_path: str
    status: str
    reason: Optional[str]
    created_at: str
    updated_at: str
    timeline: List[dict]
