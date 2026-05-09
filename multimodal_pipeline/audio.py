from __future__ import annotations

from .config import Settings
from .tables import create_audio_transcripts_table
from .utils import get_schema_name


def transcribe_audio(session, root, settings: Settings) -> None:
    schema_name = get_schema_name(session)
    create_audio_transcripts_table(root, settings, schema_name)

    meeting_id = settings.meeting_id
    for part in settings.meeting_parts:
        audio_path = (
            f"@{settings.stage}/amicorpus/{meeting_id}{part}/audio/"
            f"{meeting_id}{part}.Mix-Headset.wav"
        )

        insert_query = f"""
        INSERT INTO audio_transcripts
        SELECT
            '{meeting_id}' AS meeting_id,
            '{part}' AS meeting_part,
            '{audio_path}' AS audio_file_path,
            SNOWFLAKE.CORTEX.AI_TRANSCRIBE(
                TO_FILE('{audio_path}')
            ):text::STRING AS transcript_text,
            SNOWFLAKE.CORTEX.AI_TRANSCRIBE(
                TO_FILE('{audio_path}')
            ):audio_duration::FLOAT AS audio_duration
        """

        session.sql(insert_query).collect()
