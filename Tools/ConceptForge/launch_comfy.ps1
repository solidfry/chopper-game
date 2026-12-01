param(
    [string]$ComfyRoot = 'E:\ComfyUI\ComfyUI\ComfyUI',
    [int]$Port = 8189
)

$ErrorActionPreference = 'Stop'
$ConceptRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$RuntimeRoot = Join-Path $ConceptRoot 'runtime'
$Python = Join-Path $ComfyRoot '.venv\Scripts\python.exe'
$Server = Join-Path $ComfyRoot 'main.py'
$Models = Join-Path $ComfyRoot 'models'

if (-not (Test-Path -LiteralPath $Python)) {
    throw "ComfyUI Python was not found at $Python. Set -ComfyRoot to the folder containing main.py."
}
if (-not (Test-Path -LiteralPath $Server)) {
    throw "ComfyUI main.py was not found at $Server."
}

$InputDir = Join-Path $RuntimeRoot 'input'
$OutputDir = Join-Path $RuntimeRoot 'output'
$TempDir = Join-Path $RuntimeRoot 'temp'
$UserDir = Join-Path $RuntimeRoot 'user'
New-Item -ItemType Directory -Force -Path $InputDir, $OutputDir, $TempDir, $UserDir | Out-Null

$DatabasePath = (Join-Path $UserDir 'comfyui.db').Replace('\', '/')
& $Python $Server `
    --listen '127.0.0.1' `
    --port $Port `
    --disable-auto-launch `
    --enable-manager `
    --models-directory $Models `
    --input-directory $InputDir `
    --output-directory $OutputDir `
    --temp-directory $TempDir `
    --user-directory $UserDir `
    --database-url "sqlite:///$DatabasePath"
