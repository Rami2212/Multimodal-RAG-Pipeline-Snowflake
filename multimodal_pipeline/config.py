from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Optional
import os


def _load_dotenv() -> None:
    try:
        from dotenv import load_dotenv  # type: ignore
    except ImportError:
        return
    load_dotenv(override=True)


@dataclass
class Settings:
    account: str
    user: str
    pat: str
    role: str
    warehouse: str
    database: str
    shared_schema: str = "shared"
    internal_stage: Optional[str] = None
    meeting_id: str = "ES2008"
    meeting_parts: List[str] = field(default_factory=lambda: ["a", "b", "c", "d"])
    chunk_size: int = 500
    overlap: int = 50
    embedding_model: str = "snowflake-arctic-embed-m"
    llm_model: str = "claude-4-sonnet"
    token_count_provider: str = "ai_complete"

    @property
    def stage(self) -> str:
        return self.internal_stage or f"{self.shared_schema}.int_multimodal_data_files"


def _parse_meeting_parts(raw_parts: str | None) -> List[str]:
    if not raw_parts:
        return ["a", "b", "c", "d"]
    return [part.strip() for part in raw_parts.split(",") if part.strip()]


def from_env() -> Settings:
    _load_dotenv()

    required_vars = {
        "SNOWFLAKE_ACCOUNT": os.getenv("SNOWFLAKE_ACCOUNT"),
        "SNOWFLAKE_USER": os.getenv("SNOWFLAKE_USER"),
        "SNOWFLAKE_PAT": os.getenv("SNOWFLAKE_PAT"),
        "SNOWFLAKE_ROLE": os.getenv("SNOWFLAKE_ROLE"),
        "SNOWFLAKE_WAREHOUSE": os.getenv("SNOWFLAKE_WAREHOUSE"),
        "SNOWFLAKE_DATABASE": os.getenv("SNOWFLAKE_DATABASE"),
    }

    missing = [key for key, value in required_vars.items() if not value]
    if missing:
        missing_vars = ", ".join(missing)
        raise ValueError(f"Missing required environment variables: {missing_vars}")

    meeting_id = os.getenv("MEETING_ID", "ES2008")
    meeting_parts = _parse_meeting_parts(os.getenv("MEETING_PARTS"))

    return Settings(
        account=required_vars["SNOWFLAKE_ACCOUNT"],
        user=required_vars["SNOWFLAKE_USER"],
        pat=required_vars["SNOWFLAKE_PAT"],
        role=required_vars["SNOWFLAKE_ROLE"],
        warehouse=required_vars["SNOWFLAKE_WAREHOUSE"],
        database=required_vars["SNOWFLAKE_DATABASE"],
        shared_schema=os.getenv("SNOWFLAKE_SHARED_SCHEMA", "shared"),
        internal_stage=os.getenv("SNOWFLAKE_INTERNAL_STAGE"),
        meeting_id=meeting_id,
        meeting_parts=meeting_parts,
        chunk_size=int(os.getenv("CHUNK_SIZE", "500")),
        overlap=int(os.getenv("CHUNK_OVERLAP", "50")),
        embedding_model=os.getenv("EMBEDDING_MODEL", "snowflake-arctic-embed-m"),
        llm_model=os.getenv("LLM_MODEL", "claude-4-sonnet"),
        token_count_provider=os.getenv("TOKEN_COUNT_PROVIDER", "ai_complete"),
    )
