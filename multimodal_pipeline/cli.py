from __future__ import annotations

import argparse
import json
from typing import List

from .config import Settings, from_env
from .session import create_session_and_root
from .tables import ensure_schema
from .utils import get_schema_name
from .audio import transcribe_audio
from .slides import ocr_slides
from .chunking import chunk_transcripts
from .embeddings import add_slide_embeddings, add_transcript_embeddings
from .unified import build_multimodal_content
from .search import (
    semantic_search_audio,
    semantic_search_slides,
    semantic_search_video,
    cross_modal_semantic_search,
)
from .rag import multimodal_rag
from .vlm import (
    segment_duration_analysis,
    filter_segments_by_time,
    cross_modal_keyword_search,
    combined_time_semantic_query,
    time_based_aggregation,
)


def _parse_parts(parts_raw: str | None) -> List[str] | None:
    if not parts_raw:
        return None
    return [part.strip() for part in parts_raw.split(",") if part.strip()]


def _apply_overrides(settings: Settings, args: argparse.Namespace) -> Settings:
    if getattr(args, "meeting_id", None):
        settings.meeting_id = args.meeting_id
    if getattr(args, "meeting_parts", None):
        settings.meeting_parts = _parse_parts(args.meeting_parts) or settings.meeting_parts
    return settings


def _init_session(settings: Settings):
    session, root = create_session_and_root(settings)
    schema_name = get_schema_name(session)
    ensure_schema(root, settings, schema_name)
    session.use_schema(schema_name)
    return session, root


def cmd_init_schema(args: argparse.Namespace) -> None:
    settings = _apply_overrides(from_env(), args)
    session, _ = _init_session(settings)
    print(f"Using schema: {settings.database}.{get_schema_name(session)}")


def cmd_transcribe_audio(args: argparse.Namespace) -> None:
    settings = _apply_overrides(from_env(), args)
    session, root = _init_session(settings)
    transcribe_audio(session, root, settings)
    print("Audio transcription completed.")


def cmd_ocr_slides(args: argparse.Namespace) -> None:
    settings = _apply_overrides(from_env(), args)
    session, root = _init_session(settings)
    ocr_slides(session, root, settings)
    print("Slide OCR completed.")


def cmd_chunk_transcripts(args: argparse.Namespace) -> None:
    settings = _apply_overrides(from_env(), args)
    session, root = _init_session(settings)
    chunk_transcripts(session, root, settings)
    print("Transcript chunking completed.")


def cmd_embed(args: argparse.Namespace) -> None:
    settings = _apply_overrides(from_env(), args)
    session, _ = _init_session(settings)
    add_transcript_embeddings(session, settings)
    add_slide_embeddings(session, settings)
    print("Embeddings generated for transcripts and slides.")


def cmd_build_unified(args: argparse.Namespace) -> None:
    settings = _apply_overrides(from_env(), args)
    session, root = _init_session(settings)
    build_multimodal_content(session, root, settings)
    print("Unified multimodal content table built.")


def cmd_search_audio(args: argparse.Namespace) -> None:
    settings = _apply_overrides(from_env(), args)
    session, _ = _init_session(settings)
    results = semantic_search_audio(session, args.query, settings, top_k=args.top_k)
    print(json.dumps(results, default=str, indent=2))


def cmd_search_slides(args: argparse.Namespace) -> None:
    settings = _apply_overrides(from_env(), args)
    session, _ = _init_session(settings)
    results = semantic_search_slides(session, args.query, settings, top_k=args.top_k)
    print(json.dumps(results, default=str, indent=2))


def cmd_search_video(args: argparse.Namespace) -> None:
    settings = _apply_overrides(from_env(), args)
    session, _ = _init_session(settings)
    results = semantic_search_video(session, args.query, settings, top_k=args.top_k)
    print(json.dumps(results, default=str, indent=2))


def cmd_search_cross(args: argparse.Namespace) -> None:
    settings = _apply_overrides(from_env(), args)
    session, _ = _init_session(settings)
    results = cross_modal_semantic_search(session, args.query, settings, top_k=args.top_k)
    print(json.dumps(results, default=str, indent=2))


def cmd_rag(args: argparse.Namespace) -> None:
    settings = _apply_overrides(from_env(), args)
    session, _ = _init_session(settings)
    result = multimodal_rag(
        session,
        args.query,
        settings,
        top_k=args.top_k,
        source_filter=args.source_filter,
        max_tokens=args.max_tokens,
    )
    print(json.dumps(result, default=str, indent=2))


def cmd_vlm_summary(args: argparse.Namespace) -> None:
    settings = _apply_overrides(from_env(), args)
    session, _ = _init_session(settings)
    results = segment_duration_analysis(session, settings)
    print(json.dumps(results, default=str, indent=2))


def cmd_vlm_time_filter(args: argparse.Namespace) -> None:
    settings = _apply_overrides(from_env(), args)
    session, _ = _init_session(settings)
    results = filter_segments_by_time(session, settings, end_time=args.end_time)
    print(json.dumps(results, default=str, indent=2))


def cmd_vlm_keyword(args: argparse.Namespace) -> None:
    settings = _apply_overrides(from_env(), args)
    session, _ = _init_session(settings)
    results = cross_modal_keyword_search(session, settings, args.topic, limit=args.limit)
    print(json.dumps(results, default=str, indent=2))


def cmd_vlm_time_semantic(args: argparse.Namespace) -> None:
    settings = _apply_overrides(from_env(), args)
    session, _ = _init_session(settings)
    results = combined_time_semantic_query(
        session,
        settings,
        query=args.query,
        time_cutoff=args.time_cutoff,
        similarity_threshold=args.similarity,
    )
    print(json.dumps(results, default=str, indent=2))


def cmd_vlm_aggregate(args: argparse.Namespace) -> None:
    settings = _apply_overrides(from_env(), args)
    session, _ = _init_session(settings)
    results = time_based_aggregation(
        session,
        settings,
        query=args.query,
        similarity_threshold=args.similarity,
    )
    print(json.dumps(results, default=str, indent=2))


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Multimodal data pipeline CLI")
    parser.add_argument("--meeting-id", help="Override MEETING_ID")
    parser.add_argument("--meeting-parts", help="Comma-separated meeting parts (e.g., a,b,c,d)")

    subparsers = parser.add_subparsers(dest="command", required=True)

    subparsers.add_parser("init-schema", help="Create or use the learner schema").set_defaults(
        func=cmd_init_schema
    )

    subparsers.add_parser("transcribe-audio", help="Transcribe meeting audio").set_defaults(
        func=cmd_transcribe_audio
    )

    subparsers.add_parser("ocr-slides", help="Extract text from slide images").set_defaults(
        func=cmd_ocr_slides
    )

    subparsers.add_parser("chunk-transcripts", help="Chunk transcripts for embedding").set_defaults(
        func=cmd_chunk_transcripts
    )

    subparsers.add_parser("embed", help="Generate embeddings for transcripts and slides").set_defaults(
        func=cmd_embed
    )

    subparsers.add_parser("build-unified", help="Build multimodal content table").set_defaults(
        func=cmd_build_unified
    )

    rag_parser = subparsers.add_parser("rag", help="Run multimodal RAG query")
    rag_parser.add_argument("--query", required=True)
    rag_parser.add_argument("--top-k", type=int, default=10)
    rag_parser.add_argument("--max-tokens", type=int, default=4000)
    rag_parser.add_argument("--source-filter", choices=["AUDIO", "SLIDE", "VIDEO"])
    rag_parser.set_defaults(func=cmd_rag)

    search_audio = subparsers.add_parser("search-audio", help="Semantic search on audio")
    search_audio.add_argument("--query", required=True)
    search_audio.add_argument("--top-k", type=int, default=5)
    search_audio.set_defaults(func=cmd_search_audio)

    search_slides = subparsers.add_parser("search-slides", help="Semantic search on slides")
    search_slides.add_argument("--query", required=True)
    search_slides.add_argument("--top-k", type=int, default=5)
    search_slides.set_defaults(func=cmd_search_slides)

    search_video = subparsers.add_parser("search-video", help="Semantic search on video")
    search_video.add_argument("--query", required=True)
    search_video.add_argument("--top-k", type=int, default=5)
    search_video.set_defaults(func=cmd_search_video)

    search_cross = subparsers.add_parser("search-cross", help="Cross-modal semantic search")
    search_cross.add_argument("--query", required=True)
    search_cross.add_argument("--top-k", type=int, default=10)
    search_cross.set_defaults(func=cmd_search_cross)

    vlm_summary = subparsers.add_parser("vlm-summary", help="VLM segment duration summary")
    vlm_summary.set_defaults(func=cmd_vlm_summary)

    vlm_time = subparsers.add_parser("vlm-time-filter", help="Filter VLM segments by time")
    vlm_time.add_argument("--end-time", default="00:05:00")
    vlm_time.set_defaults(func=cmd_vlm_time_filter)

    vlm_keyword = subparsers.add_parser("vlm-keyword", help="Cross-modal keyword search")
    vlm_keyword.add_argument("--topic", required=True)
    vlm_keyword.add_argument("--limit", type=int, default=3)
    vlm_keyword.set_defaults(func=cmd_vlm_keyword)

    vlm_time_semantic = subparsers.add_parser(
        "vlm-time-semantic", help="Time + semantic query on video segments"
    )
    vlm_time_semantic.add_argument("--query", required=True)
    vlm_time_semantic.add_argument("--time-cutoff", default="00:03:00")
    vlm_time_semantic.add_argument("--similarity", type=float, default=0.3)
    vlm_time_semantic.set_defaults(func=cmd_vlm_time_semantic)

    vlm_aggregate = subparsers.add_parser("vlm-aggregate", help="Aggregate time spent on topic")
    vlm_aggregate.add_argument("--query", required=True)
    vlm_aggregate.add_argument("--similarity", type=float, default=0.7)
    vlm_aggregate.set_defaults(func=cmd_vlm_aggregate)

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
