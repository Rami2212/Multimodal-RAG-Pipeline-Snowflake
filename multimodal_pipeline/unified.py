from __future__ import annotations

from .config import Settings
from .tables import create_multimodal_content_table
from .utils import get_schema_name


def build_multimodal_content(session, root, settings: Settings) -> None:
    schema_name = get_schema_name(session)
    create_multimodal_content_table(root, settings, schema_name)

    session.sql("TRUNCATE TABLE IF EXISTS multimodal_content").collect()

    session.sql(
        f"""
        INSERT INTO multimodal_content
        SELECT
            chunk_id AS content_id,
            'AUDIO' AS source_type,
            meeting_id,
            meeting_part,
            chunk_text AS content_text,
            CONCAT('Audio transcript chunk ', chunk_index, ' from meeting ', meeting_id, meeting_part) AS source_reference,
            text_embedding
        FROM {schema_name}.transcript_chunks
        WHERE text_embedding IS NOT NULL
        """
    ).collect()

    session.sql(
        f"""
        INSERT INTO multimodal_content
        SELECT
            CONCAT(meeting_id, '_', meeting_part, '_', slide_filename) AS content_id,
            'SLIDE' AS source_type,
            meeting_id,
            meeting_part,
            extracted_text AS content_text,
            CONCAT('Slide ', slide_filename, ' from meeting ', meeting_id, meeting_part) AS source_reference,
            text_embedding
        FROM {schema_name}.slides_ocr
        WHERE text_embedding IS NOT NULL
        """
    ).collect()

    session.sql(
        f"""
        INSERT INTO multimodal_content
        SELECT
            CONCAT(meeting_id, '_', meeting_part, '_video_', start_time) AS content_id,
            'VIDEO' AS source_type,
            meeting_id,
            meeting_part,
            description AS content_text,
            CONCAT('Video segment ', start_time, '-', end_time, ' from meeting ', meeting_id, meeting_part) AS source_reference,
            text_embedding
        FROM {settings.shared_schema}.video_analysis
        WHERE text_embedding IS NOT NULL
        """
    ).collect()
