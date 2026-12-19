# PyInstaller one-file build for the ClipFlow local API.
from PyInstaller.utils.hooks import collect_all
import os

datas = []
license_file = os.path.join(SPECPATH, 'resources', 'ffmpeg', 'FFMPEG-LICENSE.txt')
if os.path.isfile(license_file):
    datas.append((license_file, 'ffmpeg'))
binaries = []
ffmpeg_dir = os.path.join(SPECPATH, 'resources', 'ffmpeg')
for binary in ('ffmpeg.exe', 'ffprobe.exe'):
    candidate = os.path.join(ffmpeg_dir, binary)
    if os.path.isfile(candidate):
        binaries.append((candidate, 'ffmpeg'))
if os.path.isdir(ffmpeg_dir):
    for candidate in __import__('glob').glob(os.path.join(ffmpeg_dir, '*.dll')):
        binaries.append((candidate, 'ffmpeg'))
hiddenimports = ["app.main", "app.db", "app.core", "app.engine", "app.services", "sqlite3"]

for package in (
    "yt_dlp",
    "uvicorn",
    "fastapi",
    "starlette",
    "pydantic",
    "pydantic_core",
    "anyio",
    "certifi",
    "websockets",
    "click",
    "h11",
):
    package_datas, package_binaries, package_hidden = collect_all(package)
    datas += package_datas
    binaries += package_binaries
    hiddenimports += package_hidden

a = Analysis(
    ["desktop_launcher.py"],
    pathex=[SPECPATH],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
)
pyz = PYZ(a.pure)
exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name="clipflow-backend",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,
)
