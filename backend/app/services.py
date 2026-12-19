import uuid
from datetime import datetime, timezone
from concurrent.futures import ThreadPoolExecutor
import yt_dlp
from . import db
from .engine import run_download
from .core import WORKERS, validate_url, ytdlp_auth_options

pool = ThreadPoolExecutor(max_workers=WORKERS)

def now(): return datetime.now(timezone.utc).isoformat()

def metadata(url):
    url = validate_url(url)
    opts = {"quiet":True,"no_warnings":True,"skip_download":True,"noplaylist":True}
    opts.update(ytdlp_auth_options())
    with yt_dlp.YoutubeDL(opts) as ydl:
        info = ydl.extract_info(url, download=False)
    return {"title":info.get("title") or "Untitled","duration":info.get("duration"),
            "thumbnail":info.get("thumbnail"),"extractor":info.get("extractor_key")}

def create_job(url, fmt, quality):
    url = validate_url(url)
    job = {"id":str(uuid.uuid4()),"url":url,"title":None,"status":"queued","format":fmt,
           "quality":quality,"progress":0,"filename":None,"error":None,"created_at":now(),"updated_at":now()}
    db.save_job(job)
    def update(**changes):
        current = db.get_job(job["id"])
        if current:
            current.update(changes); current["updated_at"] = now(); db.save_job(current)
    pool.submit(run_download, job, update)
    return db.get_job(job["id"])
