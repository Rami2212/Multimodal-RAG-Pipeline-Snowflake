# Multimodal Data Pipelines (Modular System)

This project turns the lecture notebooks into a modular, reusable system for building multimodal pipelines in Snowflake. It covers audio transcription, slide OCR, transcript chunking, embeddings, semantic search, VLM-based video analysis queries, and a full multimodal RAG workflow.

## What’s Included

- **Audio transcription** via `AI_TRANSCRIBE`
- **Slide OCR** via `AI_PARSE_DOCUMENT`
- **Transcript chunking** for better retrieval
- **Vector embeddings** via `AI_EMBED`
- **Semantic search** across audio, slides, and video
- **Multimodal RAG** with token-aware context building
- **VLM video analysis queries** and time-based aggregation

## Project Structure

```
multimodal_pipeline/
  __init__.py
  audio.py
  chunking.py
  cli.py
  config.py
  embeddings.py
  rag.py
  search.py
  session.py
  slides.py
  tables.py
  unified.py
  utils.py
  vlm.py
requirements.txt
requirements-dev.txt
environment.yml
.env.example
```

## Setup

### 1) Create Environment

**Conda**
```
conda env create -f environment.yml
conda activate multimodal-pipeline
```

**Pip (venv)**
```
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 2) Configure Environment Variables

Copy the example env file and fill in your Snowflake credentials:
```
copy .env.example .env
```

Required variables:
- `SNOWFLAKE_ACCOUNT`
- `SNOWFLAKE_USER`
- `SNOWFLAKE_PAT`
- `SNOWFLAKE_ROLE`
- `SNOWFLAKE_WAREHOUSE`
- `SNOWFLAKE_DATABASE`

Optional variables:
- `SNOWFLAKE_SHARED_SCHEMA` (default `shared`)
- `SNOWFLAKE_INTERNAL_STAGE` (default `shared.int_multimodal_data_files`)
- `MEETING_ID` (default `ES2008`)
- `MEETING_PARTS` (default `a,b,c,d`)
- `CHUNK_SIZE` (default `500`)
- `CHUNK_OVERLAP` (default `50`)
- `EMBEDDING_MODEL` (default `snowflake-arctic-embed-m`)
- `LLM_MODEL` (default `claude-4-sonnet`)
- `TOKEN_COUNT_PROVIDER` (default `ai_complete`)

## CLI Usage

All steps are exposed via `multimodal_pipeline.cli`.

### Initialize Schema
```
python -m multimodal_pipeline.cli init-schema
```

### Audio Transcription
```
python -m multimodal_pipeline.cli transcribe-audio
```

### Slide OCR
```
python -m multimodal_pipeline.cli ocr-slides
```

### Chunk Transcripts
```
python -m multimodal_pipeline.cli chunk-transcripts
```

### Generate Embeddings
```
python -m multimodal_pipeline.cli embed
```

### Build Unified Multimodal Table
```
python -m multimodal_pipeline.cli build-unified
```

### Semantic Search
```
python -m multimodal_pipeline.cli search-audio --query "budget for the remote control design"
python -m multimodal_pipeline.cli search-slides --query "product features about the remote control"
python -m multimodal_pipeline.cli search-video --query "product pricing discussion"
python -m multimodal_pipeline.cli search-cross --query "project budget and costs"
```

### RAG Query
```
python -m multimodal_pipeline.cli rag --query "How did the team collaborate during presentations?"
```

### VLM Queries
```
python -m multimodal_pipeline.cli vlm-summary
python -m multimodal_pipeline.cli vlm-time-filter --end-time 00:05:00
python -m multimodal_pipeline.cli vlm-keyword --topic presentation
python -m multimodal_pipeline.cli vlm-time-semantic --query "design discussion" --time-cutoff 00:03:00
python -m multimodal_pipeline.cli vlm-aggregate --query "product pricing and budget"
```

## Running a Full Pipeline

Typical order of operations:
1. `init-schema`
2. `transcribe-audio`
3. `ocr-slides`
4. `chunk-transcripts`
5. `embed`
6. `build-unified`
7. `search-*` or `rag`

## Notes

- The code mirrors the logic from the lecture notebooks and keeps SQL functions intact.
- `video_analysis` is read from the shared schema, assuming it was populated by a VLM container job.
- Output is printed as JSON for easy inspection or downstream processing.

## Troubleshooting

- **Missing packages**: run `pip install -r requirements.txt`
- **Missing env vars**: ensure `.env` exists and is populated
- **Schema permission errors**: verify your role has privileges to create tables
