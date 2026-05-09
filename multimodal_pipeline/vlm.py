from __future__ import annotations

from .config import Settings
from .utils import escape_sql_string, get_schema_name


def segment_duration_analysis(session, settings: Settings):
    from snowflake.snowpark import functions as F  # type: ignore

    video_df = session.table(f"{settings.shared_schema}.video_analysis")
    return (
        video_df.select(
            "meeting_id",
            "meeting_part",
            F.datediff("second", F.col("start_time"), F.col("end_time")).alias("duration_sec"),
        )
        .group_by("meeting_id", "meeting_part")
        .agg(
            F.count("*").alias("segment_count"),
            F.avg(F.col("duration_sec")).alias("avg_segment_duration_sec"),
            F.sum(F.col("duration_sec")).alias("total_video_duration_sec"),
        )
        .sort("meeting_id", "meeting_part")
        .collect()
    )


def filter_segments_by_time(session, settings: Settings, end_time: str = "00:05:00"):
    from snowflake.snowpark import functions as F  # type: ignore

    video_df = session.table(f"{settings.shared_schema}.video_analysis")
    return (
        video_df.filter(F.col("start_time") < end_time)
        .select(
            "meeting_id",
            "meeting_part",
            "start_time",
            "end_time",
            F.left(F.col("description"), 80).alias("description_preview"),
        )
        .sort("meeting_id", "meeting_part", "start_time")
        .collect()
    )


def cross_modal_keyword_search(session, settings: Settings, topic: str, limit: int = 3):
    topic_escaped = escape_sql_string(topic.lower())
    schema_name = get_schema_name(session)
    return session.sql(
        f"""
        SELECT DISTINCT source, meeting_id, meeting_part, content FROM (
            SELECT 'AUDIO' AS source, meeting_id, meeting_part, chunk_text AS content
            FROM {schema_name}.transcript_chunks
            WHERE LOWER(chunk_text) LIKE '%{topic_escaped}%'
            LIMIT {limit}
        ) UNION ALL SELECT * FROM (
            SELECT 'SLIDE' AS source, meeting_id, meeting_part, extracted_text AS content
            FROM {schema_name}.slides_ocr
            WHERE LOWER(extracted_text) LIKE '%{topic_escaped}%'
            LIMIT {limit}
        ) UNION ALL SELECT * FROM (
            SELECT 'VIDEO' AS source, meeting_id, meeting_part, description AS content
            FROM {settings.shared_schema}.video_analysis
            WHERE LOWER(description) LIKE '%{topic_escaped}%'
            LIMIT {limit}
        )
        ORDER BY source, meeting_id, meeting_part
        """
    ).collect()


def combined_time_semantic_query(session, settings: Settings, query: str, time_cutoff: str, similarity_threshold: float = 0.3):
    query_escaped = escape_sql_string(query)
    return session.sql(
        f"""
        SELECT
            meeting_id,
            meeting_part,
            start_time,
            end_time,
            LEFT(description, 80) AS description_preview,
            ROUND(similarity, 3) AS similarity
        FROM (
            SELECT
                *,
                VECTOR_COSINE_SIMILARITY(
                    text_embedding,
                    AI_EMBED('{settings.embedding_model}', '{query_escaped}')
                ) AS similarity
            FROM {settings.shared_schema}.video_analysis
            WHERE text_embedding IS NOT NULL
        )
        WHERE start_time < '{time_cutoff}'
          AND similarity > {similarity_threshold}
        ORDER BY similarity DESC
        LIMIT 5
        """
    ).collect()


def time_based_aggregation(session, settings: Settings, query: str, similarity_threshold: float = 0.7):
    query_escaped = escape_sql_string(query)
    return session.sql(
        f"""
        SELECT
            ROUND(SUM(TIMESTAMPDIFF(SECOND, start_time, end_time)) / 60.0, 1) AS total_minutes,
            COUNT(*) AS segment_count
        FROM (
            SELECT
                *,
                VECTOR_COSINE_SIMILARITY(
                    text_embedding,
                    AI_EMBED('{settings.embedding_model}', '{query_escaped}')
                ) AS similarity
            FROM {settings.shared_schema}.video_analysis
            WHERE text_embedding IS NOT NULL
        )
        WHERE similarity > {similarity_threshold}
        """
    ).collect()
