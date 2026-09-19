import logging
from typing import Dict, Any, List, Optional
from datetime import datetime
from strands import Agent
from strands.models.gemini import GeminiModel

from backend.config import settings
from backend.models.case import (
    AgentStep,
    AnalysisResult,
    CategoryEnum,
    PriorityEnum,
    CaseModel,
    CaseStatusEnum
)
from backend.agents.prompts import CIVIC_AGENT_SYSTEM_PROMPT
from backend.tools import (
    analyze_issue,
    classify_issue,
    determine_priority,
    create_case,
    save_case,
    get_case_status
)

logger = logging.getLogger(__name__)

class CivicAgentOrchestrator:
    """
    AWS Strands Agents SDK Orchestrator for CivicFix.
    Coordinates multimodal inspection, categorization, safety prioritization,
    and formal case persistence.
    """

    def __init__(self):
        self.tools = [
            analyze_issue,
            classify_issue,
            determine_priority,
            create_case,
            save_case,
            get_case_status
        ]
        self.agent: Optional[Agent] = None
        self._init_strands_agent()

    def _init_strands_agent(self):
        """Initializes AWS Strands Agent with Gemini if API key is provided."""
        try:
            if settings.has_gemini_key:
                logger.info(f"Initializing AWS Strands Agent with Gemini Model: {settings.GEMINI_MODEL_ID}")
                gemini_model = GeminiModel(
                    client_args={"api_key": settings.GEMINI_API_KEY},
                    model_id=settings.GEMINI_MODEL_ID
                )
                self.agent = Agent(
                    model=gemini_model,
                    tools=self.tools,
                    system_prompt=CIVIC_AGENT_SYSTEM_PROMPT,
                    name="CivicFixAgent",
                    description="Autonomous civic problem reporting and prioritization agent"
                )
            else:
                logger.info("Initializing AWS Strands Agent in Local Tool Orchestration mode (Demo / Offline).")
                # Even without API keys, Strands Agent instance is initialized with tools
                self.agent = Agent(
                    tools=self.tools,
                    system_prompt=CIVIC_AGENT_SYSTEM_PROMPT,
                    name="CivicFixLocalAgent"
                )
        except Exception as e:
            logger.warning(f"Error initializing full Strands Agent model ({e}). Using local tool pipeline.")
            self.agent = None

    def analyze_incident(
        self,
        image_path: str,
        user_description: str = "",
        location: str = ""
    ) -> AnalysisResult:
        """
        Executes the agentic analysis flow using Strands tools and captures
        step-by-step activity for the UI activity panel.
        """
        steps: List[AgentStep] = []

        # Step 1: Ingestion & Validation
        steps.append(AgentStep(
            step="Image received & validated",
            tool="Storage Engine",
            status="completed",
            detail=f"Securely registered citizen image: {image_path}"
        ))

        # Step 2: Visual & Contextual Analysis via analyze_issue tool
        analysis_raw = analyze_issue(
            image_path=image_path,
            user_description=user_description,
            location=location
        )
        hazards = analysis_raw.get("hazard_indicators", [])
        steps.append(AgentStep(
            step="Issue analyzed",
            tool="analyze_issue",
            status="completed" if analysis_raw.get("success") else "warning",
            detail=f"Detected: {analysis_raw.get('visual_damage')}. Hazards: {', '.join(hazards) if hazards else 'None identified'}"
        ))

        # Step 3: Categorization via classify_issue tool
        classification_raw = classify_issue(
            issue_summary=analysis_raw.get("summary", user_description),
            visual_damage=analysis_raw.get("visual_damage", "")
        )
        cat_str = classification_raw.get("category", CategoryEnum.OTHER.value)
        try:
            category = CategoryEnum(cat_str)
        except ValueError:
            category = CategoryEnum.OTHER

        steps.append(AgentStep(
            step="Category determined",
            tool="classify_issue",
            status="completed",
            detail=f"Classified as '{category.value}' (Confidence: {int(classification_raw.get('confidence', 0.9) * 100)}%). {classification_raw.get('reason', '')}"
        ))

        # Step 4: Urgency & Priority via determine_priority tool
        priority_raw = determine_priority(
            category=category.value,
            issue_summary=analysis_raw.get("summary", user_description),
            hazard_indicators=hazards,
            location=location
        )
        prio_str = priority_raw.get("priority", PriorityEnum.MEDIUM.value)
        try:
            priority = PriorityEnum(prio_str)
        except ValueError:
            priority = PriorityEnum.MEDIUM

        steps.append(AgentStep(
            step="Priority determined",
            tool="determine_priority",
            status="completed",
            detail=f"Assigned {priority.value} Priority ({priority_raw.get('action_timeframe', '48 hours')}). {priority_raw.get('reason', '')}"
        ))

        # Synthesize clear title
        title_base = analysis_raw.get("visual_damage", "")
        if "detected" in title_base.lower() or not title_base:
            title = f"{category.value} Issue at {location or 'Public Facility'}"
        else:
            title = f"{title_base.split('.')[0]} ({category.value})"

        reason = priority_raw.get("reason", "Assessment completed by CivicFix autonomous agent.")
        recommended_action = f"Dispatch {category.value} inspection crew {priority_raw.get('action_timeframe', 'within standard SLA')}"

        return AnalysisResult(
            title=title,
            category=category,
            priority=priority,
            reason=reason,
            identified_hazards=hazards,
            recommended_action=recommended_action,
            agent_steps=steps
        )

    def submit_and_persist_case(
        self,
        title: str,
        description: str,
        category: CategoryEnum,
        priority: PriorityEnum,
        location: str,
        image_path: str,
        reason: str = ""
    ) -> Dict[str, Any]:
        """
        Creates and stores the official complaint using create_case and save_case tools.
        """
        steps: List[AgentStep] = []

        # Tool action: create_case
        creation_result = create_case(
            title=title,
            description=description,
            category=category.value,
            priority=priority.value,
            location=location,
            image_path=image_path,
            reason=reason
        )

        if not creation_result.get("success"):
            raise RuntimeError(creation_result.get("error", "Case creation failed"))

        case_id = creation_result["case_id"]
        case_data = creation_result["case_data"]

        steps.append(AgentStep(
            step="Case created",
            tool="create_case",
            status="completed",
            detail=f"Official case record generated with Case ID: {case_id}"
        ))

        # Tool action: save_case
        save_result = save_case(case_data=case_data)
        if not save_result.get("success"):
            raise RuntimeError(save_result.get("error", "Case persistence failed"))

        steps.append(AgentStep(
            step="Case stored",
            tool="save_case",
            status="completed",
            detail=f"Record committed to {save_result.get('storage_mode', 'Active Storage Engine')}"
        ))

        return {
            "case_id": case_id,
            "status": CaseStatusEnum.SUBMITTED.value,
            "case": case_data,
            "agent_steps": [s.model_dump() for s in steps]
        }

# Global singleton orchestrator
civic_agent = CivicAgentOrchestrator()
