import os
import secrets
from contextlib import asynccontextmanager
from pathlib import Path
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel
from . import db
from .core import DATA_DIR, get_cookie_browser, get_download_dir, set_cookie_browser, set_download_dir
from .engine import cancel
from .services import metadata, create_job

DESKTOP_MODE = os.getenv("CLIPFLOW_DESKTOP_MODE") == "1"
API_TOKEN = os.getenv("CLIPFLOW_API_TOKEN", "")

@asynccontextmanager
async def lifespan(app):
    db.init_db()
    yield

app = FastAPI(title="ClipFlow API", version="1.0.0", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "tauri://localhost", "http://tauri.localhost"],
    allow_methods=["GET", "POST", "PUT", "OPTIONS"],
    allow_headers=["Content-Type", "Authorization"],
)

@app.middleware("http")
async def desktop_auth(request: Request, call_next):
    if DESKTOP_MODE:
        host = request.headers.get("host", "").lower()
        if host not in {"127.0.0.1:8765", "localhost:8765"}:
            from fastapi.responses import JSONResponse
            return JSONResponse({"detail": "Invalid local API host."}, status_code=403)
        origin = request.headers.get("origin")
        allowed_origins = {"tauri://localhost", "http://tauri.localhost", "http://localhost:5173"}
        if origin and origin not in allowed_origins:
            from fastapi.responses import JSONResponse
            return JSONResponse({"detail": "Origin is not allowed."}, status_code=403)
    if DESKTOP_MODE and request.method != "OPTIONS":
        supplied = request.headers.get("authorization", "")
        expected = f"Bearer {API_TOKEN}"
        if not API_TOKEN or not secrets.compare_digest(supplied, expected):
            from fastapi.responses import JSONResponse
            return JSONResponse({"detail": "Unauthorized local app request."}, status_code=401)
    return await call_next(request)

class UrlInput(BaseModel):
    url: str
class DownloadInput(UrlInput):
    format: str = "video"
    quality: str = "1080"

class SettingsInput(BaseModel):
    cookies_from_browser: str | None = None
    download_dir: str | None = None

@app.get("/api/settings")
def settings():
    if not DESKTOP_MODE:
        raise HTTPException(404, "Desktop settings are only available in the local app.")
    return {"cookies_from_browser": get_cookie_browser(), "download_dir": get_download_dir()}

@app.put("/api/settings")
def update_settings(body: SettingsInput):
    if not DESKTOP_MODE:
        raise HTTPException(404, "Desktop settings are only available in the local app.")
    try:
        result = {"cookies_from_browser": get_cookie_browser(), "download_dir": get_download_dir()}
        if body.cookies_from_browser is not None:
            result["cookies_from_browser"] = set_cookie_browser(body.cookies_from_browser)
        if body.download_dir is not None:
            result["download_dir"] = set_download_dir(body.download_dir)
        return result
    except ValueError as exc:
        raise HTTPException(400, str(exc))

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
    path = Path(get_download_dir()) / job["filename"]
    if not path.is_file(): raise HTTPException(404,"File is no longer available.")
    return FileResponse(path, filename=path.name)
