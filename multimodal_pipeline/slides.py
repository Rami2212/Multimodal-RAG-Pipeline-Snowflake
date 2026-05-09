from __future__ import annotations

from .config import Settings
from .tables import create_slides_ocr_table
from .utils import get_schema_name


def ocr_slides(session, root, settings: Settings) -> None:
    schema_name = get_schema_name(session)
    create_slides_ocr_table(root, settings, schema_name)

    meeting_id = settings.meeting_id
    for part in settings.meeting_parts:
        insert_query = f"""
        INSERT INTO slides_ocr
        SELECT
            '{meeting_id}' AS meeting_id,
            '{part}' AS meeting_part,
            SPLIT_PART(relative_path, '/', -1) AS slide_filename,
            relative_path AS slide_file_path,
            TO_VARCHAR(
                SNOWFLAKE.CORTEX.AI_PARSE_DOCUMENT(
                    TO_FILE('@{settings.stage}/' || relative_path),
                    OBJECT_CONSTRUCT('mode', 'LAYOUT')
                )
            ) AS extracted_text
        FROM DIRECTORY(@{settings.stage})
        WHERE relative_path LIKE 'amicorpus/{meeting_id}{part}/slides/%.jpg'
        """

        session.sql(insert_query).collect()
