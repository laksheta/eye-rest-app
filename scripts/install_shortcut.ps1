<#
.SYNOPSIS
    Creates a Windows Start Menu (and optional Desktop) shortcut for Eye Rest App.
.DESCRIPTION
    Renders the app icon to %APPDATA%\EyeRestApp\EyeRestApp.ico and creates a
    silent .lnk shortcut pointing to .venv\Scripts\pythonw.exe launch.pyw so the
    app can be launched from the Windows Start Menu with no terminal window.
.EXAMPLE
    .\scripts\install_shortcut.ps1
.EXAMPLE
    .\scripts\install_shortcut.ps1 -Desktop
#>
param(
    [switch]$Desktop
)

$ErrorActionPreference = "Stop"

$RepoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$PythonExe = Join-Path $RepoRoot ".venv\Scripts\python.exe"
$PythonwExe = Join-Path $RepoRoot ".venv\Scripts\pythonw.exe"
$LaunchScript = Join-Path $RepoRoot "launch.pyw"

if (-not (Test-Path $PythonwExe)) {
    throw "Virtual environment not found at $PythonwExe. Run 'python -m venv .venv; .\.venv\Scripts\python.exe -m pip install -e .[dev]' first."
}
if (-not (Test-Path $LaunchScript)) {
    throw "Launcher not found at $LaunchScript."
}

$AppDataDir = Join-Path $env:APPDATA "EyeRestApp"
New-Item -ItemType Directory -Force -Path $AppDataDir | Out-Null
$IconPath = Join-Path $AppDataDir "EyeRestApp.ico"

# Render a crisp 256x256 PNG-in-ICO file using the app's own icon renderer.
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

# Standard ICO header (6 bytes) + 1 directory entry (16 bytes) + PNG payload
header = struct.pack('<HHH', 0, 1, 1)
entry = struct.pack('<BBBBHHII', 0, 0, 0, 0, 1, 32, len(png_bytes), 22)
Path(sys.argv[1]).write_bytes(header + entry + png_bytes)
"@

& $PythonExe -c $IconScript $IconPath
if ($LASTEXITCODE -ne 0) {
    throw "Failed to render application icon."
}

function New-EyeRestShortcut {
    param([string]$ShortcutPath)
    $Shell = New-Object -ComObject WScript.Shell
    $Shortcut = $Shell.CreateShortcut($ShortcutPath)
    $Shortcut.TargetPath = $PythonwExe
    $Shortcut.Arguments = "`"$LaunchScript`""
    $Shortcut.WorkingDirectory = $RepoRoot
    $Shortcut.IconLocation = "$IconPath,0"
    $Shortcut.Description = "Eye Rest App — 20-20-20 & long-break reminder"
    $Shortcut.Save()
    Write-Host "Created shortcut: $ShortcutPath"
}

$StartMenuPrograms = Join-Path $env:APPDATA "Microsoft\Windows\Start Menu\Programs"
$StartMenuShortcut = Join-Path $StartMenuPrograms "Eye Rest App.lnk"
New-EyeRestShortcut -ShortcutPath $StartMenuShortcut

if ($Desktop) {
    $DesktopDir = [Environment]::GetFolderPath("Desktop")
    $DesktopShortcut = Join-Path $DesktopDir "Eye Rest App.lnk"
    New-EyeRestShortcut -ShortcutPath $DesktopShortcut
}
