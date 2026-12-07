param([switch]$Demo)
$ErrorActionPreference = 'Stop'
Set-Location (Split-Path $PSScriptRoot -Parent)
if (-not (Test-Path '.venv/Scripts/python.exe')) { throw 'Run ./scripts/setup.ps1 first.' }
Write-Host 'GeoNet: http://127.0.0.1:8080 (Ctrl+C to stop)'
$previousMode = $env:GEONET_DEMO
try {
    $env:GEONET_DEMO = if ($Demo) { 'true' } else { 'false' }
    if ($Demo) { Write-Host 'DEMO MODE: synthetic data; no Webex messages or NETCONF connections.' }
    & ./.venv/Scripts/python.exe run.py
    if ($LASTEXITCODE -ne 0) { throw 'GeoNet could not start. Verify dependencies and port 8080.' }
} finally { $env:GEONET_DEMO = $previousMode }
