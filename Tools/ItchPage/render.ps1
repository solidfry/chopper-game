# Renders the itch.io page graphics from graphics.html into Builds/ItchPage (git-ignored). Screenshots must be there first.
$edge = "C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
$page = (Resolve-Path "$PSScriptRoot\graphics.html").Path -replace '\\', '/'
$out = (Resolve-Path "$PSScriptRoot\..\..\Builds\ItchPage").Path
$sizes = [ordered]@{ cover = "1260,1000"; banner = "1920,820"; background = "2560,1440"; keyboard = "1920,980"; gamepad = "1920,1060" }
foreach ($s in "briefing", "modes", "build", "playtest", "controls", "feedback") { $sizes["strip_$s"] = "1758,66" }
foreach ($n in $sizes.Keys) {
    & $edge --headless --disable-gpu --hide-scrollbars --allow-file-access-from-files --default-background-color=00000000 --virtual-time-budget=4000 "--window-size=$($sizes[$n])" "--screenshot=$out\$n.png" "file:///$page#$n" | Out-Null
}
Get-ChildItem $out -Filter *.png | Select-Object Name, Length
