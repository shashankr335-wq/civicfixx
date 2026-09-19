import os
from pathlib import Path
from dotenv import load_dotenv

# Base Directory of CivicFix
BASE_DIR = Path(__file__).resolve().parent.parent

# Load .env if present
load_dotenv(BASE_DIR / ".env")

class Settings:
    # Base Directory
    BASE_DIR: Path = BASE_DIR

    # App Info
    PROJECT_NAME: str = "CivicFix"
    VERSION: str = "1.0.0"
    DESCRIPTION: str = "Agentic Civic-Problem Reporting Platform powered by AWS Strands Agents SDK"

    # Server Settings
    HOST: str = os.getenv("HOST", "127.0.0.1")
    PORT: int = int(os.getenv("PORT", "8000"))

    # AI Model Configuration
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "").strip()
    GEMINI_MODEL_ID: str = os.getenv("GEMINI_MODEL_ID", "gemini-2.5-flash").strip()
    DEMO_MODE: bool = os.getenv("DEMO_MODE", "true").strip().lower() in ("true", "1", "yes")

    # AWS Credentials & Resources
    AWS_ACCESS_KEY_ID: str = os.getenv("AWS_ACCESS_KEY_ID", "").strip()
    AWS_SECRET_ACCESS_KEY: str = os.getenv("AWS_SECRET_ACCESS_KEY", "").strip()
    AWS_SESSION_TOKEN: str = os.getenv("AWS_SESSION_TOKEN", "").strip()
    AWS_REGION: str = os.getenv("AWS_REGION", "ap-south-1").strip()
    S3_BUCKET_NAME: str = os.getenv("S3_BUCKET_NAME", "").strip()
    DYNAMODB_TABLE_NAME: str = os.getenv("DYNAMODB_TABLE_NAME", "CivicFixCases").strip()

    # Storage Paths
    UPLOADS_DIR: Path = BASE_DIR / "uploads"
    DATABASE_DIR: Path = BASE_DIR / "backend" / "database"
    SQLITE_DB_PATH: Path = DATABASE_DIR / "civicfix.db"

    # Security & File Limits
    MAX_UPLOAD_SIZE_BYTES: int = 10 * 1024 * 1024  # 10 MB
    ALLOWED_EXTENSIONS: set = {".jpg", ".jpeg", ".png", ".webp"}
    ALLOWED_MIME_TYPES: set = {
        "image/jpeg",
        "image/jpg",
        "image/png",
        "image/webp"
    }

    @property
    def has_gemini_key(self) -> bool:
        return bool(self.GEMINI_API_KEY and not self.GEMINI_API_KEY.startswith("YOUR_"))

    @property
    def has_aws_credentials(self) -> bool:
        return bool(
            self.AWS_ACCESS_KEY_ID 
            and self.AWS_SECRET_ACCESS_KEY
            and not self.AWS_ACCESS_KEY_ID.startswith("YOUR_")
            and (self.S3_BUCKET_NAME or self.DYNAMODB_TABLE_NAME)
        )

    @property
    def storage_mode(self) -> str:
        return "AWS Cloud Mode (S3 + DynamoDB)" if self.has_aws_credentials else "Local Development Mode (SQLite + Local Storage)"

    def get_system_status(self) -> dict:
        return {
            "app_name": self.PROJECT_NAME,
            "version": self.VERSION,
            "orchestrator": "AWS Strands Agents SDK",
            "model_provider": "Google Gemini" if self.has_gemini_key else "Deterministic Engine (Demo Mode)",
            "gemini_configured": self.has_gemini_key,
            "aws_cloud_configured": self.has_aws_credentials,
            "storage_mode": self.storage_mode,
            "demo_mode": self.DEMO_MODE,
            "aws_region": self.AWS_REGION if self.has_aws_credentials else "N/A (Local Mode)",
            "uploads_dir": str(self.UPLOADS_DIR),
        }

settings = Settings()

# Ensure local directories exist
settings.UPLOADS_DIR.mkdir(parents=True, exist_ok=True)
settings.DATABASE_DIR.mkdir(parents=True, exist_ok=True)
