$ErrorActionPreference = "Stop"
$BackendDir = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $BackendDir

python -m pip install --upgrade pip
python -m pip install -r requirements-desktop-build.txt
python -m PyInstaller --noconfirm --clean clipflow_backend.spec --distpath (Join-Path $BackendDir "dist") --workpath (Join-Path $BackendDir "build")

$Executable = Join-Path $BackendDir "dist/clipflow-backend.exe"
if (-not (Test-Path $Executable)) {
    throw "PyInstaller did not produce $Executable"
}
Write-Host "Built $Executable"
