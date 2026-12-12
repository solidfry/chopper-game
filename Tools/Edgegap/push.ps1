# Builds the server image from Builds/LinuxServer and pushes it to the Edgegap registry (plan section 4).
# Run "Build Linux server (Edgegap)" in the Setup window first. The registry login comes from the SecretStore vault
# "Local" (registry-login.ps1) and is deleted after the push; without the secrets, Docker's own login is used
# (docker login registry.edgegap.com). From the repo root:
#   ./Tools/Edgegap/push.ps1 -Registry registry.edgegap.com/<org>/<app> -Version 0.1.0
# Use the same version as the Edgegap app version's tag; map port 7979/UDP there.
param(
    [Parameter(Mandatory = $true)][string]$Registry,
    [Parameter(Mandatory = $true)][string]$Version
)
# Not 'Stop': docker writes progress to stderr, which Windows PowerShell 5.1 treats as an error. Exit codes are checked.
$ErrorActionPreference = 'Continue'

$build = Join-Path $PSScriptRoot '../../Builds/LinuxServer'
if (-not (Test-Path (Join-Path $build 'AirwingServer.x86_64'))) { throw "No server build in $build" }

$image = "${Registry}:$Version"
$oldConfig = $env:DOCKER_CONFIG
$oldHost = $env:DOCKER_HOST
$login = $null
try { $login = & (Join-Path $PSScriptRoot 'registry-login.ps1') -RegistryHost ($Registry -split '/')[0] }
catch { Write-Warning "No registry login from the vault ($($_.Exception.Message)); Docker's own login is used." }
try {
    if ($login) {
        # A new config folder has no Docker context, so keep the engine of the current one.
        if (-not $env:DOCKER_HOST) { $env:DOCKER_HOST = docker context inspect --format '{{.Endpoints.docker.Host}}' }
        $env:DOCKER_CONFIG = $login
    }
    docker build --platform linux/amd64 -t $image $build
    if ($LASTEXITCODE -ne 0) { throw 'docker build failed' }
    docker push $image
    if ($LASTEXITCODE -ne 0) { throw 'docker push failed (registry login: see registry-login.ps1)' }
}
finally {
    $env:DOCKER_CONFIG = $oldConfig
    $env:DOCKER_HOST = $oldHost
    if ($login) { Remove-Item -Recurse -Force $login }
}
Write-Host "Pushed $image"
