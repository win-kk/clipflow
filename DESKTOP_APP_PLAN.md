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

1. [x] Desktop shell scaffold and desktop-aware API routing.
2. [x] Development-mode Python API launcher, per-launch token, localhost-only binding, and child-process cleanup.
3. [x] Add a PyInstaller one-file build spec and Windows build script; configure Tauri to bundle the executable.\n4. [ ] Build and validate the executable on Windows, then test the production Tauri bundle.
4. Bundle/provision FFmpeg and test browser-cookie access on Windows.
5. Build and sign (if a certificate is available) the Windows installer.
6. Run clean-machine tests and update user documentation.

## Important constraints

- The public Render deployment remains separate and unchanged.
- Cloud hosting does not perform desktop downloads.
- Browser-cookie extraction can fail due to browser locks, profile encryption, or platform restrictions; it is not a guarantee of access.
- The first release targets Windows 10/11. macOS and Linux can be considered later.


## Windows backend packaging\n\nFrom PowerShell, run `./backend/build-desktop.ps1` at the repository root. This installs the desktop build requirements and creates `backend/dist/clipflow-backend.exe`. The Tauri bundle configuration includes that executable at `backend/clipflow-backend.exe`; release builds launch it directly, while debug builds still launch `desktop_launcher.py` with the locally installed Python runtime. The executable is not committed to Git.\n\n## Current implementation status

The `desktop-app` branch now starts the Python backend automatically during Tauri development, stores data under `%LOCALAPPDATA%\\ClipFlow`, binds the API to `127.0.0.1:8765`, and protects API requests with a random token generated for each app launch. The frontend retrieves that token through a Tauri command. The backend child process is terminated when the Tauri state is dropped.

**This is a development integration, not a distributable desktop app yet.** It currently expects Python 3.11+ to be installed and the repository's `backend` folder to be present. The PyInstaller build and Tauri resource mapping are now in place, but the executable has not yet been built or tested on Windows. The desktop UI now has an optional browser-cookie selector for Chrome, Edge, Firefox, Brave, Opera, Vivaldi, and Chromium. The selected browser name is saved in the local ClipFlow settings file; cookie contents are not saved. FFmpeg bundling/provisioning, clean-machine installation, and Origin/Host validation remain outstanding. Origin/Host validation and download-folder settings are also still outstanding.
