import io
import re
import pytest
from PIL import Image
from fastapi.testclient import TestClient

from backend.config import settings
from backend.main import app
from backend.models.case import (
    CategoryEnum,
    PriorityEnum,
    CaseStatusEnum,
    CaseModel
)
from backend.tools import (
    analyze_issue,
    classify_issue,
    determine_priority,
    create_case,
    generate_case_id,
    save_case,
    get_case_status
)
from backend.storage import get_storage
from backend.storage.interface import StorageInterface
from backend.storage.local_storage import LocalStorage
from backend.storage.aws_storage import AWSStorage
from backend.agents.civic_agent import civic_agent

client = TestClient(app)

# Helper to create valid in-memory image bytes
def create_test_image_bytes(format="JPEG", color="blue"):
    buf = io.BytesIO()
    Image.new("RGB", (120, 120), color=color).save(buf, format=format)
    return buf.getvalue()


# 1. ISSUE CLASSIFICATION TEST
def test_issue_classification():
    r_elec = classify_issue("Broken streetlight sparking at college gate", "electrical fixture")
    assert r_elec["success"] is True
    assert r_elec["category"] == CategoryEnum.ELECTRICAL.value

    r_road = classify_issue("Dangerous deep pothole on highway center lane", "road cavity")
    assert r_road["success"] is True
    assert r_road["category"] == CategoryEnum.ROAD_SAFETY.value

    r_waste = classify_issue("Overflowing municipal garbage dumpster with rotting trash", "waste pile")
    assert r_waste["success"] is True
    assert r_waste["category"] == CategoryEnum.WASTE_MANAGEMENT.value

    r_water = classify_issue("High-pressure water pipeline burst flooding street", "water leakage")
    assert r_water["success"] is True
    assert r_water["category"] == CategoryEnum.WATER.value

    r_infra = classify_issue("Cracked pedestrian sidewalk and collapsed railing", "structural fracture")
    assert r_infra["success"] is True
    assert r_infra["category"] == CategoryEnum.INFRASTRUCTURE.value


# 2. PRIORITY ASSIGNMENT TEST
def test_priority_assignment():
    # High priority: live wire / highway / near hospital
    p_high = determine_priority(
        category=CategoryEnum.ELECTRICAL.value,
        issue_summary="Live exposed wire sparking near hospital entrance",
        hazard_indicators=["Electrocution hazard"],
        location="Hospital Gate"
    )
    assert p_high["success"] is True
    assert p_high["priority"] == PriorityEnum.HIGH.value

    # Medium priority: standard road pothole
    p_med = determine_priority(
        category=CategoryEnum.ROAD_SAFETY.value,
        issue_summary="Pothole in residential street lane",
        hazard_indicators=[],
        location="Green Park Colony"
    )
    assert p_med["success"] is True
    assert p_med["priority"] == PriorityEnum.MEDIUM.value

    # Low priority: cosmetic bench paint
    p_low = determine_priority(
        category=CategoryEnum.INFRASTRUCTURE.value,
        issue_summary="Faded cosmetic paint on public park bench",
        hazard_indicators=[],
        location="Public Park"
    )
    assert p_low["success"] is True
    assert p_low["priority"] == PriorityEnum.LOW.value


# 3. CASE ID GENERATION FORMAT TEST
def test_case_id_generation():
    pattern = r"^CF-\d{8}-[A-Z0-9]{4}$"
    case_ids = [generate_case_id() for _ in range(25)]
    for cid in case_ids:
        assert re.match(pattern, cid), f"Case ID {cid} failed regex {pattern}"
    # Ensure uniqueness
    assert len(set(case_ids)) == 25


# 4. CASE CREATION TEST
def test_case_creation():
    res = create_case(
        title="Damaged Bridge Railing",
        description="Railing broken following vehicle impact",
        category=CategoryEnum.INFRASTRUCTURE.value,
        priority=PriorityEnum.HIGH.value,
        location="Old Bridge North",
        image_path="/uploads/bridge.jpg",
        reason="Immediate fall risk into river"
    )
    assert res["success"] is True
    assert "case_id" in res
    assert re.match(r"^CF-\d{8}-[A-Z0-9]{4}$", res["case_id"])
    cdata = res["case_data"]
    assert cdata["status"] == CaseStatusEnum.SUBMITTED.value
    assert cdata["priority"] == PriorityEnum.HIGH.value
    assert cdata["category"] == CategoryEnum.INFRASTRUCTURE.value


# 5. CASE RETRIEVAL TEST
def test_case_retrieval():
    # Create and save case
    res = create_case(
        title="Burst Water Pipe",
        description="Severe water outflow on 2nd avenue",
        category=CategoryEnum.WATER.value,
        priority=PriorityEnum.HIGH.value,
        location="2nd Avenue",
        image_path="/uploads/water.jpg",
        reason="Flood hazard and clean water wastage"
    )
    cid = res["case_id"]
    save_case(res["case_data"])

    # Retrieve case
    status_res = get_case_status(cid)
    assert status_res["success"] is True
    assert status_res["found"] is True
    assert status_res["case"]["case_id"] == cid
    assert status_res["case"]["title"] == "Burst Water Pipe"
    assert len(status_res["timeline"]) == 4
    assert status_res["timeline"][0]["stage"] == "SUBMITTED"


# 6. INVALID IMAGE HANDLING TEST
def test_invalid_image():
    # 1. Invalid file format (.txt)
    r1 = client.post(
        "/api/analyze",
        files={"image": ("bad.txt", b"This is not an image", "text/plain")},
        data={"description": "Test", "location": "Test"}
    )
    assert r1.status_code == 400
    assert "Unsupported file format" in r1.json()["detail"]

    # 2. Corrupted image bytes disguised with .jpg extension
    r2 = client.post(
        "/api/analyze",
        files={"image": ("corrupt.jpg", b"corrupted random data bytes here", "image/jpeg")},
        data={"description": "Test", "location": "Test"}
    )
    assert r2.status_code == 400
    assert "Corrupted or invalid image" in r2.json()["detail"]

    # 3. Empty file
    r3 = client.post(
        "/api/analyze",
        files={"image": ("empty.jpg", b"", "image/jpeg")},
        data={"description": "Test", "location": "Test"}
    )
    assert r3.status_code == 400
    assert "Uploaded file is empty" in r3.json()["detail"]


# 7. MISSING CASE HANDLING TEST
def test_missing_case():
    missing_id = "CF-20260919-0000"
    
    # Tool level check
    status_res = get_case_status(missing_id)
    assert status_res["found"] is False
    assert status_res["success"] is False

    # API level check (404)
    res = client.get(f"/api/cases/{missing_id}")
    assert res.status_code == 404
    assert "was not found" in res.json()["detail"]


# 8. LOCAL STORAGE CRUD TEST
def test_local_storage(tmp_path):
    custom_db = tmp_path / "test_civic.db"
    custom_uploads = tmp_path / "test_uploads"

    storage = LocalStorage(db_path=custom_db, uploads_dir=custom_uploads)
    assert "Local Development Mode" in storage.get_mode_name()

    # Save image
    img_path = storage.save_image(b"mock-image-bytes", "test.png", "image/png")
    assert img_path.startswith("/uploads/")
    assert len(list(custom_uploads.glob("*.png"))) == 1

    # Save case
    case = CaseModel(
        case_id="CF-20260919-TEST",
        title="Test Incident",
        description="Testing local persistence",
        category=CategoryEnum.ROAD_SAFETY,
        priority=PriorityEnum.MEDIUM,
        location="Test St",
        image_path=img_path
    )
    saved = storage.save_case(case)
    assert saved is True

    # Retrieve case
    retrieved = storage.get_case("CF-20260919-TEST")
    assert retrieved is not None
    assert retrieved.case_id == "CF-20260919-TEST"
    assert retrieved.title == "Test Incident"

    # Update status
    updated = storage.update_case_status("CF-20260919-TEST", CaseStatusEnum.IN_PROGRESS)
    assert updated is True
    assert storage.get_case("CF-20260919-TEST").status == CaseStatusEnum.IN_PROGRESS


# 9. AWS STORAGE ABSTRACTION & FALLBACK TEST
def test_aws_storage_abstraction():
    # Verify StorageInterface contracts
    assert issubclass(LocalStorage, StorageInterface)
    assert issubclass(AWSStorage, StorageInterface)

    # Active storage fallback check
    active_storage = get_storage()
    assert isinstance(active_storage, StorageInterface)
    # Since AWS credentials are not set, it must cleanly provide LocalStorage
    assert "Local Development Mode" in active_storage.get_mode_name()


# 10. AGENT TOOL EXECUTION PIPELINE TEST
def test_agent_tool_execution():
    img_bytes = create_test_image_bytes(color="yellow")
    storage = get_storage()
    img_path = storage.save_image(img_bytes, "sparking_lamp.jpg")

    # Run analysis pipeline
    analysis = civic_agent.analyze_incident(
        image_path=img_path,
        user_description="Streetlight flickering and emitting sparks near entrance",
        location="Campus Gate"
    )
    assert analysis.category == CategoryEnum.ELECTRICAL
    assert analysis.priority == PriorityEnum.HIGH
    assert len(analysis.agent_steps) >= 4
    
    step_tools = [s.tool for s in analysis.agent_steps]
    assert "analyze_issue" in step_tools
    assert "classify_issue" in step_tools
    assert "determine_priority" in step_tools

    # Run submission pipeline
    sub = civic_agent.submit_and_persist_case(
        title=analysis.title,
        description="Streetlight flickering and emitting sparks near entrance",
        category=analysis.category,
        priority=analysis.priority,
        location="Campus Gate",
        image_path=img_path,
        reason=analysis.reason
    )
    assert "case_id" in sub
    assert sub["status"] == CaseStatusEnum.SUBMITTED.value
    assert len(sub["agent_steps"]) >= 2
    
    # Verify persisted in database and queryable
    persisted = storage.get_case(sub["case_id"])
    assert persisted is not None
    assert persisted.case_id == sub["case_id"]
