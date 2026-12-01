param(
    [string]$ComfyRoot = 'E:\ComfyUI\ComfyUI\ComfyUI'
)

$ErrorActionPreference = 'Stop'
$DestinationDir = Join-Path $ComfyRoot 'models\controlnet\SDXL\controlnet-canny-sdxl-1.0'
$FileName = 'diffusion_pytorch_model_V2.safetensors'
$Destination = Join-Path $DestinationDir $FileName
$Partial = "$Destination.part"
$Url = 'https://huggingface.co/xinsir/controlnet-canny-sdxl-1.0/resolve/main/diffusion_pytorch_model_V2.safetensors'

New-Item -ItemType Directory -Force -Path $DestinationDir | Out-Null
if (Test-Path -LiteralPath $Destination) {
    $Existing = Get-Item -LiteralPath $Destination
    if ($Existing.Length -gt 2GB) {
        Write-Host "ControlNet already installed: $Destination"
        exit 0
    }
    throw "Existing ControlNet is unexpectedly small: $Destination"
}

Write-Host "Downloading SDXL Canny ControlNet to $Destination"
& curl.exe -L --fail --retry 3 --continue-at - --output $Partial $Url
if ($LASTEXITCODE -ne 0) {
    throw "ControlNet download failed with exit code $LASTEXITCODE. Run the script again to resume."
}

Move-Item -LiteralPath $Partial -Destination $Destination
Write-Host 'ControlNet installed. Restart ComfyUI or refresh the controlnet model list.'
