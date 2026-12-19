$ErrorActionPreference = "Stop"
$BackendDir = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $BackendDir

# Fetch the current Windows essentials build. FFmpeg is used locally for
# audio extraction and merging separate video/audio streams.
$ResourceDir = Join-Path $BackendDir "resources/ffmpeg"
New-Item -ItemType Directory -Force -Path $ResourceDir | Out-Null
$ZipPath = Join-Path $env:TEMP "clipflow-ffmpeg-essentials.zip"
$ExtractDir = Join-Path $env:TEMP "clipflow-ffmpeg-extract"
$FfmpegUrl = "https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip"
Write-Host "Downloading FFmpeg essentials..."
$Downloaded = $false
for ($Attempt = 1; $Attempt -le 5; $Attempt++) {
    try {
        Invoke-WebRequest -Uri $FfmpegUrl -OutFile $ZipPath -TimeoutSec 180
        $Downloaded = $true
        break
    } catch {
        if ($Attempt -eq 5) { throw }
        $Delay = 10 * $Attempt
        Write-Warning "FFmpeg download attempt $Attempt failed. Retrying in $Delay seconds..."
        Start-Sleep -Seconds $Delay
    }
}
if (-not $Downloaded) { throw "Unable to download FFmpeg after five attempts." }
if (Test-Path $ExtractDir) { Remove-Item $ExtractDir -Recurse -Force }
Expand-Archive -Path $ZipPath -DestinationPath $ExtractDir -Force
$FfmpegExe = Get-ChildItem $ExtractDir -Filter ffmpeg.exe -Recurse | Select-Object -First 1
$FfprobeExe = Get-ChildItem $ExtractDir -Filter ffprobe.exe -Recurse | Select-Object -First 1
if (-not $FfmpegExe -or -not $FfprobeExe) { throw "FFmpeg archive did not contain ffmpeg.exe and ffprobe.exe." }
Copy-Item $FfmpegExe.FullName (Join-Path $ResourceDir "ffmpeg.exe") -Force
Copy-Item $FfprobeExe.FullName (Join-Path $ResourceDir "ffprobe.exe") -Force
Get-ChildItem $FfmpegExe.DirectoryName -Filter "*.dll" | ForEach-Object { Copy-Item $_.FullName $ResourceDir -Force }
$FfmpegLicense = Get-ChildItem $ExtractDir -Filter "LICENSE*" -Recurse | Select-Object -First 1
if ($FfmpegLicense) {
    Copy-Item $FfmpegLicense.FullName (Join-Path $ResourceDir "FFMPEG-LICENSE.txt") -Force
}

python -m pip install --upgrade pip
python -m pip install -r requirements-desktop-build.txt
python -m PyInstaller --noconfirm --clean clipflow_backend.spec --distpath (Join-Path $BackendDir "dist") --workpath (Join-Path $BackendDir "build")

$Executable = Join-Path $BackendDir "dist/clipflow-backend.exe"
if (-not (Test-Path $Executable)) { throw "PyInstaller did not produce $Executable" }
Write-Host "Built $Executable with bundled FFmpeg."
