param(
    [Parameter(Mandatory=$true)][string]$WarPath,
    [string]$JavaPath = 'java'
)
$ErrorActionPreference = 'Stop'
$war = (Resolve-Path -LiteralPath $WarPath).Path
$projectRoot = Split-Path $PSScriptRoot -Parent
# Separate local Jenkins data; ignored by Git. Keep normal authentication/setup enabled.
$env:JENKINS_HOME = Join-Path $projectRoot '.local/jenkins-home'
New-Item -ItemType Directory -Force -Path $env:JENKINS_HOME | Out-Null
Write-Host 'Jenkins: http://127.0.0.1:8081. Complete its normal setup wizard. Ctrl+C stops Jenkins.'
& $JavaPath -jar $war --httpListenAddress=127.0.0.1 --httpPort=8081
if ($LASTEXITCODE -ne 0) { throw 'Jenkins failed to start. Check the WAR file and supported Java version.' }
