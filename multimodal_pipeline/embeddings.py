from __future__ import annotations

from .config import Settings


def add_transcript_embeddings(session, settings: Settings) -> None:
    session.sql(
        """
        ALTER TABLE transcript_chunks
        ADD COLUMN IF NOT EXISTS text_embedding VECTOR(FLOAT, 768)
        """
    ).collect()

    session.sql(
        f"""
        UPDATE transcript_chunks
        SET text_embedding = AI_EMBED(
            '{settings.embedding_model}',
            chunk_text
        )
        WHERE chunk_text IS NOT NULL
        """
    ).collect()


def add_slide_embeddings(session, settings: Settings) -> None:
    session.sql(
        """
        ALTER TABLE slides_ocr
        ADD COLUMN IF NOT EXISTS text_embedding VECTOR(FLOAT, 768)
        """
    ).collect()

    session.sql(
        f"""
        UPDATE slides_ocr
        SET text_embedding = AI_EMBED(
            '{settings.embedding_model}',
            extracted_text
        )
        WHERE extracted_text IS NOT NULL
        """
    ).collect()
