# YouTube Transcript API News

Utilities for fetching YouTube subtitles using [`youtube-transcript-api`](https://pypi.org/project/youtube-transcript-api/).

## Quick Start

1. Create and activate a virtual environment (Python 3.8 - 3.14 supported).
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Run the CLI to download transcripts:
   ```bash
   python -m src.transcript_cli <video_id>
   ```

## REST API

Expose the same functionality over HTTP with FastAPI:

```bash
uvicorn src.api:app --reload
```

Key routes:

- `GET /healthz` – health check.
- `GET /transcripts/{video_id}` – returns transcript snippets. Use repeated `languages` query parameters for priority (e.g. `?languages=en&languages=de`). `preserve_formatting=true` keeps HTML tags.

## CLI Reference

```
usage: transcript_cli.py [-h] [--languages LANGUAGES] [--preserve-formatting]
                         [--output OUTPUT] [--format {text,json}] [--indent INDENT]
                         video_ids [video_ids ...]
```

### Important options

- `--languages` / `-l`: Provide comma-separated language codes in priority order. Repeat the flag to extend the list.
- `--preserve-formatting`: Keep HTML tags such as `<i>` or `<b>` if the transcript contains them.
- `--format`: Choose `json` to dump raw snippets or `text` (default) for human-readable output.
- `--output`: Path to write the result instead of printing to the terminal.

## Example

Fetch the English transcript for one video and save it as JSON:

```bash
python -m src.transcript_cli dQw4w9WgXcQ \
  --languages en \
  --format json \
  --output transcripts/dQw4w9WgXcQ.json
```

The CLI relies on the underlying capabilities provided by `youtube-transcript-api`, including support for translated subtitles and auto-generated transcripts[^pypi].

[^pypi]: Features documented on the project page: [`youtube-transcript-api`](https://pypi.org/project/youtube-transcript-api/).

