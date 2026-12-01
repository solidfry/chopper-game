param(
    [string]$ComfyRoot = 'E:\ComfyUI\ComfyUI\ComfyUI'
)

$ErrorActionPreference = 'Stop'
$DestinationDir = Join-Path $ComfyRoot 'models\checkpoints'
$FileName = 'Juggernaut-XL-v9-RunDiffusionPhoto-v2.safetensors'
$Destination = Join-Path $DestinationDir $FileName
$Partial = "$Destination.part"
$Url = 'https://huggingface.co/RunDiffusion/Juggernaut-XL-v9/resolve/main/Juggernaut-XL_v9_RunDiffusionPhoto_v2.safetensors?download=true'

New-Item -ItemType Directory -Force -Path $DestinationDir | Out-Null
if (Test-Path -LiteralPath $Destination) {
    $Existing = Get-Item -LiteralPath $Destination
    if ($Existing.Length -gt 6GB) {
        Write-Host "Checkpoint already installed: $Destination"
        exit 0
    }
    throw "Existing checkpoint is unexpectedly small: $Destination"
}

Write-Host "Downloading the SDXL concept-art checkpoint to $Destination"
& curl.exe -L --fail --retry 3 --continue-at - --output $Partial $Url
if ($LASTEXITCODE -ne 0) {
    throw "Model download failed with exit code $LASTEXITCODE. Run the script again to resume."
}

Move-Item -LiteralPath $Partial -Destination $Destination
Write-Host 'Checkpoint installed. Restart ComfyUI or refresh the checkpoint list.'
