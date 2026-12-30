import os
import re
import subprocess
import sys
import tempfile

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel

app = FastAPI()

SCRIPT_PATH = r"C:\Users\ADMIN\Downloads\New folder (10)\exporter_only.py"


class ExportRequest(BaseModel):
    url: str
    filename: str = "audio"


@app.post("/export-mp3")
def export_mp3(req: ExportRequest):
    if not re.match(
        r"^https?://(www\.)?(youtube\.com/watch\?v=|youtu\.be/)[\w-]+", req.url
    ):
        raise HTTPException(status_code=400, detail="Invalid YouTube URL")

    out_dir = tempfile.mkdtemp(prefix="n8n_mp3_")
    proc = subprocess.run(
        [sys.executable, SCRIPT_PATH, req.url, out_dir],
        capture_output=True,
        text=True,
        timeout=300,
    )
    if proc.returncode != 0:
        raise HTTPException(
            status_code=500,
            detail=proc.stderr or proc.stdout or "Export failed",
        )

    mp3_files = []
    for root, _, files in os.walk(out_dir):
        for f in files:
            if f.lower().endswith(".mp3"):
                mp3_files.append(os.path.join(root, f))

    if not mp3_files:
        raise HTTPException(
            status_code=500,
            detail=f"No MP3 file produced. stdout={proc.stdout[-500:]} stderr={proc.stderr[-500:]}",
        )

    mp3_path = max(mp3_files, key=os.path.getmtime)
    safe_name = re.sub(r'[\\/:*?"<>|]+', "_", req.filename).strip() or "audio"
    return FileResponse(mp3_path, media_type="audio/mpeg", filename=f"{safe_name}.mp3")