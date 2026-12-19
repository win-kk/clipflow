import threading
from pathlib import Path
import yt_dlp
from .core import DATA_DIR, MAX_DOWNLOAD_MB, get_download_dir, ytdlp_auth_options

_cancel = {}

class Cancelled(Exception): pass

def cancel(job_id):
    event = _cancel.get(job_id)
    if event: event.set()

def run_download(job, update):
    job_id = job["id"]
    event = threading.Event()
    _cancel[job_id] = event
    outdir = Path(get_download_dir())
    outdir.mkdir(parents=True, exist_ok=True)
    def hook(data):
        if event.is_set(): raise Cancelled("Download cancelled")
        if data.get("status") == "downloading":
            total = data.get("total_bytes") or data.get("total_bytes_estimate") or 0
            done = data.get("downloaded_bytes", 0)
            update(progress=round(done * 100 / total, 1) if total else 0, status="running")
        elif data.get("status") == "finished":
            update(progress=100, status="processing")
    opts = {
        "outtmpl": str(outdir / f"{job_id}.%(ext)s"),
        "noplaylist": True, "max_filesize": MAX_DOWNLOAD_MB * 1024 * 1024,
        "progress_hooks": [hook], "quiet": True, "no_warnings": True,
        "restrictfilenames": True,
    }
    opts.update(ytdlp_auth_options())
    if job["format"] == "audio":
        opts.update({"format":"bestaudio/best","postprocessors":[{"key":"FFmpegExtractAudio","preferredcodec":"mp3","preferredquality":"192"}]})
    else:
        height = int(job["quality"])
        opts.update({"format":f"bestvideo[height<={height}]+bestaudio/best[height<={height}]/best[height<={height}]","merge_output_format":"mp4"})
    try:
        with yt_dlp.YoutubeDL(opts) as ydl:
            ydl.download([job["url"]])
        candidates = list(outdir.glob(f"{job_id}.*"))
        if not candidates: raise RuntimeError("Download finished but output file was not found.")
        update(status="completed", progress=100, filename=candidates[0].name, error=None)
    except Cancelled:
        for path in outdir.glob(f"{job_id}.*"): path.unlink(missing_ok=True)
        update(status="cancelled", error="Cancelled by user")
    except Exception as exc:
        update(status="failed", error=str(exc)[:500])
    finally:
        _cancel.pop(job_id, None)
