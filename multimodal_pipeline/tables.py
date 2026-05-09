from __future__ import annotations

from .config import Settings


def _require_snowflake_tables():
    try:
        from snowflake.core import CreateMode  # type: ignore
        from snowflake.core.schema import Schema  # type: ignore
        from snowflake.core.table import Table, TableColumn  # type: ignore
    except ImportError as exc:  # pragma: no cover - dependency guarded
        raise RuntimeError(
            "Snowflake dependencies are not installed. Install requirements.txt first."
        ) from exc
    return CreateMode, Schema, Table, TableColumn


def ensure_schema(root, settings: Settings, schema_name: str) -> None:
    CreateMode, Schema, _, _ = _require_snowflake_tables()
    schema = Schema(name=schema_name)
    root.databases[settings.database].schemas.create(schema, mode=CreateMode.if_not_exists)


def create_audio_transcripts_table(root, settings: Settings, schema_name: str) -> None:
    CreateMode, _, Table, TableColumn = _require_snowflake_tables()
    table = Table(
        name="audio_transcripts",
        columns=[
            TableColumn(name="meeting_id", datatype="STRING"),
            TableColumn(name="meeting_part", datatype="STRING"),
            TableColumn(name="audio_file_path", datatype="STRING"),
            TableColumn(name="transcript_text", datatype="STRING"),
            TableColumn(name="audio_duration", datatype="FLOAT"),
        ],
    )
    root.databases[settings.database].schemas[schema_name].tables.create(
        table, mode=CreateMode.or_replace
    )


def create_slides_ocr_table(root, settings: Settings, schema_name: str) -> None:
    CreateMode, _, Table, TableColumn = _require_snowflake_tables()
    table = Table(
        name="slides_ocr",
        columns=[
            TableColumn(name="meeting_id", datatype="STRING"),
            TableColumn(name="meeting_part", datatype="STRING"),
            TableColumn(name="slide_filename", datatype="STRING"),
            TableColumn(name="slide_file_path", datatype="STRING"),
            TableColumn(name="extracted_text", datatype="STRING"),
        ],
    )
    root.databases[settings.database].schemas[schema_name].tables.create(
        table, mode=CreateMode.or_replace
    )


def create_transcript_chunks_table(root, settings: Settings, schema_name: str) -> None:
    CreateMode, _, Table, TableColumn = _require_snowflake_tables()
    table = Table(
        name="transcript_chunks",
        columns=[
            TableColumn(name="chunk_id", datatype="STRING"),
            TableColumn(name="meeting_id", datatype="STRING"),
            TableColumn(name="meeting_part", datatype="STRING"),
            TableColumn(name="chunk_index", datatype="INTEGER"),
            TableColumn(name="chunk_text", datatype="STRING"),
        ],
    )
    root.databases[settings.database].schemas[schema_name].tables.create(
        table, mode=CreateMode.or_replace
    )


def create_multimodal_content_table(root, settings: Settings, schema_name: str) -> None:
    CreateMode, _, Table, TableColumn = _require_snowflake_tables()
    table = Table(
        name="multimodal_content",
        columns=[
            TableColumn(name="content_id", datatype="STRING"),
            TableColumn(name="source_type", datatype="STRING"),
            TableColumn(name="meeting_id", datatype="STRING"),
            TableColumn(name="meeting_part", datatype="STRING"),
            TableColumn(name="content_text", datatype="STRING"),
            TableColumn(name="source_reference", datatype="STRING"),
            TableColumn(name="text_embedding", datatype="VECTOR(FLOAT, 768)"),
        ],
    )
    root.databases[settings.database].schemas[schema_name].tables.create(
        table, mode=CreateMode.or_replace
    )
