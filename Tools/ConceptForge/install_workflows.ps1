param(
    [string]$ComfyRoot = 'E:\ComfyUI\ComfyUI\ComfyUI'
)

$ErrorActionPreference = 'Stop'
$ConceptRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$Source = Join-Path $ConceptRoot 'workflows'
$Destination = Join-Path $ComfyRoot 'user\default\workflows\ChopperConceptForge'

$MainScript = Join-Path $ComfyRoot 'main.py'
if (-not (Test-Path -LiteralPath $MainScript)) {
    throw "ComfyUI was not found at $ComfyRoot. Set -ComfyRoot to the folder containing main.py."
}

New-Item -ItemType Directory -Force -Path $Destination | Out-Null
Get-ChildItem -LiteralPath $Source -Filter '*_UI.json' | Copy-Item -Destination $Destination -Force

Write-Host "Installed Chopper Concept Forge workflows in $Destination"
