# YouTube MP3 Downloader

A small tool for downloading audio from YouTube and converting it to MP3 (320 kbps) using `yt-dlp` and `ffmpeg`.

There are two ways to use it:

- **Local CLI** — download from your own machine (`local.py`)
- **API endpoint** — a FastAPI service for integrations such as n8n (`api.py`, powered by `exporter_only.py`)

## Project structure

```text
.
├── api.py             # FastAPI endpoint (POST /export-mp3)
├── exporter_only.py   # Single-video exporter used by api.py
├── local.py           # Local playlist downloader CLI
├── requirements.txt
├── .gitignore
├── scripts/
│   └── upload_to_github.ps1   # One-command upload helper (gh + git)
└── README.md
```

## Requirements

- Python 3.10+
- Node.js (used by `yt-dlp` for JavaScript runtimes)
- `ffmpeg` is provided automatically by `imageio-ffmpeg`

## Setup

```bash
python -m venv venv
# Windows
venv\Scripts\activate
# macOS / Linux
source venv/bin/activate

pip install -r requirements.txt
```

## Local version

```bash
python local.py "https://www.youtube.com/playlist?list=..."
```

Or run it without arguments to be prompted for a URL:

```bash
python local.py
```

Files are saved to `./downloads` (ignored by git).

## API version

Start the server:

```bash
uvicorn api:app --host 0.0.0.0 --port 8000
```

### `POST /export-mp3`

Request body:

```json
{
  "url": "https://www.youtube.com/watch?v=VIDEO_ID",
  "filename": "my-song"
}
```

Example:

```bash
curl -X POST http://localhost:8000/export-mp3 \
  -H "Content-Type: application/json" \
  -d '{"url": "https://www.youtube.com/watch?v=VIDEO_ID", "filename": "my-song"}' \
  --output my-song.mp3
```

Response: the MP3 file as `audio/mpeg` with the requested filename.

The endpoint accepts `youtube.com/watch?v=...` and `youtu.be/...` URLs and returns:

- `400` for an invalid YouTube URL
- `500` if the export fails or no MP3 is produced

### API notes

- `api.py` launches `exporter_only.py` using the hardcoded absolute path in `SCRIPT_PATH`. Update that path if the project is moved, or make it relative before sharing.
- `exporter_only.py` looks for `cookies.txt` in the working directory when YouTube requires authentication. This file is git-ignored and must never be committed.
- `exporter_only.py` writes to a temporary directory created per request and can take up to 5 minutes (timeout in `api.py`).

## Known issues

- `local.py` references `out_dir` in its output template, but the parameter is named `output_dir`. As written, the local script raises a `NameError` and needs that variable corrected before use.
