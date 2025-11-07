"""Command-line interface for fetching YouTube transcripts using youtube-transcript-api."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Iterable, List, Sequence

from youtube_transcript_api import (  # type: ignore[import]
    CouldNotRetrieveTranscript,
    NoTranscriptFound,
    TranscriptsDisabled,
    YouTubeTranscriptApi,
)


def _parse_languages(raw: Sequence[str] | None) -> List[str] | None:
    if not raw:
        return None
    languages: List[str] = []
    for entry in raw:
        languages.extend(lang.strip() for lang in entry.split(",") if lang.strip())
    return languages or None


def _snippets_to_text(snippets: Iterable[dict], preserve_formatting: bool) -> str:
    lines: List[str] = []
    for snippet in snippets:
        text = snippet["text"]
        if not preserve_formatting:
            text = text.replace("\n", " ").strip()
        lines.append(text)
    return "\n".join(lines)


def fetch_transcript(
    video_id: str,
    *,
    languages: Sequence[str] | None = None,
    preserve_formatting: bool = False,
) -> List[dict]:
    client = YouTubeTranscriptApi()
    kwargs: dict[str, object] = {"preserve_formatting": preserve_formatting}
    if languages:
        kwargs["languages"] = list(languages)
    return client.fetch(video_id, **kwargs).to_raw_data()


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Fetch YouTube transcripts using youtube-transcript-api."
    )
    parser.add_argument("video_ids", nargs="+", help="One or more YouTube video IDs.")
    parser.add_argument(
        "--languages",
        "-l",
        action="append",
        help=(
            "Preferred language codes (comma separated). "
            "You can repeat the option to build a priority list."
        ),
    )
    parser.add_argument(
        "--preserve-formatting",
        action="store_true",
        help="Preserve HTML formatting tags in transcript snippets.",
    )
    parser.add_argument(
        "--output",
        "-o",
        type=Path,
        help="Optional path to store the transcript output. Defaults to stdout.",
    )
    parser.add_argument(
        "--format",
        "-f",
        choices=("text", "json"),
        default="text",
        help="Output format for transcripts. Defaults to text.",
    )
    parser.add_argument(
        "--indent",
        type=int,
        default=2,
        help="Indentation level for JSON output. Ignored when using text output.",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    languages = _parse_languages(args.languages)

    results = {}
    for video_id in args.video_ids:
        try:
            snippets = fetch_transcript(
                video_id,
                languages=languages,
                preserve_formatting=args.preserve_formatting,
            )
        except NoTranscriptFound:
            parser.error(f"No transcript found for video ID '{video_id}'.")
        except TranscriptsDisabled:
            parser.error(f"Transcripts are disabled for video ID '{video_id}'.")
        except CouldNotRetrieveTranscript as exc:
            parser.error(f"Failed to retrieve transcript for '{video_id}': {exc}")
        else:
            results[video_id] = snippets

    if args.format == "json":
        output_text = json.dumps(results, indent=args.indent)
    else:
        texts = []
        for video_id, snippets in results.items():
            body = _snippets_to_text(snippets, args.preserve_formatting)
            texts.append(f"# Transcript for {video_id}\n{body}")
        output_text = "\n\n".join(texts)

    if args.output:
        args.output.write_text(output_text, encoding="utf-8")
    else:
        print(output_text)

    return 0


if __name__ == "__main__":
    sys.exit(main())

