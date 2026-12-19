from contextlib import asynccontextmanager
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel, HttpUrl
from . import db
from .core import DATA_DIR
from .engine import cancel
from .services import metadata, create_job

@asynccontextmanager
async def lifespan(app):
    db.init_db()
    yield

app = FastAPI(title="ClipFlow API", version="1.0.0", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173"], allow_methods=["*"], allow_headers=["*"])

class UrlInput(BaseModel):
    url: str
class DownloadInput(UrlInput):
    format: str = "video"
    quality: str = "1080"

@app.get("/api/health")
def health(): return {"status":"ok"}

@app.post("/api/metadata")
def get_metadata(body: UrlInput):
    try: return metadata(body.url)
    except Exception as exc: raise HTTPException(400, str(exc))

@app.post("/api/downloads", status_code=202)
def enqueue(body: DownloadInput):
    if body.format not in {"video","audio"}: raise HTTPException(400,"Format must be video or audio.")
    if body.quality not in {"360","480","720","1080","1440","2160"}: raise HTTPException(400,"Unsupported quality.")
    try: return create_job(body.url, body.format, body.quality)
    except Exception as exc: raise HTTPException(400,str(exc))

@app.get("/api/downloads")
def history(): return db.list_jobs()

@app.get("/api/downloads/{job_id}")
def status(job_id: str):
    job = db.get_job(job_id)
    if not job: raise HTTPException(404,"Job not found.")
    return job

@app.post("/api/downloads/{job_id}/cancel")
def stop(job_id: str):
    job = db.get_job(job_id)
    if not job: raise HTTPException(404,"Job not found.")
    if job["status"] not in {"queued","running","processing"}: raise HTTPException(409,"Job is not active.")
    cancel(job_id)
    return {"message":"Cancellation requested."}

@app.get("/api/downloads/{job_id}/file")
def file(job_id: str):
    job = db.get_job(job_id)
    if not job or job["status"] != "completed" or not job.get("filename"): raise HTTPException(404,"Completed file not found.")
    path = Path(DATA_DIR) / "downloads" / job["filename"]
    if not path.is_file(): raise HTTPException(404,"File is no longer available.")
    return FileResponse(path, filename=path.name)
