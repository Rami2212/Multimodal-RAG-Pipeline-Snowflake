from __future__ import annotations

from typing import List, Tuple

from .config import Settings
from .utils import escape_sql_string

MAX_CONTEXT_TOKENS = 4000


def retrieve_context(session, query: str, settings: Settings, top_k: int = 5, source_filter: str | None = None):
    query_escaped = escape_sql_string(query)
    filter_clause = ""
    if source_filter:
        filter_clause = f"AND source_type = '{source_filter}'"

    return session.sql(
        f"""
        WITH query_embedding AS (
            SELECT AI_EMBED(
                '{settings.embedding_model}',
                '{query_escaped}'
            ) AS embedding
        )
        SELECT
            content_id,
            source_type,
            meeting_id,
            meeting_part,
            content_text,
            source_reference,
            VECTOR_COSINE_SIMILARITY(text_embedding, q.embedding) AS similarity_score
        FROM multimodal_content m, query_embedding q
        WHERE text_embedding IS NOT NULL
        {filter_clause}
        ORDER BY similarity_score DESC
        LIMIT {top_k}
        """
    ).collect()


def build_context_with_token_limit(
    session,
    results,
    settings: Settings,
    max_tokens: int = MAX_CONTEXT_TOKENS,
) -> Tuple[str, List[str], int]:
    context_parts: List[str] = []
    included_sources: List[str] = []
    current_tokens = 0

    for row in results:
        content_piece = (
            f"[{row['SOURCE_TYPE']}] {row['SOURCE_REFERENCE']}:\n"
            f"{row['CONTENT_TEXT']}\n"
        )

        content_piece_escaped = escape_sql_string(content_piece)
        token_count_result = session.sql(
            f"""
            SELECT AI_COUNT_TOKENS(
                '{settings.token_count_provider}',
                '{settings.llm_model}',
                '{content_piece_escaped}'
            ) AS token_count
            """
        ).collect()

        piece_tokens = token_count_result[0]["TOKEN_COUNT"]

        if current_tokens + piece_tokens > max_tokens:
            break

        context_parts.append(content_piece)
        included_sources.append(row["SOURCE_REFERENCE"])
        current_tokens += piece_tokens

    context_string = "\n---\n".join(context_parts)
    return context_string, included_sources, current_tokens


def generate_rag_response(session, query: str, context: str, sources: List[str], settings: Settings) -> str:
    source_list = "\n".join([f"- {s}" for s in sources])

    prompt = f"""You are a helpful assistant answering questions about meeting content.
Use ONLY the provided context to answer the question. If the context doesn't contain
enough information to answer, say so.

Include citations in your response using the source references provided.
Format citations as [Source: reference].

CONTEXT:
{context}

AVAILABLE SOURCES FOR CITATION:
{source_list}

QUESTION: {query}

ANSWER:"""

    prompt_escaped = escape_sql_string(prompt)
    response = session.sql(
        f"""
        SELECT SNOWFLAKE.CORTEX.COMPLETE(
            '{settings.llm_model}',
            '{prompt_escaped}'
        ) AS response
        """
    ).collect()

    return response[0]["RESPONSE"]


def multimodal_rag(
    session,
    query: str,
    settings: Settings,
    top_k: int = 10,
    source_filter: str | None = None,
    max_tokens: int = MAX_CONTEXT_TOKENS,
):
    results = retrieve_context(session, query, settings, top_k=top_k, source_filter=source_filter)

    if not results:
        return {
            "response": "No relevant content found for your query.",
            "sources": [],
            "tokens_used": 0,
        }

    context, sources, tokens = build_context_with_token_limit(
        session, results, settings, max_tokens=max_tokens
    )
    response = generate_rag_response(session, query, context, sources, settings)

    return {
        "response": response,
        "sources": sources,
        "tokens_used": tokens,
        "source_filter": source_filter,
    }
