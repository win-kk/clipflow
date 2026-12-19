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
- Docker Compose setup for local/self-hosted use.
- API documentation at `/api/docs`.

## Quick start (Docker)

Requirements: Docker Desktop or Docker Engine with the Compose plugin.

```bash
git clone https://github.com/win-kk/clipflow.git
cd clipflow
docker compose up --build
```

Open http://localhost:8080. The API is proxied under `/api`.

## Local development

### Backend

```bash
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate
source .venv/bin/activate
pip install -r requirements-dev.txt
uvicorn app.main:app --reload --port 8000
```

### Frontend

In another terminal:

```bash
cd frontend
npm install
npm run dev
```

The Vite dev server proxies `/api` to the backend at `http://localhost:8000`.

## Configuration

| Variable | Default | Description |
|---|---|---|
| `CLIPFLOW_DATA_DIR` | `/data` in Docker | Directory for SQLite DB and downloads |
| `CLIPFLOW_MAX_DOWNLOAD_MB` | `1024` | Maximum output file size in MB |
| `CLIPFLOW_WORKERS` | `2` | Background download worker count |
| `CLIPFLOW_ALLOWED_HOSTS` | empty | Optional comma-separated hostname allowlist |

For local development, set `CLIPFLOW_DATA_DIR=./data` if you want data inside the project directory.

## API overview

- `GET /api/health` — health check
- `POST /api/metadata` — inspect a media URL
- `POST /api/downloads` — enqueue a download
- `GET /api/downloads` — list recent jobs
- `GET /api/downloads/{job_id}` — get job status
- `POST /api/downloads/{job_id}/cancel` — request cancellation
- `GET /api/downloads/{job_id}/file` — download completed output

Interactive OpenAPI docs: `/api/docs`.

## Security and deployment notes

ClipFlow is designed as a personal/local tool, not a public multi-tenant service. Do not expose it directly to the internet without adding authentication, per-user authorization, rate limits, storage quotas, abuse monitoring, and robust network egress controls.

URL validation blocks common local/private address targets and can optionally enforce a hostname allowlist. This is defense in depth, not a complete SSRF boundary: DNS rebinding and redirects require network-level controls. For production, run downloads in an isolated environment with restricted outbound networking and no access to internal services or cloud metadata endpoints.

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
