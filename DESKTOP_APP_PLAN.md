# ClipFlow Desktop App

## Goal

Ship a standalone Windows 10/11 desktop app using the existing React UI and Python/yt-dlp engine. Keep the public Render website separate.

## Architecture

## Default user experience

The default URL workflow is preview-first: pasting a URL and pressing Preview fetches metadata only. It does not enqueue a download. The user reviews the title, thumbnail, duration, and extractor, chooses video/audio and quality, then explicitly presses Download. Keep this behavior as the default; do not add automatic downloads on paste.


- Tauri 2 desktop shell and NSIS installer.
- React + TypeScript + Vite frontend.
- FastAPI + yt-dlp local backend, launched as a PyInstaller executable in release builds.
- FFmpeg + ffprobe bundled into the backend executable.
- SQLite, settings, and default downloads under `%LOCALAPPDATA%\\ClipFlow`.

## Implemented in the repository

- [x] Tauri desktop shell and desktop-aware API routing.
- [x] Development launcher and release executable launcher.
- [x] Per-launch random API bearer token.
- [x] Localhost-only backend binding, Host validation, and Origin allowlist in desktop mode.
- [x] Startup wait so the UI is not shown before the local API accepts connections.
- [x] Persistent local browser-cookie preference (Chrome, Edge, Firefox, Brave, Opera, Vivaldi, Chromium).
- [x] Persistent download-folder preference and API support.
- [x] PyInstaller one-file build specification.
- [x] Windows build script that downloads FFmpeg, copies its license notice, and builds the backend executable.
- [x] Tauri resource mapping for the backend executable.
- [x] Branded SVG source and Tauri icon-generation command.
- [x] Windows installer CI job and downloadable workflow artifact.
- [x] CI limited to pull requests and manual workflow dispatch to reduce email noise.
- [x] Desktop build instructions and third-party notices.

## Remaining validation before release

- [ ] Run the Windows GitHub Actions job and fix any build failures.
- [ ] Download and install the generated NSIS installer on a clean Windows 10/11 machine.
- [ ] Verify backend startup, app shutdown, and restart behavior.
- [ ] Verify video/audio downloads, FFmpeg merging, and actual file extensions.
- [ ] Verify browser-cookie access on Chrome and Edge; document platform limitations.
- [ ] Verify custom download folder and persistence after app restart.
- [ ] Add automated tests for desktop settings and request-origin/Host protections.
- [ ] Review FFmpeg build configuration and satisfy all applicable third-party license obligations before redistribution.
- [ ] Add release signing only if a Windows code-signing certificate is available.

## Security notes

- Desktop backend binds only to `127.0.0.1:8765`.
- Every desktop launch creates a random API token. The frontend retrieves it through a Tauri command and sends it as a bearer token.
- Desktop API requests validate the Host header and allow only the app's expected Origin values.
- Browser cookies are optional and read locally by yt-dlp. Cookie contents are never stored in ClipFlow settings or sent to a server.
- URL validation blocks local/private IP destinations, but URL validation is defense in depth and must be tested against DNS rebinding and redirect behavior before public hosting.
- Desktop settings endpoints are disabled on the hosted API.
- Only download content the user owns or is authorized to save. Respect platform terms and applicable law.

## Build

From the repository root in PowerShell:

```powershell
./backend/build-desktop.ps1
cd frontend
npm install
npm run tauri:dev
```

For the production Windows installer:

```powershell
npm run tauri:build
```

The installer is expected under `src-tauri/target/release/bundle/nsis/`. The Windows CI workflow uploads it as the `ClipFlow-Windows-Installer` artifact when the build succeeds.

## Known limitations

This branch is not yet a verified release. The installer has not been proven on a clean Windows machine. Browser cookie decryption depends on browser version, profile, and Windows security behavior. FFmpeg is downloaded during build, so builds require internet access. Windows code signing is not configured.
