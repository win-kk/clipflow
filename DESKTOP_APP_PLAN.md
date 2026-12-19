# ClipFlow Desktop App

## Goal

Turn ClipFlow into a standalone Windows desktop application while retaining the existing React UI and Python/yt-dlp download engine.

## Architecture

- **Tauri 2**: native Windows application shell and installer.
- **React + TypeScript + Vite**: reuse the existing frontend.
- **Python + FastAPI + yt-dlp**: run locally as a bundled sidecar process.
- **FFmpeg**: bundled or provisioned locally for merging and audio conversion.
- **SQLite**: store history and downloaded files under the user's application data directory.

## User experience

1. Install ClipFlow for Windows.
2. Launch the app; it starts its local API automatically.
3. Paste a supported URL, preview it, choose video/audio and quality.
4. Download directly to a user-selected local folder.
5. Optionally select a supported browser profile for yt-dlp cookie access.

## Security requirements

- Bind the local API to 127.0.0.1 only.
- Never expose the API on 0.0.0.0 in desktop mode.
- Keep browser cookies on the user's PC; never upload or log cookie contents.
- Add a per-launch local API token and validate Origin/Host before shipping.
- Keep downloads and SQLite data in the user's application data directory, not inside the installation directory.
- Do not silently read cookies: make authentication optional and explain what it does.
- Only support downloads users are authorized to make; respect platform terms and applicable law.

## Milestones

1. Desktop shell and sidecar process lifecycle.
2. Desktop-aware API base URL, health check, and startup/error states.
3. Package the Python backend with PyInstaller.
4. Bundle/provision FFmpeg and test browser-cookie access on Windows.
5. Build and sign (if a certificate is available) the Windows installer.
6. Run clean-machine tests and update user documentation.

## Important constraints

- The public Render deployment remains separate and unchanged.
- Cloud hosting does not perform desktop downloads.
- Browser-cookie extraction can fail due to browser locks, profile encryption, or platform restrictions; it is not a guarantee of access.
- The first release targets Windows 10/11. macOS and Linux can be considered later.
