<#
.SYNOPSIS
    Builds a standalone Windows EyeRestApp.exe using PyInstaller.
.DESCRIPTION
    Renders the app icon into build\EyeRestApp.ico and runs PyInstaller from
    the project's .venv to produce a single-file, windowless Windows executable
    at dist\EyeRestApp.exe.
.EXAMPLE
    .\scripts\build_exe.ps1
#>
$ErrorActionPreference = "Stop"

$RepoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$PythonExe = Join-Path $RepoRoot ".venv\Scripts\python.exe"
$LaunchScript = Join-Path $RepoRoot "launch.pyw"
$BuildDir = Join-Path $RepoRoot "build"
$DistDir = Join-Path $RepoRoot "dist"
$IconPath = Join-Path $BuildDir "EyeRestApp.ico"

if (-not (Test-Path $PythonExe)) {
    throw "Virtual environment not found at $PythonExe. Run 'python -m venv .venv; .\.venv\Scripts\python.exe -m pip install -e "".[dev,build]""' first."
}

$HasPyInstaller = & $PythonExe -c "import importlib.util; print('1' if importlib.util.find_spec('PyInstaller') else '0')"
if ($HasPyInstaller -ne "1") {
    Write-Host "Installing PyInstaller into .venv..."
    & $PythonExe -m pip install -e ".[build]"
    if ($LASTEXITCODE -ne 0) {
        throw "Failed to install PyInstaller."
    }
}

New-Item -ItemType Directory -Force -Path $BuildDir | Out-Null

# Render a crisp 256x256 PNG-in-ICO file for the Windows executable icon.
$IconScript = @"
import os, struct, sys
from pathlib import Path
os.environ['QT_QPA_PLATFORM'] = 'offscreen'
from PySide6.QtCore import QBuffer, QIODevice
from PySide6.QtGui import QGuiApplication
from eye_rest.icon import create_app_icon

app = QGuiApplication([])
pixmap = create_app_icon(size=256).pixmap(256, 256)
buf = QBuffer()
buf.open(QIODevice.OpenModeFlag.WriteOnly)
pixmap.save(buf, 'PNG')
png_bytes = bytes(buf.data())
buf.close()

header = struct.pack('<HHH', 0, 1, 1)
entry = struct.pack('<BBBBHHII', 0, 0, 0, 0, 1, 32, len(png_bytes), 22)
Path(sys.argv[1]).write_bytes(header + entry + png_bytes)
"@

& $PythonExe -c $IconScript $IconPath
if ($LASTEXITCODE -ne 0) {
    throw "Failed to render application icon."
}

Write-Host "Building standalone EyeRestApp.exe..."
& $PythonExe -m PyInstaller `
    --noconfirm `
    --clean `
    --onefile `
    --windowed `
    --name EyeRestApp `
    --icon $IconPath `
    --distpath $DistDir `
    --workpath (Join-Path $BuildDir "work") `
    --specpath $BuildDir `
    --paths (Join-Path $RepoRoot "src") `
    $LaunchScript

if ($LASTEXITCODE -ne 0) {
    throw "PyInstaller build failed."
}

$ExePath = Join-Path $DistDir "EyeRestApp.exe"
$SizeMB = [math]::Round((Get-Item $ExePath).Length / 1MB, 1)
Write-Host "Built successfully: $ExePath ($SizeMB MB)"
