# Third-party notices

ClipFlow Desktop bundles third-party software. The Windows build script downloads the FFmpeg Essentials Windows build from [gyan.dev](https://www.gyan.dev/ffmpeg/builds/). The corresponding license notice is copied into the packaged backend under `ffmpeg/FFMPEG-LICENSE.txt` when supplied by the archive.

FFmpeg is a separate executable invoked by yt-dlp for media merging and audio conversion. Its licensing depends on the exact build configuration and enabled libraries. Review the included license notice and the build's `ffmpeg -L` output before redistributing a release. Do not remove the license notice from release packages.

Other major dependencies include:
- yt-dlp — see the project license and notices at https://github.com/yt-dlp/yt-dlp
- Tauri — https://github.com/tauri-apps/tauri
- React — https://github.com/facebook/react
- FastAPI — https://github.com/fastapi/fastapi

This file is a pointer to upstream notices, not a replacement for licenses distributed with each dependency.
