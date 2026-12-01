# Renders the maker logos in logos.html to transparent PNGs in Assets/Chopper/UI/Logos (lockup 1200x400, mark 400x400).
$edge = "C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
$page = (Resolve-Path "$PSScriptRoot\logos.html").Path -replace '\\', '/'
$out = Join-Path $PSScriptRoot "..\..\Assets\Chopper\UI\Logos"
New-Item -ItemType Directory -Force $out | Out-Null
$out = (Resolve-Path $out).Path
$common = @("--headless", "--disable-gpu", "--hide-scrollbars", "--allow-file-access-from-files", "--default-background-color=00000000",
            "--virtual-time-budget=3000")
foreach ($maker in "corvid", "switchyard", "vanta", "arcus") {
    & $edge @common "--window-size=1200,400" "--screenshot=$out\Logo_$maker.png" "file:///$page#$maker" | Out-Null
    & $edge @common "--window-size=400,400" "--screenshot=$out\Mark_$maker.png" "file:///$page#mark-$maker" | Out-Null
}
& $edge "--headless" "--disable-gpu" "--hide-scrollbars" "--allow-file-access-from-files" "--virtual-time-budget=3000" "--window-size=1200,1600" "--screenshot=$PSScriptRoot\sheet.png" "file:///$page" | Out-Null
Get-ChildItem $out -Filter *.png | Select-Object Name, Length
