import logging
import uuid
from typing import Optional, List
from datetime import datetime, timezone
from backend.storage.interface import StorageInterface
from backend.models.case import CaseModel, CaseStatusEnum, CategoryEnum, PriorityEnum
from backend.config import settings

logger = logging.getLogger(__name__)

class AWSStorage(StorageInterface):
    """
    AWS Cloud Storage Implementation.
    - Images: Amazon Simple Storage Service (S3).
    - Cases: Amazon DynamoDB.
    Activated when AWS credentials and bucket/table are configured.
    """

    def __init__(
        self,
        bucket_name: Optional[str] = None,
        table_name: Optional[str] = None,
        region: Optional[str] = None
    ):
        import boto3
        from botocore.config import Config

        self.bucket_name = bucket_name or settings.S3_BUCKET_NAME
        self.table_name = table_name or settings.DYNAMODB_TABLE_NAME
        self.region = region or settings.AWS_REGION

        # Client configuration with timeout guards
        boto_config = Config(
            region_name=self.region,
            connect_timeout=5,
            read_timeout=5,
            retries={"max_attempts": 2}
        )

        session_kwargs = {
            "aws_access_key_id": settings.AWS_ACCESS_KEY_ID,
            "aws_secret_access_key": settings.AWS_SECRET_ACCESS_KEY,
            "region_name": self.region
        }
        if settings.AWS_SESSION_TOKEN:
            session_kwargs["aws_session_token"] = settings.AWS_SESSION_TOKEN

        self.session = boto3.Session(**session_kwargs)
        self.s3_client = self.session.client("s3", config=boto_config)
        self.dynamodb = self.session.resource("dynamodb", config=boto_config)
        self.table = self.dynamodb.Table(self.table_name)

    def test_connection(self) -> bool:
        """
        Quick check to verify credentials and bucket/table access.
        """
        try:
            if self.bucket_name:
                self.s3_client.head_bucket(Bucket=self.bucket_name)
            if self.table_name:
                self.table.load()
            return True
        except Exception as e:
            logger.warning(f"AWS Storage connectivity test failed: {e}")
            return False

    def save_image(self, file_bytes: bytes, filename: str, content_type: str = "image/jpeg") -> str:
        unique_id = uuid.uuid4().hex[:12]
        ext = filename.split(".")[-1] if "." in filename else "jpg"
        key = f"civicfix/cases/{unique_id}.{ext}"

        self.s3_client.put_object(
            Bucket=self.bucket_name,
            Key=key,
            Body=file_bytes,
            ContentType=content_type
        )
        return f"https://{self.bucket_name}.s3.{self.region}.amazonaws.com/{key}"

    def save_case(self, case: CaseModel) -> bool:
        item = {
            "case_id": case.case_id,
            "title": case.title,
            "description": case.description,
            "category": case.category.value if hasattr(case.category, "value") else str(case.category),
            "priority": case.priority.value if hasattr(case.priority, "value") else str(case.priority),
            "location": case.location,
            "image_path": case.image_path,
            "status": case.status.value if hasattr(case.status, "value") else str(case.status),
            "reason": case.reason or "",
            "created_at": case.created_at,
            "updated_at": case.updated_at
        }
        self.table.put_item(Item=item)
        return True

    def get_case(self, case_id: str) -> Optional[CaseModel]:
        response = self.table.get_item(Key={"case_id": case_id.strip()})
        item = response.get("Item")
        if not item:
            return None
        return self._item_to_model(item)

    def list_cases(self, limit: int = 20) -> List[CaseModel]:
        response = self.table.scan(Limit=limit)
        items = response.get("Items", [])
        # Sort descending by created_at
        sorted_items = sorted(items, key=lambda x: x.get("created_at", ""), reverse=True)
        return [self._item_to_model(item) for item in sorted_items]

    def update_case_status(self, case_id: str, new_status: CaseStatusEnum) -> bool:
        now = datetime.now(timezone.utc).isoformat()
        response = self.table.update_item(
            Key={"case_id": case_id.strip()},
            UpdateExpression="SET #st = :val, updated_at = :upd",
            ExpressionAttributeNames={"#st": "status"},
            ExpressionAttributeValues={
                ":val": new_status.value if hasattr(new_status, "value") else str(new_status),
                ":upd": now
            },
            ReturnValues="UPDATED_NEW"
        )
        return bool(response.get("Attributes"))

    def get_mode_name(self) -> str:
        return f"AWS Cloud Mode (S3: {self.bucket_name} | DynamoDB: {self.table_name})"

    def _item_to_model(self, item: dict) -> CaseModel:
        return CaseModel(
            case_id=item["case_id"],
            title=item["title"],
            description=item["description"],
            category=CategoryEnum(item["category"]),
            priority=PriorityEnum(item["priority"]),
            location=item["location"],
            image_path=item["image_path"],
            status=CaseStatusEnum(item["status"]),
            reason=item.get("reason", ""),
            created_at=item["created_at"],
            updated_at=item["updated_at"]
        )
