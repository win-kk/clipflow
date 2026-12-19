# ClipFlow

A self-hosted video downloader interface powered by [yt-dlp](https://github.com/yt-dlp/yt-dlp). ClipFlow provides a clean web UI, metadata preview, download queue, progress tracking, cancellation, and download history.

> Use only for content you own, have permission to download, or are otherwise legally allowed to access. Respect copyright, platform terms, and applicable laws.

## Features

- Paste a supported media URL and preview title, duration, and thumbnail.
- Download video (MP4) or audio (MP3).
- Select a video quality ceiling.
- Track queued, running, completed, and failed jobs.
- Cancel active jobs and download completed files.
- Persistent job history backed by SQLite.
- Optional local browser-cookie support for yt-dlp authentication.
- Docker Compose setup for local/self-hosted use.

## Local setup on Windows (recommended for personal use)

This mode runs the frontend and backend on your Windows PC. Downloads are saved on your PC, and optional browser cookies are read locally by yt-dlp. Cookies are never sent to ClipFlow's hosted website or stored in the repository.

Requirements: Python 3.11+, Node.js 20+, and FFmpeg (needed for audio conversion and merging separate video/audio streams).

1. Clone the repository and open PowerShell in the project folder:

```powershell
git clone https://github.com/win-kk/clipflow.git
cd clipflow
```

2. Set up the backend in the first PowerShell window:

```powershell
cd backend
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
$env:CLIPFLOW_DATA_DIR = "..\data"
$env:CLIPFLOW_COOKIES_FROM_BROWSER = "chrome"
uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Use `edge` or `firefox` instead of `chrome` if that is the browser where you are signed in to YouTube. Close that browser completely before starting downloads if yt-dlp reports that its cookie database is locked. Browser cookie access is local to the Windows user running the backend. Never copy cookies into the project, paste them into chat, or commit them to Git.

3. In a second PowerShell window, from the project root:

```powershell
cd frontend
npm install
npm run dev
```

4. Open the local address printed by Vite, normally http://localhost:5173. Keep both terminal windows running while using ClipFlow.

Downloads and SQLite history are stored in the project's `data` folder on your PC. The public Render website does not use your local browser cookies and is not the right endpoint for authenticated personal downloads.

### Browser-cookie troubleshooting

- Sign in to YouTube in the selected browser first.
- Fully close the browser before retrying if its cookie database is locked.
- Start the backend as the same Windows user that owns the browser profile.
- If you do not want browser authentication, leave `CLIPFLOW_COOKIES_FROM_BROWSER` unset.
- Do not use browser-cookie authentication on a public server or shared computer.

## Docker Compose alternative (without browser cookies)

Requirements: Docker Desktop or Docker Engine with the Compose plugin.

```bash
docker compose up --build
```

Open http://localhost:8080. Docker cannot automatically access your Windows browser profile, so use the Windows local setup above when browser cookies are needed.

## Local development

Backend (from `backend`):

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Frontend (from `frontend`):

```powershell
npm install
npm run dev
```

## Configuration

| Variable | Default | Description |
|---|---|---|
| `CLIPFLOW_DATA_DIR` | `/data` in Docker | Directory for SQLite DB and downloads |
| `CLIPFLOW_MAX_DOWNLOAD_MB` | `1024` | Maximum output file size in MB |
| `CLIPFLOW_WORKERS` | `2` | Background download worker count |
| `CLIPFLOW_ALLOWED_HOSTS` | empty | Optional comma-separated hostname allowlist |
| `CLIPFLOW_COOKIES_FROM_BROWSER` | empty | Local browser: chrome, edge, firefox, brave, opera, vivaldi, or chromium |

## API overview

- `GET /api/health` — health check
- `POST /api/metadata` — inspect a media URL
- `POST /api/downloads` — enqueue a download
- `GET /api/downloads` — list recent jobs
- `GET /api/downloads/{job_id}` — get job status
- `POST /api/downloads/{job_id}/cancel` — request cancellation
- `GET /api/downloads/{job_id}/file` — download completed output

## Security and deployment notes

ClipFlow is designed as a personal/local tool, not a public multi-tenant service. The local backend binds to 127.0.0.1; do not expose it directly to the internet. Browser cookies are sensitive login credentials. Keep them on your own PC and never upload or share them. URL validation blocks common local/private address targets and can optionally enforce a hostname allowlist; this is defense in depth, not a complete SSRF boundary.

Downloaded files are stored in the configured data directory. Keep that directory private and apply your own retention policy.

## Tech stack

- Frontend: React, TypeScript, Vite
- Backend: Python, FastAPI, yt-dlp
- Persistence: SQLite
- Deployment: Docker Compose, Nginx
- Tests: pytest

## License

MIT. See [LICENSE](LICENSE).

ClipFlow is an independent project and is not affiliated with or endorsed by yt-dlp or any media platform.
