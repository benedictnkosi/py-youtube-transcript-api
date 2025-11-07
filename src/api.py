"""FastAPI application exposing YouTube transcript retrieval."""

from __future__ import annotations

from typing import Annotated, List

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import JSONResponse

from youtube_transcript_api import (  # type: ignore[import]
    CouldNotRetrieveTranscript,
    NoTranscriptFound,
    TranscriptsDisabled,
)

from .transcript_cli import fetch_transcript

app = FastAPI(
    title="YouTube Transcript API Service",
    description=(
        "Wrapper around youtube-transcript-api providing RESTful access to YouTube "
        "captions."
    ),
    version="0.1.0",
)


@app.get("/healthz", summary="Health check")
async def healthz() -> dict[str, str]:
    """Return basic service health details."""
    return {"status": "ok"}


@app.get(
    "/transcripts/{video_id}",
    summary="Retrieve transcript snippets for a YouTube video",
    responses={
        200: {
            "description": "Transcript retrieved successfully.",
            "content": {
                "application/json": {
                    "example": {"video_id": "dQw4w9WgXcQ", "snippets": []}
                }
            },
        },
        404: {"description": "Transcript not found or disabled for this video."},
        502: {"description": "Failed to fetch transcript from YouTube."},
    },
)
async def get_transcript(
    video_id: str,
    languages: List[str] | None = Query(
        None,
        description=(
            "Optional list of language codes in priority order. "
            "Example: ?languages=en&languages=de"
        ),
    ),
    preserve_formatting: bool = Query(
        False,
        description="Keep HTML tags in transcript snippets (if present).",
    ),
) -> JSONResponse:
    try:
        data = fetch_transcript(
            video_id,
            languages=languages or None,
            preserve_formatting=preserve_formatting,
        )
    except NoTranscriptFound as exc:
        raise HTTPException(404, detail=str(exc)) from exc
    except TranscriptsDisabled as exc:
        raise HTTPException(404, detail="Transcripts disabled for this video.") from exc
    except CouldNotRetrieveTranscript as exc:
        raise HTTPException(502, detail=f"Failed to retrieve transcript: {exc}") from exc

    return JSONResponse({"video_id": video_id, "snippets": data})

