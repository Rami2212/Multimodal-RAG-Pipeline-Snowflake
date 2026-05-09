from __future__ import annotations

from .config import Settings
from .tables import create_transcript_chunks_table
from .utils import get_schema_name


def chunk_transcripts(session, root, settings: Settings) -> None:
    from snowflake.snowpark import functions as F  # type: ignore
    schema_name = get_schema_name(session)
    create_transcript_chunks_table(root, settings, schema_name)
    session.sql("TRUNCATE TABLE IF EXISTS transcript_chunks").collect()

    transcripts_df = session.table("audio_transcripts")

    for part in settings.meeting_parts:
        rows = (
            transcripts_df.filter(F.col("meeting_part") == part)
            .select("meeting_id", "meeting_part", "transcript_text")
            .collect()
        )

        for row in rows:
            text = row["TRANSCRIPT_TEXT"]
            meeting_id = row["MEETING_ID"]
            meeting_part = row["MEETING_PART"]

            chunks = []
            chunk_idx = 0
            index = 0

            while index < len(text):
                chunk = text[index : index + settings.chunk_size]
                chunks.append(
                    (
                        f"{meeting_id}_{meeting_part}_{chunk_idx}",
                        meeting_id,
                        meeting_part,
                        chunk_idx,
                        chunk,
                    )
                )
                chunk_idx += 1
                index += settings.chunk_size - settings.overlap

            if chunks:
                chunk_df = session.create_dataframe(
                    chunks,
                    schema=[
                        "chunk_id",
                        "meeting_id",
                        "meeting_part",
                        "chunk_index",
                        "chunk_text",
                    ],
                )
                chunk_df.write.save_as_table("transcript_chunks", mode="append")
