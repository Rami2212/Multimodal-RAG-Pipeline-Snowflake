from __future__ import annotations

from .config import Settings
from .utils import escape_sql_string, get_schema_name


def semantic_search_audio(session, query: str, settings: Settings, top_k: int = 5):
    query_escaped = escape_sql_string(query)
    schema_name = get_schema_name(session)
    return session.sql(
        f"""
        WITH query_embedding AS (
            SELECT AI_EMBED(
                '{settings.embedding_model}',
                '{query_escaped}'
            ) AS embedding
        )
        SELECT
            c.chunk_id,
            c.meeting_id,
            c.meeting_part,
            LEFT(c.chunk_text, 500) AS chunk_preview,
            VECTOR_COSINE_SIMILARITY(c.text_embedding, q.embedding) AS similarity_score
        FROM {schema_name}.transcript_chunks c, query_embedding q
        WHERE c.text_embedding IS NOT NULL
        ORDER BY similarity_score DESC
        LIMIT {top_k}
        """
    ).collect()


def semantic_search_slides(session, query: str, settings: Settings, top_k: int = 5):
    query_escaped = escape_sql_string(query)
    schema_name = get_schema_name(session)
    return session.sql(
        f"""
        WITH query_embedding AS (
            SELECT AI_EMBED(
                '{settings.embedding_model}',
                '{query_escaped}'
            ) AS embedding
        )
        SELECT
            s.meeting_id,
            s.meeting_part,
            s.slide_filename,
            LEFT(s.extracted_text, 500) AS text_preview,
            VECTOR_COSINE_SIMILARITY(s.text_embedding, q.embedding) AS similarity_score
        FROM {schema_name}.slides_ocr s, query_embedding q
        WHERE s.text_embedding IS NOT NULL
        ORDER BY similarity_score DESC
        LIMIT {top_k}
        """
    ).collect()


def semantic_search_video(session, query: str, settings: Settings, top_k: int = 5):
    query_escaped = escape_sql_string(query)
    return session.sql(
        f"""
        WITH query_embedding AS (
            SELECT AI_EMBED(
                '{settings.embedding_model}',
                '{query_escaped}'
            ) AS embedding
        )
        SELECT
            meeting_id,
            meeting_part,
            start_time,
            end_time,
            LEFT(description, 60) AS description_preview,
            ROUND(VECTOR_COSINE_SIMILARITY(text_embedding, q.embedding), 3) AS similarity
        FROM {settings.shared_schema}.video_analysis, query_embedding q
        WHERE text_embedding IS NOT NULL
        ORDER BY similarity DESC
        LIMIT {top_k}
        """
    ).collect()


def cross_modal_semantic_search(session, query: str, settings: Settings, top_k: int = 10):
    query_escaped = escape_sql_string(query)
    schema_name = get_schema_name(session)
    return session.sql(
        f"""
        WITH query_embedding AS (
            SELECT AI_EMBED('{settings.embedding_model}', '{query_escaped}') AS embedding
        )
        SELECT DISTINCT * FROM (
            SELECT
                'AUDIO' AS source,
                meeting_id, meeting_part,
                LEFT(chunk_text, 60) AS content_preview,
                ROUND(VECTOR_COSINE_SIMILARITY(text_embedding, q.embedding), 3) AS similarity
            FROM {schema_name}.transcript_chunks, query_embedding q
            WHERE text_embedding IS NOT NULL

            UNION ALL

            SELECT
                'SLIDE' AS source,
                meeting_id, meeting_part,
                LEFT(extracted_text, 60) AS content_preview,
                ROUND(VECTOR_COSINE_SIMILARITY(text_embedding, q.embedding), 3) AS similarity
            FROM {schema_name}.slides_ocr, query_embedding q
            WHERE text_embedding IS NOT NULL

            UNION ALL

            SELECT
                'VIDEO' AS source,
                meeting_id, meeting_part,
                LEFT(description, 60) AS content_preview,
                ROUND(VECTOR_COSINE_SIMILARITY(text_embedding, q.embedding), 3) AS similarity
            FROM {settings.shared_schema}.video_analysis, query_embedding q
            WHERE text_embedding IS NOT NULL
        )
        ORDER BY similarity DESC
        LIMIT {top_k}
        """
    ).collect()
